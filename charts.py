import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
import seaborn as sns

AGE_COL = "age"
INCOME_COL = "p_income"
POV_COL = "pov"
URATE_COL = "urate"
COLLEGE_COL = "college"
STATE_COL = "state"
RACE_COL = "raceethnicity"
CAUSE_COL = "cause"
ARMED_COL = "armed"
GENDER_COL = "gender"
MONTH_COL = "month"

PALETTE = ["#1a2744", "#378ADD", "#e24b4a", "#1D9E75", "#EF9F27", "#D4537E", "#534AB7", "#888780"]
MAIN_COLOR = "#1a2744"

sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def _empty_fig(title: str):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.text(0.5, 0.5, "No data available for selected filters",
            ha="center", va="center", fontsize=13, color=MAIN_COLOR)
    ax.set_title(title, fontsize=14, fontweight="bold", color="#111")
    ax.set_axis_off()
    fig.tight_layout()
    return fig


def _finish(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=14, fontweight="bold", color="#111", pad=12)
    ax.set_xlabel(xlabel, fontsize=11, color="#333")
    ax.set_ylabel(ylabel, fontsize=11, color="#333")
    ax.grid(True, alpha=0.2)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)


# ── 1. Pie Chart ─────────────────────────────────────────────────────────────
def pie_chart(df: pd.DataFrame):
    if df.empty or RACE_COL not in df.columns:
        return _empty_fig("Pie Chart: Race / Ethnicity Distribution")
    counts = df[RACE_COL].value_counts()
    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=PALETTE[:len(counts)],
        wedgeprops={"linewidth": 1.5, "edgecolor": "white"},
        textprops={"fontsize": 9},
    )
    for at in autotexts:
        at.set_fontsize(8)
    ax.set_title("Pie Chart: Race / Ethnicity Distribution", fontsize=14, fontweight="bold", color="#111")
    fig.tight_layout()
    return fig


# ── 2. Histogram ─────────────────────────────────────────────────────────────
def histogram(df: pd.DataFrame):
    if df.empty or AGE_COL not in df.columns:
        return _empty_fig("Histogram: Age Distribution of Victims")
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(df[AGE_COL].dropna(), bins=20, kde=True, ax=ax, color=MAIN_COLOR, edgecolor="white")
    _finish(ax, "Histogram: Age Distribution of Victims", "Age (years)", "Count")
    fig.tight_layout()
    return fig


# ── 3. Line Chart ─────────────────────────────────────────────────────────────
def line_chart(df: pd.DataFrame):
    if df.empty or MONTH_COL not in df.columns:
        return _empty_fig("Line Chart: Monthly Incident Trend")
    month_order = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]
    monthly = df[MONTH_COL].value_counts().reindex(month_order, fill_value=0)
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly.index, monthly.values, marker="o", linewidth=2.2,
            color=MAIN_COLOR, markersize=7, markerfacecolor="#378ADD")
    ax.fill_between(range(len(monthly)), monthly.values, alpha=0.12, color=MAIN_COLOR)
    ax.set_xticks(range(len(monthly)))
    ax.set_xticklabels([m[:3] for m in monthly.index], fontsize=9)
    _finish(ax, "Line Chart: Monthly Incident Trend (2015)", "Month", "Number of Incidents")
    fig.tight_layout()
    return fig


# ── 4. Bar Chart ─────────────────────────────────────────────────────────────
def bar_chart(df: pd.DataFrame):
    if df.empty or STATE_COL not in df.columns:
        return _empty_fig("Bar Chart: Top 15 States by Incidents")
    top = df[STATE_COL].value_counts().head(15)
    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.barh(top.index[::-1], top.values[::-1], color=MAIN_COLOR, edgecolor="white")
    for bar, val in zip(bars, top.values[::-1]):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", fontsize=8, color="#444")
    _finish(ax, "Bar Chart: Top 15 States by Incidents", "Number of Incidents", "State")
    fig.tight_layout()
    return fig


