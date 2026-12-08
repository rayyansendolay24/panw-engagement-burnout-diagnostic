import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
import analytics as an

BLUE, ORANGE, INK, MUTED, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e6e5e0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlecolor": INK,
    "axes.titleweight": "bold", "axes.titlesize": 11, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "axes.axisbelow": True,
    "figure.dpi": 200})
d = an.load(); E = "EngagementIndex"

def save(fig, name):
    fig.tight_layout(); fig.savefig(f"figures/{name}.png", facecolor="white"); plt.close(fig)

def hbar(ax, labels, vals, color=BLUE, fmt="{:.1f}", xmax=None):
    y = np.arange(len(labels)); ax.barh(y, vals, color=color, height=0.6)
    ax.set_yticks(y); ax.set_yticklabels(labels); ax.grid(axis="y", visible=False)
    for yi, v in zip(y, vals): ax.text(v + (xmax or max(vals)) * 0.01, yi, fmt.format(v), va="center", color=INK, fontsize=9)
    if xmax: ax.set_xlim(0, xmax)

# 1 distribution
fig, ax = plt.subplots(figsize=(6.2, 3.3))
ax.hist(d[E], bins=(np.arange(0,14)-0.5)*100/12, color=BLUE, edgecolor="white")
ax.axvline(d[E].mean(), color=ORANGE, lw=2); ax.text(d[E].mean() + 1, ax.get_ylim()[1] * .93, f"mean {d[E].mean():.1f}", color=INK)
ax.set_xlabel("Engagement Index (0-100)"); ax.set_ylabel("Employees"); ax.set_title("Engagement Index is centred near 57 with wide spread")
save(fig, "fig1_distribution")

# 2 rating distribution
fig, ax = plt.subplots(figsize=(6.4, 3.4))
cols = an.ORDINAL_COLS; names = ["Job\nInvolvement", "Job\nSatisfaction", "Environment\nSatisfaction", "Relationship\nSatisfaction", "Work-Life\nBalance"]
shades = ["#cfe0f7", "#9cc0ee", "#5f9ae0", "#1f5fae"]
left = np.zeros(len(cols))
for r, sh in zip([1, 2, 3, 4], shades):
    share = np.array([(d[c] == r).mean() * 100 for c in cols])
    ax.barh(names, share, left=left, color=sh, edgecolor="white", label=f"Rating {r}")
    for i, (l, s) in enumerate(zip(left, share)):
        if s > 3: ax.text(l + s / 2, i, f"{s:.0f}%", ha="center", va="center", fontsize=8, color=INK if r < 3 else "white")
    left += share
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xlabel("% of employees"); ax.grid(False)
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(.5, -.2), frameon=False, fontsize=8)
ax.set_title("Ratings cluster at 3 on two items, spread on the rest")
save(fig, "fig2_ratings")

# 3 burnout level: attrition rate + headcount
g = d.groupby("BurnoutRisk", observed=True).agg(n=(E, "size"), att=("Attrition", "mean"))
fig, ax = plt.subplots(figsize=(5.6, 3.2))
ax.bar(g.index.astype(str), g.att * 100, color=BLUE, width=0.55)
for i, (a, n) in enumerate(zip(g.att, g.n)): ax.text(i, a * 100 + 0.8, f"{a*100:.1f}%\n(n={n})", ha="center", color=INK, fontsize=9)
ax.set_ylim(0, 42); ax.set_ylabel("Attrition rate (%)"); ax.grid(axis="x", visible=False)
ax.set_title("Attrition rises sharply with burnout risk level")
save(fig, "fig3_burnout_attrition")

