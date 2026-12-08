"""Streamlit dashboard: Employee Engagement, Satisfaction & Burnout Diagnostic
for Palo Alto Networks.   Run with:  streamlit run app.py
"""
import pandas as pd
import plotly.express as px
import streamlit as st

import analytics as an

st.set_page_config(page_title="PANW Engagement & Burnout Diagnostic", layout="wide")

RISK_COLORS = {"Low": "#2a9d8f", "Medium": "#e9c46a", "High": "#d62828"}
ACCENT = "#1f6feb"


@st.cache_data
def get_data() -> pd.DataFrame:
    return an.load()


df_all = get_data()

# ------------------------------------------------------------------ sidebar
st.sidebar.title("Filters")
depts = st.sidebar.multiselect(
    "Department", sorted(df_all["Department"].unique()), default=sorted(df_all["Department"].unique())
)
role_pool = sorted(df_all[df_all["Department"].isin(depts)]["JobRole"].unique())
roles = st.sidebar.multiselect("Job role", role_pool, default=role_pool)
ot_choice = st.sidebar.radio("Overtime", ["All employees", "Overtime only", "No overtime only"])
threshold = st.sidebar.slider(
    "Low-engagement threshold (Engagement Index, 0-100)", 0, 100, 50, 5,
    help="Employees scoring below this value are flagged as low-engagement.",
)
ymin, ymax = int(df_all["YearsAtCompany"].min()), int(df_all["YearsAtCompany"].max())
tenure = st.sidebar.slider("Tenure range (years at company)", ymin, ymax, (ymin, ymax))

df = df_all[
    df_all["Department"].isin(depts)
    & df_all["JobRole"].isin(roles)
    & df_all["YearsAtCompany"].between(*tenure)
]
if ot_choice == "Overtime only":
    df = df[df["OverTime"] == "Yes"]
elif ot_choice == "No overtime only":
    df = df[df["OverTime"] == "No"]

st.title("Employee Engagement, Satisfaction & Burnout Diagnostic")
st.caption("Palo Alto Networks · early-warning analytics for HR · "
           f"{len(df):,} of {len(df_all):,} employees in view")

if df.empty:
    st.warning("No employees match the current filters.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(
    ["Engagement Health", "Burnout Risk", "Role & Career Stage", "Manager Action Panel"]
)

# ------------------------------------------------------- 1. Engagement health
with tab1:
    k = an.headline_kpis(df)
    c = st.columns(5)
    c[0].metric("Engagement Index", f"{k['Engagement Index']:.1f}",
                f"{k['Engagement Index'] - df_all['EngagementIndex'].mean():+.1f} vs org")
    c[1].metric("Work-Life Balance Index", f"{k['Work-Life Balance Index']:.1f}")
    c[2].metric("Satisfaction Stability", f"{k['Satisfaction Stability']:.1f}")
    c[3].metric("Workload Stress", f"{k['Workload Stress']:.1f}")
    c[4].metric("Burnout Risk Score (0-2)", f"{k['Burnout Risk Score']:.2f}")

    left, right = st.columns(2)
    with left:
        fig = px.histogram(df, x="EngagementIndex", nbins=25,
                           color_discrete_sequence=[ACCENT],
                           labels={"EngagementIndex": "Engagement Index"},
                           title="Engagement Index distribution")
        fig.add_vline(x=threshold, line_dash="dash", line_color="#d62828",
                      annotation_text=f"threshold {threshold}")
        fig.update_layout(yaxis_title="Employees", bargap=0.05)
        st.plotly_chart(fig, width="stretch")
    with right:
        items = an.ORDINAL_COLS
        long = pd.concat(
            [df[i].value_counts(normalize=True).mul(100).rename_axis("Rating").reset_index(name="Share")
               .assign(Dimension=i) for i in items]
        )
        long["Rating"] = long["Rating"].astype(int).astype(str)
        fig = px.bar(long, x="Dimension", y="Share", color="Rating", barmode="stack",
                     category_orders={"Rating": ["1", "2", "3", "4"]},
                     color_discrete_sequence=["#d62828", "#f4a261", "#8ecae6", "#1f6feb"],
                     title="Rating distribution by dimension (1 = low, 4 = high)")
        fig.update_layout(yaxis_title="% of employees", xaxis_title=None)
        st.plotly_chart(fig, width="stretch")

    st.subheader("Engagement vs attrition (context only)")
    cmp_ = an.attrition_comparison(df).round(2)
    a, b = st.columns([1, 1])
    with a:
        st.dataframe(cmp_, width="stretch")
    with b:
        fig = px.box(df, x="LeftLabel", y="EngagementIndex", color="LeftLabel",
                     category_orders={"LeftLabel": ["Stayed", "Left"]},
                     color_discrete_map={"Stayed": "#2a9d8f", "Left": "#d62828"})
        fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title="Engagement Index")
        st.plotly_chart(fig, width="stretch")
    st.caption("Attrition is shown for context only; engagement is the primary diagnostic signal.")