# ── 5. Scatter Plot ───────────────────────────────────────────────────────────
def scatter_plot(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Scatter Plot: Personal Income vs Poverty Rate")
    fig, ax = plt.subplots(figsize=(10, 6))
    races = df[RACE_COL].unique() if RACE_COL in df.columns else []
    color_map = {r: PALETTE[i % len(PALETTE)] for i, r in enumerate(races)}
    for race, grp in df.groupby(RACE_COL):
        ax.scatter(grp[INCOME_COL], grp[POV_COL], label=race,
                   color=color_map[race], alpha=0.65, s=50, edgecolors="white", linewidths=0.5)
    _finish(ax, "Scatter Plot: Personal Income vs Poverty Rate", "Personal Income ($)", "Poverty Rate (%)")
    ax.legend(title="Race/Ethnicity", fontsize=8, title_fontsize=8, frameon=True)
    fig.tight_layout()
    return fig


# ── 6. Box Plot ───────────────────────────────────────────────────────────────
def box_plot(df: pd.DataFrame):
    if df.empty or AGE_COL not in df.columns:
        return _empty_fig("Box Plot: Age Distribution by Race/Ethnicity")
    fig, ax = plt.subplots(figsize=(11, 6))
    races = df[RACE_COL].value_counts().index.tolist() if RACE_COL in df.columns else []
    data_by_race = [df[df[RACE_COL] == r][AGE_COL].dropna().tolist() for r in races]
    bp = ax.boxplot(data_by_race, patch_artist=True, notch=False,
                    medianprops={"color": "white", "linewidth": 2})
    for patch, color in zip(bp["boxes"], PALETTE):
        patch.set_facecolor(color)
        patch.set_alpha(0.75)
    ax.set_xticklabels([r[:12] for r in races], fontsize=8, rotation=15)
    _finish(ax, "Box Plot: Age Distribution by Race/Ethnicity", "Race/Ethnicity", "Age (years)")
    fig.tight_layout()
    return fig


# ── 7. Heatmap ────────────────────────────────────────────────────────────────
def heatmap(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Heatmap: Feature Correlation Matrix")
    num_cols = [c for c in [AGE_COL, INCOME_COL, POV_COL, URATE_COL, COLLEGE_COL,
                             "share_white", "share_black", "share_hispanic",
                             "h_income", "county_income", "comp_income"]
                if c in df.columns]
    if len(num_cols) < 2:
        return _empty_fig("Heatmap: Feature Correlation Matrix")
    fig, ax = plt.subplots(figsize=(12, 9))
    corr = df[num_cols].corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
                linewidths=0.5, ax=ax, annot_kws={"size": 8},
                cbar_kws={"shrink": 0.8})
    ax.set_title("Heatmap: Feature Correlation Matrix", fontsize=14, fontweight="bold", color="#111", pad=12)
    plt.xticks(rotation=40, ha="right", fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    fig.tight_layout()
    return fig


# ── 8. Area Chart ─────────────────────────────────────────────────────────────
def area_chart(df: pd.DataFrame):
    if df.empty or RACE_COL not in df.columns or MONTH_COL not in df.columns:
        return _empty_fig("Area Chart: Monthly Incidents by Race/Ethnicity")
    month_order = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]
    top_races = df[RACE_COL].value_counts().head(4).index.tolist()
    fig, ax = plt.subplots(figsize=(12, 6))
    bottom = np.zeros(len(month_order))
    for i, race in enumerate(top_races):
        sub = df[df[RACE_COL] == race][MONTH_COL].value_counts().reindex(month_order, fill_value=0).values
        ax.fill_between(range(len(month_order)), bottom, bottom + sub,
                        alpha=0.75, color=PALETTE[i], label=race)
        bottom += sub
    ax.set_xticks(range(len(month_order)))
    ax.set_xticklabels([m[:3] for m in month_order], fontsize=9)
    _finish(ax, "Area Chart: Monthly Incidents by Race/Ethnicity", "Month", "Number of Incidents")
    ax.legend(title="Race/Ethnicity", fontsize=8, title_fontsize=8, loc="upper right", frameon=True)
    fig.tight_layout()
    return fig


# ── 9. Count Plot ─────────────────────────────────────────────────────────────
def count_plot(df: pd.DataFrame):
    if df.empty or CAUSE_COL not in df.columns:
        return _empty_fig("Count Plot: Frequency of Cause of Death")
    order = df[CAUSE_COL].value_counts().index.tolist()
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.countplot(data=df, x=CAUSE_COL, order=order, ax=ax,
                  palette=PALETTE[:len(order)], edgecolor="white")
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height())}",
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha="center", va="bottom", fontsize=9, color="#333")
    _finish(ax, "Count Plot: Frequency of Cause of Death", "Cause of Death", "Count")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=15, ha="right")
    fig.tight_layout()
    return fig


# ── 10. Violin Plot ───────────────────────────────────────────────────────────
def violin_plot(df: pd.DataFrame):
    if df.empty or AGE_COL not in df.columns or CAUSE_COL not in df.columns:
        return _empty_fig("Violin Plot: Age Distribution by Cause of Death")
    causes = df[CAUSE_COL].value_counts().head(4).index.tolist()
    sub = df[df[CAUSE_COL].isin(causes)]
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.violinplot(data=sub, x=CAUSE_COL, y=AGE_COL, order=causes,
                   ax=ax, palette=PALETTE[:len(causes)], inner="quartile", linewidth=1.2)
    _finish(ax, "Violin Plot: Age Distribution by Cause of Death", "Cause of Death", "Age (years)")
    fig.tight_layout()
    return fig


# ── Bonus: Bubble Chart ───────────────────────────────────────────────────────
def bubble_chart(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Bubble Chart: Income vs Poverty (bubble = college rate)")
    size_col = COLLEGE_COL if COLLEGE_COL in df.columns else AGE_COL
    sizes = df[size_col].fillna(df[size_col].median())
    sizes = 50 + 600 * (sizes - sizes.min()) / (sizes.max() - sizes.min() + 1e-9)
    races = df[RACE_COL].unique() if RACE_COL in df.columns else [None]
    color_map = {r: PALETTE[i % len(PALETTE)] for i, r in enumerate(races)}
    fig, ax = plt.subplots(figsize=(11, 6))
    for race, grp in df.groupby(RACE_COL):
        sz = sizes.loc[grp.index]
        ax.scatter(grp[INCOME_COL], grp[POV_COL], s=sz, alpha=0.55,
                   color=color_map[race], label=race, edgecolors="white", linewidths=0.5)
    _finish(ax, "Bubble Chart: Income vs Poverty Rate (size = college rate)",
            "Personal Income ($)", "Poverty Rate (%)")
    ax.legend(title="Race/Ethnicity", fontsize=8, title_fontsize=8, frameon=True)
    fig.tight_layout()
    return fig
