"""
train_models.py
---------------
Model training and evaluation (Methodology steps 5 & 6).

Trains three classifiers from the project brief:
    - Logistic Regression
    - Decision Tree
    - Random Forest   (recommended starting model)

For each model it reports Accuracy, Precision, Recall, F1 and ROC-AUC on a
held-out test set, draws a confusion matrix, and (for Random Forest) the
feature-importance ranking. The best model by F1 is saved with joblib.

It also exports dashboard/dashboard_data.json, which powers the interactive
dashboard, and a small self-contained logistic model (coefficients + feature
means/stds) so the dashboard can score a what-if employee in the browser.

Run:  python src/train_models.py
"""

from __future__ import annotations

import json
import os

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from data_preprocessing import (PROJECT_ROOT, build_preprocessor, clean_data,
                                load_data, split_features_target)

OUT_DIR = os.path.join(PROJECT_ROOT, "outputs")
DASH_DIR = os.path.join(PROJECT_ROOT, "dashboard")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(DASH_DIR, exist_ok=True)

RANDOM_STATE = 42


# --------------------------------------------------------------------------- #
# Model zoo
# --------------------------------------------------------------------------- #
def get_models():
    """Return the three models. class_weight='balanced' compensates for the
    ~16% attrition rate so the models don't ignore the minority 'leave' class.
    """
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=5, class_weight="balanced", random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, max_depth=None, class_weight="balanced",
            n_jobs=-1, random_state=RANDOM_STATE),
    }


# --------------------------------------------------------------------------- #
# Evaluation helpers
# --------------------------------------------------------------------------- #
def evaluate(name, pipe, X_test, y_test):
    y_pred = pipe.predict(X_test)
    y_proba = pipe.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_pred)
    return {
        "model": name,
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_test, y_proba), 4),
        "confusion_matrix": cm.tolist(),
    }


