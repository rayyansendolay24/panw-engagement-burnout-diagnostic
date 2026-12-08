"""Analytics core for the Palo Alto Networks engagement & burnout diagnostic.

All KPI definitions live here so the dashboard, the research paper and the
executive summary use exactly the same numbers.
"""
from pathlib import Path

import numpy as np
import pandas as pd

def _find_csv() -> Path:
    """Locate the dataset next to this file.

    Accepts 'Palo_Alto_Networks.csv' or 'Palo Alto Networks.csv'; if neither
    exists, falls back to the only/first .csv in the folder.
    """
    here = Path(__file__).resolve().parent
    for name in ("Palo_Alto_Networks.csv", "Palo Alto Networks.csv"):
        if (here / name).exists():
            return here / name
    csvs = sorted(here.glob("*.csv"))
    if csvs:
        return csvs[0]
    raise FileNotFoundError(
        f"Dataset not found. Put the CSV (e.g. 'Palo_Alto_Networks.csv') in: {here}"
    )


DATA_PATH = _find_csv()

ENGAGEMENT_ITEMS = [
    "JobInvolvement",
    "JobSatisfaction",
    "EnvironmentSatisfaction",
    "RelationshipSatisfaction",
]
SATISFACTION_ITEMS = ["JobSatisfaction", "EnvironmentSatisfaction", "RelationshipSatisfaction"]
ORDINAL_COLS = ENGAGEMENT_ITEMS + ["WorkLifeBalance"]
TRAVEL_ORDER = ["Non-Travel", "Travel_Rarely", "Travel_Frequently"]
TRAVEL_SCORE = {"Non-Travel": 0, "Travel_Rarely": 1, "Travel_Frequently": 2}
RISK_ORDER = ["Low", "Medium", "High"]
COMMUTE_ORDER = ["Short (<=5 km)", "Medium (6-15 km)", "Long (>15 km)"]
TENURE_ORDER = ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-20 yrs", "20+ yrs"]


# --------------------------------------------------------------------------
# 1. Data validation & normalisation
# --------------------------------------------------------------------------
def validate(df: pd.DataFrame) -> dict:
    """Return a validation report for the ordinal scales and missing values."""
    report = {
        "rows": len(df),
        "columns": df.shape[1],
        "missing_total": int(df.isna().sum().sum()),
        "duplicates": int(df.duplicated().sum()),
        "out_of_range": {},
    }
    for c in ORDINAL_COLS:
        report["out_of_range"][c] = int((~df[c].isin([1, 2, 3, 4])).sum())
    return report


