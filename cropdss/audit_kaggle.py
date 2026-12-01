"""Paper 1 evidence: how saturated is the Kaggle Crop_recommendation benchmark?

Produces a metrics dict (no plotting here). Everything reported in the paper comes from this
output (ADR-004). Models are deliberately plain and equally budgeted.
"""

from __future__ import annotations

import time
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from . import stats
from .splits import assert_disjoint_rows, repeated_stratified_kfold

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def _models(seed: int) -> dict:
    return {
        "decision_tree_full": lambda: DecisionTreeClassifier(random_state=seed),
        "random_forest_100": lambda: RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1),
        "xgboost_100": lambda: XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, subsample=0.8,
                                              colsample_bytree=0.8, random_state=seed, n_jobs=-1,
                                              tree_method="hist", verbosity=0),
        "logistic_regression": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
    }


def duplicate_audit(df: pd.DataFrame) -> dict:
    feat_dup = int(df.duplicated(subset=FEATURES).sum())
    full_dup = int(df.duplicated().sum())
    # identical features but different label would be label noise
    conflicts = int((df.groupby(FEATURES)["label"].nunique() > 1).sum()) if feat_dup else 0
    return {"rows": int(len(df)), "classes": int(df["label"].nunique()),
            "rows_per_class_min": int(df["label"].value_counts().min()),
            "rows_per_class_max": int(df["label"].value_counts().max()),
            "duplicate_feature_rows": feat_dup, "duplicate_full_rows": full_dup,
            "feature_duplicates_with_conflicting_labels": conflicts,
            "missing_cells": int(df[FEATURES].isna().sum().sum())}


def near_duplicate_audit(X: np.ndarray, y: np.ndarray, seed: int, quantiles=(0.01, 0.05, 0.5)) -> dict:
    """Distance from each held-out row to its nearest training row (standardised space, one 5-fold
    repeat) versus the typical nearest-neighbour distance *within* the training set."""
    d_test, d_train = [], []
    for _, _, tr, te in repeated_stratified_kfold(y, 5, 1, seed):
        assert_disjoint_rows(tr, te)
        sc = StandardScaler().fit(X[tr])
        Xtr, Xte = sc.transform(X[tr]), sc.transform(X[te])
        nn = NearestNeighbors(n_neighbors=2).fit(Xtr)
        d_test.append(nn.kneighbors(Xte, n_neighbors=1)[0][:, 0])
        d_train.append(nn.kneighbors(Xtr, n_neighbors=2)[0][:, 1])   # exclude self
    dt, dr = np.concatenate(d_test), np.concatenate(d_train)
    return {"test_to_nearest_train": {f"q{q}": float(np.quantile(dt, q)) for q in quantiles},
            "train_to_nearest_train": {f"q{q}": float(np.quantile(dr, q)) for q in quantiles},
            "share_test_rows_within_0.05_of_train": float((dt < 0.05).mean())}


def depth_curve(X, y, seed: int, depths=(1, 2, 3, 4, 5, 6, 8, 10, 12, None), n_repeats: int = 3) -> dict:
    out = {}
    for d in depths:
        accs = []
        for _, _, tr, te in repeated_stratified_kfold(y, 5, n_repeats, seed):
            m = DecisionTreeClassifier(max_depth=d, random_state=seed).fit(X[tr], y[tr])
            accs.append(float((m.predict(X[te]) == y[te]).mean()))
        out["full" if d is None else str(d)] = stats.mean_ci(accs)
    return out


def model_cv(X, y, seed: int, n_repeats: int) -> dict:
    """Repeated stratified 5-fold CV for every model; returns per-fold accuracies and summaries."""
    names = list(_models(seed))
    per_fold = {n: [] for n in names}
    fit_s = {n: 0.0 for n in names}
    n_tr = n_te = None
    for _, _, tr, te in repeated_stratified_kfold(y, 5, n_repeats, seed):
        n_tr, n_te = len(tr), len(te)
        for n, make in _models(seed).items():
            t0 = time.perf_counter()
            m = make().fit(X[tr], y[tr])
            fit_s[n] += time.perf_counter() - t0
            per_fold[n].append(float((m.predict(X[te]) == y[te]).mean()))
    summary = {n: {**stats.mean_ci(a), "fit_seconds_total": fit_s[n]} for n, a in per_fold.items()}
    pairs = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            d = np.array(per_fold[a]) - np.array(per_fold[b])
            pairs[f"{a}__minus__{b}"] = stats.nadeau_bengio(d, n_tr, n_te)
    return {"n_train": n_tr, "n_test": n_te, "n_folds": len(next(iter(per_fold.values()))),
            "per_fold_accuracy": per_fold, "summary": summary, "pairwise_nadeau_bengio": pairs}


def fixed_split_audit(raw_dir, seed: int) -> dict:
    """The repo's frozen 70/15/15 split: how many test errors does each model make, and are the
    differences distinguishable? (Test set is 330 rows: 1 error = 0.30 pp.)"""
    from pathlib import Path

    d = Path(raw_dir)
    tr = pd.read_csv(d / "train_raw.csv")
    te = pd.read_csv(d / "test_raw.csv")
    le = LabelEncoder().fit(pd.concat([tr.label, te.label]))
    Xtr, ytr = tr[FEATURES].to_numpy(), le.transform(tr.label)
    Xte, yte = te[FEATURES].to_numpy(), le.transform(te.label)
    correct = {}
    for n, make in _models(seed).items():
        correct[n] = (make().fit(Xtr, ytr).predict(Xte) == yte)
    errors = {n: int((~c).sum()) for n, c in correct.items()}
    names = list(correct)
    tests = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            tests[f"{a}__vs__{b}"] = {"mcnemar": stats.mcnemar_exact(correct[a], correct[b]),
                                      "paired_bootstrap": stats.paired_bootstrap(correct[a], correct[b], 5000, seed)}
    return {"n_test": int(len(yte)), "errors": errors,
            "accuracy": {n: float(c.mean()) for n, c in correct.items()}, "pairwise": tests}


def run_audit(csv_path, interim_dir, seed: int = 0, n_repeats: int = 10) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    X = df[FEATURES].to_numpy(dtype=float)
    y = LabelEncoder().fit_transform(df["label"])
    return {
        "dataset": duplicate_audit(df),
        "near_duplicates": near_duplicate_audit(X, y, seed),
        "tree_depth_curve": depth_curve(X, y, seed),
        "repeated_cv": model_cv(X, y, seed, n_repeats),
        "fixed_split": fixed_split_audit(interim_dir, seed),
    }
