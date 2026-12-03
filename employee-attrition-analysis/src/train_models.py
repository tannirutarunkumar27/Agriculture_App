"""
train_models.py
---------------
Model training, tuning and evaluation (Methodology steps 5 & 6).

Classifiers compared:
    - Logistic Regression
    - Decision Tree
    - Random Forest
    - Gradient Boosting (HistGradientBoosting)   <- usually the strongest here

Why this pipeline is built the way it is
----------------------------------------
Only ~16% of employees leave, so **accuracy is misleading**: always predicting
"stays" already scores ~84%. Two techniques make the results both better and
honest:

1. Hyperparameter tuning (RandomizedSearchCV) optimises ROC-AUC, which does not
   depend on any threshold and measures how well the model *ranks* risky
   employees.
2. Threshold optimisation: instead of the default 0.5 cut-off, each model's
   decision threshold is chosen on out-of-fold data to maximise F1. This is the
   single biggest lever for precision / F1 / accuracy on imbalanced data.

Every model is reported at its own tuned threshold; the best model is picked by
F1 and saved with its threshold. dashboard/dashboard_data.json is exported for
the interactive dashboard, together with a small logistic model so the dashboard
can score a what-if employee in the browser.

Run:  python src/train_models.py
"""

from __future__ import annotations

import json
import os
import warnings

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import (HistGradientBoostingClassifier,
                              RandomForestClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_recall_curve, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import (RandomizedSearchCV, StratifiedKFold,
                                     cross_val_predict, train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from data_preprocessing import (PROJECT_ROOT, build_preprocessor, clean_data,
                                load_data, split_features_target)

warnings.filterwarnings("ignore")  # quiet sklearn convergence/search chatter
OUT_DIR = os.path.join(PROJECT_ROOT, "outputs")
DASH_DIR = os.path.join(PROJECT_ROOT, "dashboard")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(DASH_DIR, exist_ok=True)

RANDOM_STATE = 42
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)


# --------------------------------------------------------------------------- #
# Model zoo + hyperparameter search spaces
# --------------------------------------------------------------------------- #
def get_models():
    """Each entry: (estimator, param distribution, n_iter for the search).

    class_weight='balanced' keeps the minority 'leave' class in play; tuning
    then finds the settings that rank employees best (ROC-AUC).
    """
    return {
        "Logistic Regression": (
            LogisticRegression(max_iter=2000, class_weight="balanced",
                               random_state=RANDOM_STATE),
            {"clf__C": [0.01, 0.03, 0.1, 0.3, 1, 3, 10]},
            7,
        ),
        "Decision Tree": (
            DecisionTreeClassifier(class_weight="balanced",
                                   random_state=RANDOM_STATE),
            {"clf__max_depth": [3, 4, 5, 6, 8, 10],
             "clf__min_samples_leaf": [5, 10, 20, 30],
             "clf__min_samples_split": [2, 10, 20]},
            20,
        ),
        "Random Forest": (
            RandomForestClassifier(n_jobs=-1, random_state=RANDOM_STATE),
            {"clf__n_estimators": [300, 500],
             "clf__max_depth": [None, 6, 10, 16],
             "clf__min_samples_leaf": [1, 2, 4, 8],
             "clf__max_features": ["sqrt", 0.3, 0.5],
             "clf__class_weight": ["balanced", "balanced_subsample"]},
            20,
        ),
        "Gradient Boosting": (
            HistGradientBoostingClassifier(class_weight="balanced",
                                           random_state=RANDOM_STATE),
            {"clf__learning_rate": [0.03, 0.05, 0.1],
             "clf__max_depth": [None, 3, 5],
             "clf__max_leaf_nodes": [15, 31, 63],
             "clf__l2_regularization": [0.0, 1.0, 5.0],
             "clf__max_iter": [200, 400]},
            20,
        ),
    }


# --------------------------------------------------------------------------- #
# Threshold optimisation
# --------------------------------------------------------------------------- #
def best_threshold(y_true, proba):
    """Return the probability threshold that maximises F1, found on the given
    (out-of-fold) predictions.
    """
    prec, rec, thr = precision_recall_curve(y_true, proba)
    # precision_recall_curve returns one more precision/recall point than
    # thresholds; align by dropping the last point.
    f1 = 2 * prec[:-1] * rec[:-1] / (prec[:-1] + rec[:-1] + 1e-9)
    if len(thr) == 0:
        return 0.5
    return float(thr[int(np.argmax(f1))])


def metrics_at(y_true, proba, thr):
    y_pred = (proba >= thr).astype(int)
    cm = confusion_matrix(y_true, y_pred)
    return {
        "accuracy": round(accuracy_score(y_true, y_pred), 4),
        "precision": round(precision_score(y_true, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_true, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_true, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_true, proba), 4),
        "threshold": round(float(thr), 3),
        "confusion_matrix": cm.tolist(),
    }


# --------------------------------------------------------------------------- #
# Plots
# --------------------------------------------------------------------------- #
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
    fig.savefig(os.path.join(OUT_DIR, f"confusion_{name.lower().replace(' ', '_')}.png"),
                dpi=120, bbox_inches="tight")
    plt.close(fig)


def feature_importances(pipe, X):
    """Random-Forest importances mapped back to readable names."""
    pre = pipe.named_steps["pre"]
    names = [n.split("__", 1)[-1] for n in pre.get_feature_names_out()]
    imp = pipe.named_steps["clf"].feature_importances_
    return pd.Series(imp, index=names).sort_values(ascending=False)


def plot_feature_importance(s, top=15):
    top_s = s.head(top)[::-1]
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.barh(top_s.index, top_s.values, color="#6366f1")
    ax.set_title(f"Top {top} Feature Importances (Random Forest)")
    ax.set_xlabel("Importance")
    fig.savefig(os.path.join(OUT_DIR, "feature_importance.png"),
                dpi=120, bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
# Browser predictor (compact standardized logistic regression)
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
    lr = LogisticRegression(max_iter=2000, class_weight="balanced",
                            random_state=RANDOM_STATE).fit(scaler.transform(X), y)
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
RECORD_COLUMNS = [
    "Age", "Department", "JobRole", "OverTime", "MonthlyIncome",
    "MaritalStatus", "Gender", "BusinessTravel", "JobSatisfaction",
    "WorkLifeBalance", "JobLevel", "YearsAtCompany", "EnvironmentSatisfaction",
    "EducationField", "StockOptionLevel", "TotalWorkingYears", "Attrition",
]


def export_records(df):
    recs = df[RECORD_COLUMNS].to_dict(orient="records")
    with open(os.path.join(DASH_DIR, "employees.json"), "w") as f:
        json.dump(recs, f, separators=(",", ":"))
    print(f"  exported dashboard/employees.json ({len(recs)} records)")


def segment_rate(df, col):
    g = df.groupby(col)["Attrition"].agg(["mean", "count"])
    return [{"label": str(i), "rate": round(r["mean"] * 100, 1),
             "count": int(r["count"])} for i, r in g.iterrows()]


def income_band_rate(df):
    bands = pd.cut(df["MonthlyIncome"], bins=[0, 3000, 5000, 7500, 10000, 100000],
                   labels=["<3k", "3-5k", "5-7.5k", "7.5-10k", "10k+"])
    g = df.groupby(bands, observed=True)["Attrition"].mean().mul(100).round(1)
    return [{"label": str(i), "rate": float(v)} for i, v in g.items()]


def age_band_rate(df):
    bands = pd.cut(df["Age"], bins=[17, 25, 30, 35, 40, 45, 60],
                   labels=["18-25", "26-30", "31-35", "36-40", "41-45", "46+"])
    g = df.groupby(bands, observed=True)["Attrition"].mean().mul(100).round(1)
    return [{"label": str(i), "rate": float(v)} for i, v in g.items()]


def export_dashboard_data(df, results, best_name, importances, predictor):
    n, leavers = len(df), int(df["Attrition"].sum())
    data = {
        "generated_from": "IBM HR Analytics Employee Attrition dataset",
        "best_model": best_name,
        "kpis": {
            "total_employees": n, "attrition_count": leavers,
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
        "feature_importance": [{"feature": k, "importance": round(float(v), 4)}
                               for k, v in importances.head(15).items()],
        "predictor": predictor,
    }
    with open(os.path.join(DASH_DIR, "dashboard_data.json"), "w") as f:
        json.dump(data, f, indent=2)
    print("  exported dashboard/dashboard_data.json")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    print("Loading & cleaning data...")
    df = clean_data(load_data())
    X, y = split_features_target(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)
    base = y.mean() * 100
    print(f"  train={len(X_train)}  test={len(X_test)}  attrition={base:.1f}%")
    print(f"  baseline (predict 'stays' for all) accuracy = {100 - base:.1f}%\n")

    results, fitted, thresholds = [], {}, {}
    print("Tuning & evaluating models (ROC-AUC search + F1 threshold)...")
    for name, (clf, grid, n_iter) in get_models().items():
        pipe = Pipeline([("pre", build_preprocessor(X)), ("clf", clf)])
        search = RandomizedSearchCV(pipe, grid, n_iter=n_iter, scoring="roc_auc",
                                    cv=CV, n_jobs=-1, random_state=RANDOM_STATE)
        search.fit(X_train, y_train)
        best_est = search.best_estimator_

        # tune threshold on out-of-fold probabilities (no test leakage)
        oof = cross_val_predict(best_est, X_train, y_train, cv=CV,
                                method="predict_proba", n_jobs=-1)[:, 1]
        thr = best_threshold(y_train, oof)

        proba_test = best_est.predict_proba(X_test)[:, 1]
        res = {"model": name, "cv_auc": round(search.best_score_, 4),
               **metrics_at(y_test, proba_test, thr)}
        results.append(res)
        fitted[name] = best_est
        thresholds[name] = thr
        plot_confusion(name, np.array(res["confusion_matrix"]))
        print(f"  {name:<20} AUC={res['roc_auc']:.3f}  acc={res['accuracy']:.3f}  "
              f"prec={res['precision']:.3f}  rec={res['recall']:.3f}  "
              f"f1={res['f1']:.3f}  thr={thr:.2f}")

    # select by F1 (balances precision & recall), break ties by ROC-AUC
    best = max(results, key=lambda r: (r["f1"], r["roc_auc"]))
    best_name = best["model"]
    print(f"\nBest model by F1: {best_name} "
          f"(F1={best['f1']:.3f}, AUC={best['roc_auc']:.3f}, "
          f"threshold={best['threshold']:.2f})")

    # feature importance always from Random Forest (interpretable)
    rf_imp = feature_importances(fitted["Random Forest"], X)
    plot_feature_importance(rf_imp)

    joblib.dump({"pipeline": fitted[best_name], "threshold": thresholds[best_name],
                 "model": best_name}, os.path.join(OUT_DIR, "best_model.joblib"))
    with open(os.path.join(OUT_DIR, "metrics.json"), "w") as f:
        json.dump({"best_model": best_name, "baseline_accuracy": round(100 - base, 2),
                   "results": results}, f, indent=2)
    print("  saved outputs/best_model.joblib + outputs/metrics.json")

    export_dashboard_data(df, results, best_name, rf_imp, build_browser_predictor(df))
    export_records(df)
    print("\nDone.")


if __name__ == "__main__":
    main()
