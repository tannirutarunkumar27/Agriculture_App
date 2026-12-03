"""
predict.py
----------
Load the saved best model and predict attrition for a sample employee
(Methodology step 6: Prediction).

Run:
    python src/predict.py                # scores two built-in example profiles
    python src/predict.py --from-data 5  # scores 5 random rows from the dataset
"""

from __future__ import annotations

import argparse
import os

import joblib
import pandas as pd

from data_preprocessing import (PROJECT_ROOT, clean_data, load_data,
                                split_features_target)

MODEL_PATH = os.path.join(PROJECT_ROOT, "outputs", "best_model.joblib")


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "best_model.joblib not found. Run `python src/train_models.py` first."
        )
    bundle = joblib.load(MODEL_PATH)
    # bundle = {"pipeline", "threshold", "model"}
    return bundle["pipeline"], bundle["threshold"], bundle["model"]


def describe(proba: float) -> str:
    if proba >= 0.60:
        return "HIGH attrition risk"
    if proba >= 0.30:
        return "MODERATE attrition risk"
    return "LOW attrition risk"


def predict_frame(model, thr, X: pd.DataFrame):
    proba = model.predict_proba(X)[:, 1]
    for i in range(len(X)):
        p = proba[i]
        leaves = p >= thr
        label = "Yes (likely to LEAVE)" if leaves else "No (likely to STAY)"
        print(f"  Employee {i + 1}: Attrition={label}  "
              f"P(leave)={p*100:5.1f}%  -> {describe(p)}")


def built_in_examples(reference: pd.DataFrame) -> pd.DataFrame:
    """Two contrasting profiles built on the dataset's own column template so
    they always match the model's expected schema.
    """
    template = reference.drop(columns=["Attrition"]).iloc[0].to_dict()

    high = dict(template)
    high.update(dict(Age=29, OverTime="Yes", JobSatisfaction=1, MonthlyIncome=2800,
                     JobLevel=1, YearsAtCompany=1, WorkLifeBalance=1,
                     MaritalStatus="Single", StockOptionLevel=0,
                     TotalWorkingYears=3))

    low = dict(template)
    low.update(dict(Age=42, OverTime="No", JobSatisfaction=4, MonthlyIncome=12000,
                    JobLevel=4, YearsAtCompany=10, WorkLifeBalance=3,
                    MaritalStatus="Married", StockOptionLevel=2,
                    TotalWorkingYears=20))

    return pd.DataFrame([high, low])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-data", type=int, default=0,
                    help="score N random rows from the real dataset instead")
    args = ap.parse_args()

    model, thr, name = load_model()
    df = clean_data(load_data())
    print(f"Model: {name}  (decision threshold = {thr:.2f})\n")

    if args.from_data > 0:
        sample = df.sample(args.from_data, random_state=1)
        X, y = split_features_target(sample)
        print(f"Scoring {args.from_data} random employees from the dataset:")
        predict_frame(model, thr, X)
        print("\n  (actual labels:",
              ", ".join("Leave" if v else "Stay" for v in y.tolist()), ")")
    else:
        print("Scoring two example employee profiles:\n")
        X = built_in_examples(df)
        print("Profile 1: young, single, overtime, low pay & satisfaction")
        print("Profile 2: senior, married, no overtime, high pay & satisfaction\n")
        predict_frame(model, thr, X)


if __name__ == "__main__":
    main()
