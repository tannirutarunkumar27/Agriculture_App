"""
eda.py
------
Exploratory Data Analysis (Methodology step 3).

Studies attrition patterns with charts and saves them to outputs/figures/.
Also prints a short text summary of the strongest attrition drivers.

Run:  python src/eda.py
"""

from __future__ import annotations

import os
import matplotlib

matplotlib.use("Agg")  # headless backend -> save figures without a display
import matplotlib.pyplot as plt
import seaborn as sns

from data_preprocessing import load_data, clean_data, PROJECT_ROOT

sns.set_theme(style="whitegrid")
FIG_DIR = os.path.join(PROJECT_ROOT, "outputs", "figures")
os.makedirs(FIG_DIR, exist_ok=True)

PALETTE = {0: "#2563eb", 1: "#ef4444"}  # stay = blue, leave = red


def _save(fig, name: str):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved {os.path.relpath(path, PROJECT_ROOT)}")


def plot_target_balance(df):
    fig, ax = plt.subplots(figsize=(5, 4))
    counts = df["Attrition"].value_counts().sort_index()
    ax.bar(["Stay (No)", "Leave (Yes)"], counts.values,
           color=["#2563eb", "#ef4444"])
    for i, v in enumerate(counts.values):
        ax.text(i, v + 10, str(v), ha="center", fontweight="bold")
    ax.set_title("Attrition Class Balance")
    ax.set_ylabel("Number of employees")
    _save(fig, "01_attrition_balance.png")


def plot_rate_by_category(df, col, name, order=None):
    """Attrition RATE (%) by a categorical column -- the most useful EDA view."""
    rate = df.groupby(col)["Attrition"].mean().mul(100)
    if order is not None:
        rate = rate.reindex(order)
    rate = rate.sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.barplot(x=rate.values, y=rate.index, ax=ax, color="#ef4444")
    overall = df["Attrition"].mean() * 100
    ax.axvline(overall, color="#111827", ls="--", lw=1,
               label=f"overall {overall:.1f}%")
    for i, v in enumerate(rate.values):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center")
    ax.set_title(f"Attrition Rate by {name}")
    ax.set_xlabel("Attrition rate (%)")
    ax.set_ylabel("")
    ax.legend()
    _save(fig, name_to_file(name))


def name_to_file(name: str) -> str:
    slug = name.lower().replace(" ", "_").replace("/", "_")
    return f"rate_{slug}.png"


def plot_income_by_attrition(df):
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.boxplot(data=df, x="Attrition", y="MonthlyIncome",
                hue="Attrition", palette=PALETTE, legend=False, ax=ax)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Stay", "Leave"])
    ax.set_title("Monthly Income vs Attrition")
    _save(fig, "02_income_vs_attrition.png")


