"""Papers 1-2: a second, structurally different benchmark - an Ethiopian soil + seasonal-weather crop table (3 867 field samples, 12 crops, 16 sites).

Why. Every audit claim so far rests on one table (Kaggle Crop_recommendation: 22 crops x 100 rows, generator-like). This table is real-looking and imbalanced
(Teff 1 260 rows ... Fallow 26), and its 21 seasonal weather columns take only 16 distinct values: they identify the SITE, not the field. Questions:
  S  structure          sites, rows and crops per site, how much of the label is already given by the site (site-majority baseline).
  A  split audit        random stratified 5-fold vs leave-site-out (GroupKFold): does the headline accuracy survive a new site?
  B  feature groups     all / soil only / weather only (site identifier) / soil + soil colour only: what carries the label?
  C  within-site null   labels permuted WITHIN each site (keeps the site's crop mix, destroys the soil->crop link) with a soil-only model: the gap between
                        the real run and the null is the soil information beyond the site prior.
Metrics: accuracy, macro-F1 (the table is imbalanced), balanced accuracy. Intervals are over repeats / folds / permutations.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.model_selection import GroupKFold, StratifiedKFold

from . import stats
from .models import xgboost_small

SOIL_NUM = ["Ph", "K", "P", "N", "Zn", "S"]


def load(csv_path) -> tuple[pd.DataFrame, np.ndarray, list[str], list[str]]:
    df = pd.read_csv(csv_path)
    weather = [c for c in df.columns if c not in SOIL_NUM + ["Soilcolor", "label"]]
    site = pd.factorize(df[weather].round(6).astype(str).agg("|".join, axis=1))[0]
    return df, site, weather, sorted(df["Soilcolor"].unique())


def design(df: pd.DataFrame, weather: list[str], colours: list[str], group: str) -> np.ndarray:
    cols = {"all": SOIL_NUM + weather, "soil": SOIL_NUM, "weather": weather, "soil_colour": SOIL_NUM}[group]
    X = df[cols].to_numpy(float)
    if group in ("all", "soil_colour"):
        X = np.hstack([X, np.stack([(df["Soilcolor"] == c).to_numpy(float) for c in colours], axis=1)])
    return X


def _scores(y, pred, labels):
    return {"accuracy": float((y == pred).mean()), "macro_f1": float(f1_score(y, pred, average="macro", labels=labels, zero_division=0)),
            "balanced_accuracy": float(balanced_accuracy_score(y, pred))}


def _fit_predict(name, Xtr, ytr, Xte, seed, n_classes, n_trees):
    if name == "rf":
        return RandomForestClassifier(n_estimators=n_trees, n_jobs=-1, random_state=seed).fit(Xtr, ytr).predict(Xte)
    classes = np.unique(ytr)
    m = xgboost_small(seed).fit(Xtr, np.searchsorted(classes, ytr))
    return classes[m.predict(Xte)]


def _majority(ytr, n_classes):
    return int(np.bincount(ytr, minlength=n_classes).argmax())


def _site_majority(ytr, str_, ste, n_classes):
    glob = _majority(ytr, n_classes)
    table = {s: int(np.bincount(ytr[str_ == s], minlength=n_classes).argmax()) for s in np.unique(str_)}
    return np.array([table.get(s, glob) for s in ste])


def run(csv_path, seed: int = 0, n_repeats: int = 5, n_trees: int = 200, n_perm: int = 20, models=("rf", "xgb")) -> dict:
    warnings.filterwarnings("ignore")
    df, site, weather, colours = load(csv_path)
    labels_txt = sorted(df["label"].unique())
    y = np.searchsorted(labels_txt, df["label"].to_numpy())
    K = len(labels_txt)
    lab = list(range(K))
    n_sites = int(site.max() + 1)

    structure = {"rows": int(len(df)), "sites": n_sites, "rows_per_site": {"min": int(np.bincount(site).min()), "max": int(np.bincount(site).max())},
                 "crops_per_site_mean": float(np.mean([len(set(y[site == s])) for s in range(n_sites)])),
                 "class_counts": {labels_txt[c]: int((y == c).sum()) for c in range(K)},
                 "majority_class_share": float(np.bincount(y).max() / len(y)),
                 "site_majority_share_in_sample": float(sum(np.bincount(y[site == s]).max() for s in range(n_sites)) / len(y)),
                 "weather_columns": len(weather), "weather_vectors_equal_site_id": bool(df[weather].drop_duplicates().shape[0] == n_sites)}

    res: dict = {}

    def put(split, arm, m):
        for k, v in m.items():
            res.setdefault(split, {}).setdefault(arm, {}).setdefault(k, []).append(v)

    splits = {"random_5fold": lambda r: list(StratifiedKFold(5, shuffle=True, random_state=seed + r).split(np.zeros(len(y)), y)),
              "leave_site_out": lambda r: list(GroupKFold(n_splits=min(8, n_sites)).split(np.zeros(len(y)), y, site))}
    for split, make in splits.items():
        reps = n_repeats if split == "random_5fold" else 1
        for r in range(reps):
            folds = make(r)
            preds = {}
            for tr, te in folds:
                preds.setdefault("majority", np.zeros(len(y), int))[te] = _majority(y[tr], K)
                preds.setdefault("site_majority", np.zeros(len(y), int))[te] = _site_majority(y[tr], site[tr], site[te], K)
                for g in ("all", "soil", "weather", "soil_colour"):
                    X = design(df, weather, colours, g)
                    for mname in models:
                        preds.setdefault(f"{mname}:{g}", np.zeros(len(y), int))[te] = _fit_predict(mname, X[tr], y[tr], X[te], seed + r, K, n_trees)
            # one pooled score per repeat (out-of-fold predictions of all folds); leave-site-out has one 'repeat'
            for arm, p in preds.items():
                put(split, arm, _scores(y, p, lab))
            if split == "leave_site_out":
                for arm, p in preds.items():
                    per_site = [float((p[site == s] == y[site == s]).mean()) for s in range(n_sites)]
                    res.setdefault("leave_site_out_per_site_accuracy", {}).setdefault(arm, {}).setdefault("accuracy", []).extend(per_site)

    # C: within-site label permutation null, soil-only model, random 5-fold
    X_soil = design(df, weather, colours, "soil_colour")
    null: dict = {"accuracy": [], "macro_f1": [], "balanced_accuracy": []}
    real_perm = None
    for b in range(n_perm + 1):
        g = np.random.default_rng(seed * 7919 + b)
        yb = y.copy()
        if b > 0:
            for s in range(n_sites):
                idx = np.flatnonzero(site == s)
                yb[idx] = y[g.permutation(idx)]
        pred = np.zeros(len(y), int)
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(X_soil, yb):
            pred[te] = _fit_predict("rf", X_soil[tr], yb[tr], X_soil[te], seed, K, max(50, n_trees // 2))
        sc = _scores(yb, pred, lab)
        if b == 0:
            real_perm = sc
        else:
            for k, v in sc.items():
                null[k].append(v)
    sm = {"accuracy": float((y == _site_majority_oof(y, site, K, seed)).mean())}
    within_site = {"real": real_perm, "null_mean": {k: float(np.mean(v)) for k, v in null.items()}, "null_q95": {k: float(np.quantile(v, 0.95)) for k, v in null.items()},
                   "p_value_accuracy": float((1 + np.sum(np.array(null["accuracy"]) >= real_perm["accuracy"])) / (n_perm + 1)),
                   "p_value_macro_f1": float((1 + np.sum(np.array(null["macro_f1"]) >= real_perm["macro_f1"])) / (n_perm + 1)),
                   "n_perm": n_perm, "site_majority_oof": sm,
                   "note": "real = soil-only RF on the true labels; null = same model with labels permuted within each site; features: soil numeric + soil colour"}

    summary = {sp: {arm: {m: stats.mean_ci(v) for m, v in mets.items()} for arm, mets in arms.items()} for sp, arms in res.items()}
    return {"protocol": {"models": list(models), "n_repeats": n_repeats, "trees": n_trees, "n_perm": n_perm,
                         "leave_site_out": "GroupKFold(8) over the 16 sites (weather vector = site id); one pooled out-of-fold score per arm plus per-site accuracies",
                         "feature_groups": {"all": "soil numeric + soil colour + 21 weather", "soil": "soil numeric only", "weather": "21 weather columns (identify the site)",
                                            "soil_colour": "soil numeric + soil colour"}},
            "structure": structure, "results": summary, "within_site_permutation_null": within_site}


def _site_majority_oof(y, site, K, seed):
    pred = np.zeros(len(y), int)
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(np.zeros(len(y)), y):
        pred[te] = _site_majority(y[tr], site[tr], site[te], K)
    return pred


__all__ = ["run", "load", "design"]
