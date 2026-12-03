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

    text_summary(df)
    print(f"All figures written to {os.path.join('outputs', 'figures')}/")


if __name__ == "__main__":
    main()