def plot_confusion(name, cm):
    fig, ax = plt.subplots(figsize=(4, 3.5))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Stay", "Leave"])
    ax.set_yticks([0, 1]); ax.set_yticklabels(["Stay", "Leave"])
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
    ax.set_title(f"Confusion Matrix\n{name}")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black",
                    fontweight="bold")
    fig.colorbar(im, fraction=0.046, pad=0.04)
    slug = name.lower().replace(" ", "_")
    path = os.path.join(OUT_DIR, f"confusion_{slug}.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def feature_importances(pipe, X):
    """Pull Random-Forest importances and map them back to readable names."""
    pre = pipe.named_steps["pre"]
    model = pipe.named_steps["clf"]
    names = pre.get_feature_names_out()
    # strip the 'num__' / 'cat__' prefixes the ColumnTransformer adds
    names = [n.split("__", 1)[-1] for n in names]
    imp = model.feature_importances_
    s = pd.Series(imp, index=names).sort_values(ascending=False)
    return s


def plot_feature_importance(s, top=15):
    top_s = s.head(top)[::-1]
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.barh(top_s.index, top_s.values, color="#6366f1")
    ax.set_title(f"Top {top} Feature Importances (Random Forest)")
    ax.set_xlabel("Importance")
    path = os.path.join(OUT_DIR, "feature_importance.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
# Browser-side predictor: a compact standardized logistic regression on an
# interpretable subset of features, exported as plain numbers for the dashboard.
# --------------------------------------------------------------------------- #
PREDICTOR_FEATURES = [
    "Age", "MonthlyIncome", "JobSatisfaction", "OverTime_bin",
    "YearsAtCompany", "JobLevel", "DistanceFromHome", "WorkLifeBalance",
    "EnvironmentSatisfaction", "TotalWorkingYears", "StockOptionLevel",
    "JobInvolvement", "NumCompaniesWorked", "YearsSinceLastPromotion",
]


def build_browser_predictor(df):
    data = df.copy()
    data["OverTime_bin"] = (data["OverTime"] == "Yes").astype(int)
    X = data[PREDICTOR_FEATURES].astype(float)
    y = data["Attrition"].astype(int)

    scaler = StandardScaler().fit(X)
    Xs = scaler.transform(X)
    lr = LogisticRegression(max_iter=1000, class_weight="balanced",
                            random_state=RANDOM_STATE).fit(Xs, y)

    return {
        "features": PREDICTOR_FEATURES,
        "means": [round(float(m), 6) for m in scaler.mean_],
        "stds": [round(float(s), 6) for s in scaler.scale_],
        "coef": [round(float(c), 6) for c in lr.coef_[0]],
        "intercept": round(float(lr.intercept_[0]), 6),
    }


# --------------------------------------------------------------------------- #
# Dashboard data export
# --------------------------------------------------------------------------- #
def segment_rate(df, col):
    g = df.groupby(col)["Attrition"].agg(["mean", "count"])
    return [
        {"label": str(idx), "rate": round(row["mean"] * 100, 1),
         "count": int(row["count"])}
        for idx, row in g.iterrows()
    ]


def income_band_rate(df):
    bands = pd.cut(df["MonthlyIncome"],
                   bins=[0, 3000, 5000, 7500, 10000, 100000],
                   labels=["<3k", "3-5k", "5-7.5k", "7.5-10k", "10k+"])
    g = df.groupby(bands, observed=True)["Attrition"].mean().mul(100).round(1)
    return [{"label": str(i), "rate": float(v)} for i, v in g.items()]


def age_band_rate(df):
    bands = pd.cut(df["Age"], bins=[17, 25, 30, 35, 40, 45, 60],
                   labels=["18-25", "26-30", "31-35", "36-40", "41-45", "46+"])
    g = df.groupby(bands, observed=True)["Attrition"].mean().mul(100).round(1)
    return [{"label": str(i), "rate": float(v)} for i, v in g.items()]


RECORD_COLUMNS = [
    "Age", "Department", "JobRole", "OverTime", "MonthlyIncome",
    "MaritalStatus", "Gender", "BusinessTravel", "JobSatisfaction",
    "WorkLifeBalance", "JobLevel", "YearsAtCompany", "EnvironmentSatisfaction",
    "EducationField", "StockOptionLevel", "TotalWorkingYears", "Attrition",
]


def export_records(df):
    """Row-level slice of the data so the dashboard can cross-filter and
    recompute attrition rates live in the browser."""
    recs = df[RECORD_COLUMNS].to_dict(orient="records")
    path = os.path.join(DASH_DIR, "employees.json")
    with open(path, "w") as f:
        json.dump(recs, f, separators=(",", ":"))
    print(f"  exported {os.path.relpath(path, PROJECT_ROOT)} "
          f"({len(recs)} records)")


def export_dashboard_data(df, results, importances, predictor):
    n = len(df)
    leavers = int(df["Attrition"].sum())
    data = {
        "generated_from": "IBM HR Analytics Employee Attrition dataset",
        "kpis": {
            "total_employees": n,
            "attrition_count": leavers,
            "attrition_rate": round(leavers / n * 100, 1),
            "avg_monthly_income": int(df["MonthlyIncome"].mean()),
            "avg_age": round(float(df["Age"].mean()), 1),
            "overtime_share": round((df["OverTime"] == "Yes").mean() * 100, 1),
        },
        "by_department": segment_rate(df, "Department"),
        "by_jobrole": segment_rate(df, "JobRole"),
        "by_overtime": segment_rate(df, "OverTime"),
        "by_maritalstatus": segment_rate(df, "MaritalStatus"),
        "by_businesstravel": segment_rate(df, "BusinessTravel"),
        "by_gender": segment_rate(df, "Gender"),
        "by_jobsatisfaction": segment_rate(df, "JobSatisfaction"),
        "by_income_band": income_band_rate(df),
        "by_age_band": age_band_rate(df),
        "model_results": results,
        "feature_importance": [
            {"feature": k, "importance": round(float(v), 4)}
            for k, v in importances.head(15).items()
        ],
        "predictor": predictor,
    }
    path = os.path.join(DASH_DIR, "dashboard_data.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"  exported {os.path.relpath(path, PROJECT_ROOT)}")
    return data


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    print("Loading & cleaning data...")
    df = clean_data(load_data())
    X, y = split_features_target(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)
    print(f"  train={len(X_train)}  test={len(X_test)}  "
          f"(attrition rate {y.mean()*100:.1f}%)")

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    results = []
    fitted = {}

    print("\nTraining models...")
    for name, clf in get_models().items():
        pipe = Pipeline(steps=[("pre", build_preprocessor(X)), ("clf", clf)])
        cv_f1 = cross_val_score(pipe, X_train, y_train, cv=cv,
                                scoring="f1", n_jobs=-1).mean()
        pipe.fit(X_train, y_train)
        res = evaluate(name, pipe, X_test, y_test)
        res["cv_f1"] = round(float(cv_f1), 4)
        results.append(res)
        fitted[name] = pipe
        plot_confusion(name, np.array(res["confusion_matrix"]))
        print(f"  {name:<22} acc={res['accuracy']:.3f}  "
              f"prec={res['precision']:.3f}  rec={res['recall']:.3f}  "
              f"f1={res['f1']:.3f}  auc={res['roc_auc']:.3f}")

    # Best model by F1 (balances precision & recall on the minority class).
    best = max(results, key=lambda r: r["f1"])
    best_name = best["model"]
    print(f"\nBest model by F1: {best_name} (F1={best['f1']:.3f})")

    # Feature importance from Random Forest regardless of best, since it is
    # the most interpretable for "which factors drive attrition".
    rf_imp = feature_importances(fitted["Random Forest"], X)
    plot_feature_importance(rf_imp)

    # Persist artefacts.
    joblib.dump(fitted[best_name], os.path.join(OUT_DIR, "best_model.joblib"))
    with open(os.path.join(OUT_DIR, "metrics.json"), "w") as f:
        json.dump({"best_model": best_name, "results": results}, f, indent=2)
    print(f"  saved outputs/best_model.joblib + outputs/metrics.json")

    predictor = build_browser_predictor(df)
    export_dashboard_data(df, results, rf_imp, predictor)
    export_records(df)
    print("\nDone.")


if __name__ == "__main__":
    main()