# 4 engagement x overtime attrition
t = d.assign(low=d[E] < 50).groupby(["low", "OverTime"]).Attrition.agg(["size", "mean"])
labs = ["Engaged (>=50)\nno overtime", "Engaged (>=50)\novertime", "Low engagement (<50)\nno overtime", "Low engagement (<50)\novertime"]
vals = [t.loc[(False, "No"), "mean"], t.loc[(False, "Yes"), "mean"], t.loc[(True, "No"), "mean"], t.loc[(True, "Yes"), "mean"]]
ns = [t.loc[k, "size"] for k in [(False, "No"), (False, "Yes"), (True, "No"), (True, "Yes")]]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ax.bar(range(4), np.array(vals) * 100, color=[BLUE, BLUE, BLUE, ORANGE], width=0.6)
for i, (v, n) in enumerate(zip(vals, ns)): ax.text(i, v * 100 + 1, f"{v*100:.1f}%\n(n={n})", ha="center", color=INK, fontsize=9)
ax.set_xticks(range(4)); ax.set_xticklabels(labs, fontsize=8); ax.set_ylim(0, 56); ax.set_ylabel("Attrition rate (%)"); ax.grid(axis="x", visible=False)
ax.set_title("Low engagement plus overtime: nearly half have left")
save(fig, "fig4_eng_ot_attrition")

# 5 engagement by role
r = d.groupby("JobRole")[E].mean().sort_values()
fig, ax = plt.subplots(figsize=(6.4, 3.6)); hbar(ax, r.index, r.values, xmax=100)
ax.set_xlabel("Average Engagement Index"); ax.set_title("Average engagement by job role")
save(fig, "fig5_roles")

# 6 stayed vs left by dimension
dims = ["JobInvolvement", "JobSatisfaction", "EnvironmentSatisfaction", "RelationshipSatisfaction", "WorkLifeBalance"]
m = d.groupby("LeftLabel")[dims].mean()
fig, ax = plt.subplots(figsize=(6.6, 3.5)); x = np.arange(len(dims)); w = 0.36
b1 = ax.bar(x - w / 2, m.loc["Stayed"], w, color=BLUE, label="Stayed"); b2 = ax.bar(x + w / 2, m.loc["Left"], w, color=ORANGE, label="Left")
for bars in (b1, b2):
    for b in bars: ax.text(b.get_x() + b.get_width() / 2, b.get_height() + .03, f"{b.get_height():.2f}", ha="center", fontsize=8, color=INK)
ax.set_xticks(x); ax.set_xticklabels(["Job\nInvolvement", "Job\nSatisfaction", "Environment\nSatisfaction", "Relationship\nSatisfaction", "Work-Life\nBalance"], fontsize=8)
ax.set_ylim(0, 3.4); ax.set_ylabel("Average rating (1-4)"); ax.grid(axis="x", visible=False); ax.legend(frameon=False, ncol=2, loc="upper right")
ax.set_title("Leavers rated every dimension lower")
save(fig, "fig6_stayed_left")

# 7 attrition by engagement quartile
q = pd.qcut(d[E], 4, labels=["Bottom\nquartile", "Q2", "Q3", "Top\nquartile"], duplicates="drop") if d[E].nunique() > 4 else None
qa = d.groupby(q, observed=True).Attrition.mean() * 100
fig, ax = plt.subplots(figsize=(5.6, 3.2)); ax.bar(range(len(qa)), qa.values, color=BLUE, width=0.55)
for i, v in enumerate(qa.values): ax.text(i, v + .5, f"{v:.1f}%", ha="center", color=INK)
ax.set_xticks(range(len(qa))); ax.set_xticklabels(qa.index); ax.set_ylabel("Attrition rate (%)"); ax.set_ylim(0, 31); ax.grid(axis="x", visible=False)
ax.set_title("Attrition by engagement quartile")
save(fig, "fig7_quartiles")

# 8 priority segments
p = an.segment_priority(d).head(6).copy(); p["lab"] = p["JobRole"] + " (" + p["OverTime"].map({"Yes": "overtime", "No": "no OT"}) + ")"
p = p.iloc[::-1]
fig, ax = plt.subplots(figsize=(6.6, 3.3)); hbar(ax, p.lab, p.PriorityScore.values, xmax=55)
ax.set_xlabel("Priority score (0-100)"); ax.set_title("Top intervention segments (n>=15)")
save(fig, "fig8_priority")
print("ok")