# ------------------------------------------------------------ 2. Burnout risk
with tab2:
    risk_counts = df["BurnoutRisk"].value_counts().reindex(an.RISK_ORDER).fillna(0).reset_index()
    risk_counts.columns = ["Risk", "Employees"]
    c = st.columns(3)
    for col, lvl in zip(c, an.RISK_ORDER):
        n = int(risk_counts.loc[risk_counts.Risk == lvl, "Employees"].iloc[0])
        col.metric(f"{lvl} risk", f"{n:,}", f"{n / len(df) * 100:.1f}% of view", delta_color="off")

    left, right = st.columns(2)
    with left:
        fig = px.pie(risk_counts, names="Risk", values="Employees", hole=0.5,
                     color="Risk", color_discrete_map=RISK_COLORS,
                     title="Burnout risk levels")
        st.plotly_chart(fig, width="stretch")
    with right:
        heat = df.pivot_table(index="OverTime", columns="WorkLifeBalance",
                              values="EngagementIndex", aggfunc="mean").round(1)
        fig = px.imshow(heat, text_auto=True, aspect="auto",
                        color_continuous_scale="RdYlGn",
                        labels=dict(x="Work-life balance (1 = poor)", y="Overtime",
                                    color="Avg engagement"),
                        title="Avg engagement: overtime x work-life balance")
        st.plotly_chart(fig, width="stretch")

    att = df.groupby("BurnoutRisk", observed=True)["Attrition"].mean().mul(100).reset_index()
    fig = px.bar(att, x="BurnoutRisk", y="Attrition", text=att["Attrition"].round(1),
                 color_discrete_sequence=[ACCENT], title="Attrition rate by burnout risk level (context)",
                 labels={"Attrition": "Attrition rate (%)", "BurnoutRisk": "Burnout risk"})
    st.plotly_chart(fig, width="stretch")

    st.subheader("High-risk segments")
    dim = st.selectbox("Segment by", ["Department", "JobRole", "BusinessTravel", "CommuteBand",
                                      "TenureBand", "JobLevel", "MaritalStatus"])
    seg = an.by(df, dim)
    fig = px.bar(seg.sort_values("HighRiskPct"), x="HighRiskPct", y=dim, orientation="h",
                 text=seg.sort_values("HighRiskPct")["HighRiskPct"].round(1),
                 color_discrete_sequence=["#d62828"],
                 labels={"HighRiskPct": "% high burnout risk"})
    st.plotly_chart(fig, width="stretch")

    st.subheader("Workload & stress: engagement by driver")
    g1, g2, g3 = st.columns(3)
    for col, (dcol, title) in zip((g1, g2, g3), [("OverTime", "Overtime"),
                                                 ("BusinessTravel", "Travel frequency"),
                                                 ("CommuteBand", "Commute distance")]):
        t = df.groupby(dcol, observed=True)["EngagementIndex"].mean().reset_index()
        f = px.bar(t, x=dcol, y="EngagementIndex", title=title, color_discrete_sequence=[ACCENT],
                   text=t["EngagementIndex"].round(1))
        f.update_layout(xaxis_title=None, yaxis_title="Engagement Index", yaxis_range=[0, 100])
        col.plotly_chart(f, width="stretch")