def load_raw(path: Path = DATA_PATH) -> pd.DataFrame:
    return pd.read_csv(path)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Handle missing / invalid satisfaction values.

    The supplied file has none, but the pipeline is written to be robust:
    invalid ratings become NaN and are imputed with the column median.
    """
    df = df.copy()
    for c in ORDINAL_COLS:
        df.loc[~df[c].isin([1, 2, 3, 4]), c] = np.nan
        df[c] = df[c].fillna(df[c].median())
    return df


# --------------------------------------------------------------------------
# 2. KPI construction
# --------------------------------------------------------------------------
def _minmax_1_4(s: pd.Series) -> pd.Series:
    """Rescale a 1-4 rating to 0-100 so items are comparable."""
    return (s - 1) / 3 * 100


def add_kpis(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Engagement Index -------------------------------------------------------
    norm = pd.DataFrame({c: _minmax_1_4(df[c]) for c in ENGAGEMENT_ITEMS})
    df["EngagementIndex"] = norm.mean(axis=1)  # 0-100, equal weights
    raw = df["EngagementIndex"]
    df["EngagementZ"] = (raw - raw.mean()) / raw.std(ddof=0)  # standardised

    # Burnout Risk -----------------------------------------------------------
    df["OT_Flag"] = (df["OverTime"] == "Yes").astype(int)
    df["LowWLB_Flag"] = (df["WorkLifeBalance"] <= 2).astype(int)
    df["BurnoutScore"] = df["OT_Flag"] + df["LowWLB_Flag"]  # 0, 1, 2
    df["BurnoutRisk"] = pd.Categorical(
        df["BurnoutScore"].map({0: "Low", 1: "Medium", 2: "High"}),
        categories=RISK_ORDER,
        ordered=True,
    )

    # Work-life balance index (0-100 version of the average rating) ----------
    df["WLB_Index"] = _minmax_1_4(df["WorkLifeBalance"])

    # Satisfaction stability: 100 = perfectly consistent across dimensions ----
    sd = df[SATISFACTION_ITEMS].std(axis=1, ddof=0)
    max_sd = np.sqrt(6 / 3)  # largest possible SD of three 1-4 ratings (1,1,4)
    df["SatisfactionStability"] = (1 - sd / max_sd) * 100

    # Workload stress: travel intensity + overtime, scaled to 0-100 ----------
    df["TravelScore"] = df["BusinessTravel"].map(TRAVEL_SCORE)
    df["WorkloadStress"] = (df["TravelScore"] + df["OT_Flag"] * 2) / 4 * 100
    # OT weighted x2 (worst case: frequent travel + overtime = 100)

    # Segments ---------------------------------------------------------------
    df["CommuteBand"] = pd.Categorical(
        pd.cut(
            df["DistanceFromHome"],
            bins=[0, 5, 15, np.inf],
            labels=COMMUTE_ORDER,
        ),
        categories=COMMUTE_ORDER,
        ordered=True,
    )
    df["TenureBand"] = pd.Categorical(
        pd.cut(
            df["YearsAtCompany"],
            bins=[-1, 2, 5, 10, 20, np.inf],
            labels=TENURE_ORDER,
        ),
        categories=TENURE_ORDER,
        ordered=True,
    )
    # Stagnation: 4+ years since promotion AND 4+ years in the same role
    df["Stagnant"] = (
        (df["YearsSinceLastPromotion"] >= 4) & (df["YearsInCurrentRole"] >= 4)
    )
    df["LeftLabel"] = df["Attrition"].map({0: "Stayed", 1: "Left"})
    return df


def load() -> pd.DataFrame:
    return add_kpis(clean(load_raw()))


# --------------------------------------------------------------------------
# 3. Aggregations used by dashboard and papers
# --------------------------------------------------------------------------
def headline_kpis(df: pd.DataFrame) -> dict:
    return {
        "Engagement Index": df["EngagementIndex"].mean(),
        "Burnout Risk Score": df["BurnoutScore"].mean(),
        "High-Risk Share (%)": (df["BurnoutRisk"] == "High").mean() * 100,
        "Work-Life Balance Index": df["WLB_Index"].mean(),
        "Avg WLB Rating (1-4)": df["WorkLifeBalance"].mean(),
        "Satisfaction Stability": df["SatisfactionStability"].mean(),
        "Workload Stress": df["WorkloadStress"].mean(),
    }


def by(df: pd.DataFrame, col: str, metric: str = "EngagementIndex") -> pd.DataFrame:
    g = df.groupby(col, observed=True)
    out = g.agg(
        Employees=("EmployeeNumber", "size") if "EmployeeNumber" in df else (metric, "size"),
        Engagement=("EngagementIndex", "mean"),
        WLB=("WLB_Index", "mean"),
        HighRiskPct=("BurnoutRisk", lambda s: (s == "High").mean() * 100),
        AttritionPct=("Attrition", lambda s: s.mean() * 100),
    ).reset_index()
    return out


def attrition_comparison(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("LeftLabel")[
            ["EngagementIndex", "JobInvolvement", "JobSatisfaction",
             "EnvironmentSatisfaction", "RelationshipSatisfaction",
             "WorkLifeBalance", "WorkloadStress"]
        ].mean().T
    )


def segment_priority(df: pd.DataFrame, cols=("Department", "JobRole"), min_n=15) -> pd.DataFrame:
    """Rank Department x JobRole x OverTime cells by intervention priority.

    Priority = share of employees below the org engagement median, weighted by
    high-risk burnout share; small cells are dropped to avoid noisy rankings.
    """
    thr = df["EngagementIndex"].median()
    g = df.groupby(list(cols) + ["OverTime"], observed=True)
    out = g.agg(
        Employees=("Age", "size"),
        Engagement=("EngagementIndex", "mean"),
        LowEngPct=("EngagementIndex", lambda s: (s < thr).mean() * 100),
        HighRiskPct=("BurnoutRisk", lambda s: (s == "High").mean() * 100),
        AttritionPct=("Attrition", lambda s: s.mean() * 100),
    ).reset_index()
    out = out[out["Employees"] >= min_n].copy()
    out["PriorityScore"] = (
        0.5 * out["LowEngPct"] + 0.3 * out["HighRiskPct"] + 0.2 * out["AttritionPct"]
    )
    return out.sort_values("PriorityScore", ascending=False)


if __name__ == "__main__":
    raw = load_raw()
    print("VALIDATION", validate(raw))
    d = load()
    for k, v in headline_kpis(d).items():
        print(f"{k:28s} {v:7.2f}")
    print(d["BurnoutRisk"].value_counts().reindex(RISK_ORDER))
    print(attrition_comparison(d).round(2))