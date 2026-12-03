"""
run_all.py
----------
One-command pipeline runner. Executes every step in order:

    EDA  ->  train & evaluate models  ->  build the interactive dashboard

Run from the project root:
    python src/run_all.py
"""

from __future__ import annotations

import eda
import train_models
import build_dashboard


def main():
    print("=" * 62)
    print("EMPLOYEE ATTRITION ANALYSIS - full pipeline")
    print("=" * 62)

    print("\n[1/3] Exploratory Data Analysis")
    eda.main()

    print("\n[2/3] Model training & evaluation")
    train_models.main()

    print("\n[3/3] Building interactive dashboard")
    build_dashboard.main()

    print("\n" + "=" * 62)
    print("Pipeline complete.")
    print("  - Figures   : outputs/figures/")
    print("  - Metrics   : outputs/metrics.json")
    print("  - Model     : outputs/best_model.joblib")
    print("  - Dashboard : dashboard/index.html  (open in a browser)")
    print("=" * 62)


if __name__ == "__main__":
    main()