# ---------------------------------------------------- 3. Role & career stage
with tab3:
    l, r = st.columns(2)
    with l:
        role = an.by(df, "JobRole").sort_values("Engagement")
        fig = px.bar(role, x="Engagement", y="JobRole", orientation="h",
                     text=role["Engagement"].round(1), color_discrete_sequence=[ACCENT],
                     title="Engagement by job role")
        fig.update_layout(xaxis_range=[0, 100])
        st.plotly_chart(fig, width="stretch")
    with r:
        lvl = an.by(df, "JobLevel")
        fig = px.bar(lvl, x="JobLevel", y="Engagement", text=lvl["Engagement"].round(1),
                     color_discrete_sequence=[ACCENT], title="Engagement by job level")
        fig.update_layout(yaxis_range=[0, 100])
        st.plotly_chart(fig, width="stretch")

    l, r = st.columns(2)
    with l:
        t = df.groupby("YearsAtCompany")["EngagementIndex"].agg(["mean", "size"]).reset_index()
        fig = px.scatter(t, x="YearsAtCompany", y="mean", size="size", trendline="lowess",
                         labels={"mean": "Avg engagement", "size": "Employees"},
                         title="Tenure vs engagement (bubble = headcount)")
        st.plotly_chart(fig, width="stretch")
    with r:
        t = df.groupby("YearsInCurrentRole")["EngagementIndex"].agg(["mean", "size"]).reset_index()
        fig = px.scatter(t, x="YearsInCurrentRole", y="mean", size="size", trendline="lowess",
                         labels={"mean": "Avg engagement", "size": "Employees"},
                         title="Years in current role vs engagement")
        st.plotly_chart(fig, width="stretch")

    st.subheader("Stagnation-linked disengagement")
    st.caption("Stagnant = 4+ years since last promotion AND 4+ years in the same role.")
    s = df.groupby("Stagnant")[["EngagementIndex", "JobSatisfaction", "WorkLifeBalance"]].mean().round(2)
    s.index = s.index.map({True: "Stagnant", False: "Not stagnant"})
    s["Employees"] = df.groupby("Stagnant").size().values
    s["Low-engagement %"] = df.groupby("Stagnant")["EngagementIndex"].apply(
        lambda x: (x < threshold).mean() * 100).round(1).values
    st.dataframe(s, width="stretch")
    promo = df.groupby("YearsSinceLastPromotion")["EngagementIndex"].mean().reset_index()
    fig = px.line(promo, x="YearsSinceLastPromotion", y="EngagementIndex", markers=True,
                  title="Engagement by years since last promotion")
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------ 4. Manager action panel
with tab4:
    low = df[df["EngagementIndex"] < threshold]
    c = st.columns(3)
    c[0].metric("Low-engagement employees", f"{len(low):,}", f"{len(low) / len(df) * 100:.1f}% of view",
                delta_color="off")
    c[1].metric("...of whom high burnout risk", f"{(low['BurnoutRisk'] == 'High').sum():,}")
    c[2].metric("...of whom stagnant", f"{int(low['Stagnant'].sum()):,}")

    st.subheader("Priority intervention areas")
    st.caption("Priority score = 50% low-engagement share + 30% high-burnout share + 20% "
               "attrition rate (Department x Role x Overtime cells with 15+ employees).")
    pri = an.segment_priority(df).head(10).round(1)
    if pri.empty:
        st.info("Not enough employees in the current view to rank segments (min 15 per segment).")
    else:
        st.dataframe(pri, width="stretch", hide_index=True)

    st.subheader("Low-engagement alerts")
    cols = ["Department", "JobRole", "JobLevel", "OverTime", "BusinessTravel",
            "WorkLifeBalance", "YearsAtCompany", "YearsSinceLastPromotion",
            "EngagementIndex", "BurnoutRisk"]
    alerts = low.sort_values(["BurnoutScore", "EngagementIndex"], ascending=[False, True])[cols]
    alerts = alerts.assign(EngagementIndex=alerts["EngagementIndex"].round(1))
    st.dataframe(alerts, width="stretch", hide_index=True, height=380)
    st.download_button("Download alert list (CSV)", alerts.to_csv(index=False).encode(),
                       "low_engagement_alerts.csv", "text/csv")

    st.subheader("Suggested actions")
    tips = []
    if (low["OverTime"] == "Yes").mean() > 0.4:
        tips.append("Overtime is over-represented among low-engagement staff: review workload "
                    "allocation and cap sustained overtime.")
    if (low["BusinessTravel"] == "Travel_Frequently").mean() > 0.2:
        tips.append("Frequent travellers are prominent in the alert list: rotate travel "
                    "assignments and offer recovery time.")
    if low["Stagnant"].mean() > 0.2:
        tips.append("A meaningful share is stagnant: run career-path and role-rotation "
                    "conversations.")
    if (low["WorkLifeBalance"] <= 2).mean() > 0.3:
        tips.append("Poor work-life balance is common among alerts: pilot flexible schedules.")
    for t in tips or ["No dominant driver in the current selection; use the alert list for "
                      "individual check-ins."]:
        st.markdown(f"- {t}")