def plot_age_by_attrition(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    for label, grp in df.groupby("Attrition"):
        sns.kdeplot(grp["Age"], ax=ax, fill=True, alpha=0.4,
                    color=PALETTE[label],
                    label="Leave" if label else "Stay")
    ax.set_title("Age Distribution by Attrition")
    ax.legend()
    _save(fig, "03_age_distribution.png")


def plot_correlation(df):
    num = df.select_dtypes(include="number")
    corr = num.corr()["Attrition"].drop("Attrition").sort_values()
    fig, ax = plt.subplots(figsize=(7, 8))
    colors = ["#ef4444" if v > 0 else "#2563eb" for v in corr.values]
    ax.barh(corr.index, corr.values, color=colors)
    ax.set_title("Correlation of Numeric Features with Attrition")
    ax.set_xlabel("Pearson correlation")
    _save(fig, "04_numeric_correlation.png")


def plot_corr_heatmap(df):
    """Correlation heatmap across the main numeric drivers."""
    cols = ["Attrition", "Age", "MonthlyIncome", "JobLevel", "TotalWorkingYears",
            "YearsAtCompany", "YearsInCurrentRole", "YearsWithCurrManager",
            "JobSatisfaction", "WorkLifeBalance", "EnvironmentSatisfaction",
            "StockOptionLevel", "DistanceFromHome"]
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(9, 7.5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                vmin=-1, vmax=1, square=False, linewidths=.5,
                annot_kws={"size": 7}, cbar_kws={"shrink": .8}, ax=ax)
    ax.set_title("Correlation Heatmap of Key Numeric Features")
    _save(fig, "05_correlation_heatmap.png")


def plot_tenure_curve(df):
    """Attrition rate as a function of years at the company."""
    g = df[df["YearsAtCompany"] <= 20].groupby("YearsAtCompany")["Attrition"]
    rate = g.mean().mul(100)
    counts = g.size()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(rate.index, rate.values, marker="o", color="#ef4444", lw=2)
    ax.fill_between(rate.index, rate.values, color="#ef4444", alpha=0.1)
    ax.axhline(df["Attrition"].mean() * 100, color="#111827", ls="--", lw=1,
               label=f"overall {df['Attrition'].mean()*100:.1f}%")
    ax.set_title("Attrition Rate by Years at Company")
    ax.set_xlabel("Years at company"); ax.set_ylabel("Attrition rate (%)")
    ax.legend()
    _save(fig, "06_tenure_curve.png")


def plot_gender_stacked(df):
    """Stacked stay/leave counts by gender."""
    ct = df.groupby(["Gender", "Attrition"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(ct.index, ct[0], label="Stay", color="#2563eb")
    ax.bar(ct.index, ct[1], bottom=ct[0], label="Leave", color="#ef4444")
    for i, g in enumerate(ct.index):
        r = ct.loc[g, 1] / (ct.loc[g, 0] + ct.loc[g, 1]) * 100
        ax.text(i, ct.loc[g].sum() + 10, f"{r:.1f}%", ha="center", fontweight="bold")
    ax.set_title("Attrition by Gender (count, % = attrition rate)")
    ax.set_ylabel("Employees"); ax.legend()
    _save(fig, "07_gender_stacked.png")


def plot_satisfaction_grid(df):
    """Attrition rate across the four satisfaction / balance scales."""
    scales = ["JobSatisfaction", "EnvironmentSatisfaction",
              "WorkLifeBalance", "JobInvolvement"]
    fig, axes = plt.subplots(2, 2, figsize=(9, 7))
    for ax, col in zip(axes.ravel(), scales):
        rate = df.groupby(col)["Attrition"].mean().mul(100)
        ax.bar(rate.index.astype(str), rate.values, color="#d97706")
        ax.axhline(df["Attrition"].mean() * 100, color="#111827", ls="--", lw=.8)
        ax.set_title(col, fontsize=10)
        ax.set_ylabel("Attrition %"); ax.set_xlabel("rating (1=low)")
    fig.suptitle("Attrition Rate by Satisfaction & Balance Ratings", y=1.01)
    fig.tight_layout()
    _save(fig, "08_satisfaction_grid.png")


def plot_education_income(df):
    """Attrition rate by education field and by stock option level."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    ef = df.groupby("EducationField")["Attrition"].mean().mul(100).sort_values()
    axes[0].barh(ef.index, ef.values, color="#6366f1")
    axes[0].set_title("Attrition Rate by Education Field")
    axes[0].set_xlabel("Attrition rate (%)")
    so = df.groupby("StockOptionLevel")["Attrition"].mean().mul(100)
    axes[1].bar(so.index.astype(str), so.values, color="#16a34a")
    axes[1].set_title("Attrition Rate by Stock Option Level")
    axes[1].set_xlabel("Stock option level"); axes[1].set_ylabel("Attrition rate (%)")
    fig.tight_layout()
    _save(fig, "09_education_stock.png")


def text_summary(df):
    print("\n--- EDA summary ----------------------------------------------")
    overall = df["Attrition"].mean() * 100
    print(f"Overall attrition rate: {overall:.1f}%")
    for col in ["OverTime", "Department", "JobRole", "MaritalStatus",
                "BusinessTravel"]:
        rate = df.groupby(col)["Attrition"].mean().mul(100).sort_values(
            ascending=False)
        top = rate.index[0]
        print(f"  Highest-risk {col:<15}: {top} ({rate.iloc[0]:.1f}%)")
    print("--------------------------------------------------------------\n")


def main():
    print("Running EDA...")
    df = clean_data(load_data())

    plot_target_balance(df)
    plot_rate_by_category(df, "Department", "Department")
    plot_rate_by_category(df, "JobRole", "Job Role")
    plot_rate_by_category(df, "OverTime", "OverTime")
    plot_rate_by_category(df, "MaritalStatus", "Marital Status")
    plot_rate_by_category(df, "BusinessTravel", "Business Travel")
    plot_income_by_attrition(df)
    plot_age_by_attrition(df)
    plot_correlation(df)
    plot_corr_heatmap(df)
    plot_tenure_curve(df)
    plot_gender_stacked(df)
    plot_satisfaction_grid(df)
    plot_education_income(df)

    text_summary(df)
    print(f"All figures written to {os.path.join('outputs', 'figures')}/")


if __name__ == "__main__":
    main()
