"""Paper 5: a non-circular faithfulness check. ROAR / ROAR-KAR (Hooker et al. 2019): remove features by an attribution ranking, RETRAIN, and look at the loss.

Deletion/insertion curves (docs/24) evaluate a FIXED model with the same value function that defines Shapley, so a tie between local Shapley and global
importance there is partly structural. Here the model is retrained after the ranked features are replaced by their training mean, so the retrained model cannot
lean on a replaced feature or on out-of-distribution inputs.

Rankings (computed on the training rows for training, on the test rows for evaluation, from the model fitted on the unmodified data):
  local_shap    per-row interventional TreeSHAP |phi| (predicted-class probability for classification; prediction for regression)
  global_perm   one global order from permutation importance on a held-out part of the TRAINING data (same order for every row)
  global_shap   one global order from mean |TreeSHAP| on the training rows
  random        a fresh random order per row
ROAR removes the top-k features per row (score should DROP fast for a good ranking); KAR keeps only the top-k (score should STAY high). Tasks:
  kaggle        random forest, 22 crops, accuracy (the table has no within-class dependence, docs/31, so expect little difference);
  yield         random forest regressor of log yield on the DES national lag features (``real_apy.FEATURES`` without the integer codes), MAE on later years.
Because the interesting question is local vs global, the headline is ``local_shap - global_perm`` and ``local_shap - random`` per k with intervals over repeats.
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

os.environ.setdefault("TQDM_DISABLE", "1")                                  # shap's interventional explainer prints a progress bar per call
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split

from . import real_apy, stats
from .constants import FEATURES

YIELD_FEATURES = ["year0", "lag1", "lag2", "hist_mean", "last3_mean", "area_lag1", "peer_lag1", "hist_n"]


# shap is an optional dependency (pip install shap): it is not in the CI lock file, so it is imported lazily.
def _shap_abs(model, X: np.ndarray, background: np.ndarray, classify: bool, cls: np.ndarray | None = None) -> np.ndarray:
    try:
        import shap
    except ImportError as e:  # pragma: no cover
        raise ImportError("exp_roar needs the optional dependency 'shap' (pip install shap)") from e
    ex = shap.TreeExplainer(model, data=background, feature_perturbation="interventional")
    sv = ex.shap_values(X, check_additivity=False)
    if classify:
        sv = np.asarray(sv)
        if sv.ndim == 3 and sv.shape[0] != len(X):                      # list-style (classes, n, f)
            sv = np.transpose(sv, (1, 2, 0))
        return np.abs(sv[np.arange(len(X)), :, cls])
    return np.abs(np.asarray(sv))


def _permutation_order(model, X, y, classify: bool, rng) -> np.ndarray:
    def loss(Z):
        p = model.predict(Z)
        return float(np.mean(p != y)) if classify else float(np.mean(np.abs(p - y)))

    base = loss(X)
    imp = np.zeros(X.shape[1])
    for j in range(X.shape[1]):
        Z = X.copy()
        Z[:, j] = rng.permutation(Z[:, j])
        imp[j] = loss(Z) - base
    return np.argsort(-imp)


def _mask_top(X: np.ndarray, ranks: np.ndarray, k: int, fill: np.ndarray, keep: bool) -> np.ndarray:
    """``ranks[i]`` lists feature indices from most to least important for row i. ROAR (keep=False): replace the top k by ``fill``; KAR (keep=True): replace all but the top k."""
    Z = X.copy()
    n, f = X.shape
    pos = np.empty_like(ranks)
    np.put_along_axis(pos, ranks, np.tile(np.arange(f), (n, 1)), axis=1)         # pos[i, j] = rank of feature j in row i
    sel = (pos >= k) if keep else (pos < k)
    return np.where(sel, np.tile(fill, (n, 1)), Z)


def _task_kaggle(csv_path, seed: int, n_rows: int):
    df = pd.read_csv(csv_path)
    X, y = df[FEATURES].to_numpy(float), pd.factorize(df["label"])[0]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=seed)
    return Xtr, ytr, Xte, yte, True, list(FEATURES)


def _task_yield(csv_path, seed: int, n_rows: int, train_end: int = 2014, test_years=(2017, 2018)):
    df = real_apy.encode(real_apy.add_lag_features(real_apy.clean_panel(real_apy.load_panel(csv_path, None))))
    df = df[(df["year0"] >= 2008) & (df["year0"] <= 2018)].reset_index(drop=True)
    rng = np.random.default_rng(seed)
    tr_i, te_i = np.flatnonzero(df["year0"] <= train_end), np.flatnonzero(df["year0"].isin(test_years))
    tr_i = rng.choice(tr_i, size=min(n_rows, len(tr_i)), replace=False)
    te_i = rng.choice(te_i, size=min(n_rows // 3, len(te_i)), replace=False)
    X, y = df[YIELD_FEATURES].to_numpy(float), df["log_y"].to_numpy(float)
    return X[tr_i], y[tr_i], X[te_i], y[te_i], False, list(YIELD_FEATURES)


def _score(model, Xte, yte, classify: bool) -> float:
    p = model.predict(Xte)
    return float(np.mean(p == yte)) if classify else float(np.mean(np.abs(p - yte)))


def run(kaggle_csv, panel_csv, seed: int = 0, n_repeats: int = 3, n_rows: int = 6000, n_trees: int = 100, shap_rows: int = 1000, n_background: int = 20, ks_kaggle=(1, 2, 3, 4, 5, 6), ks_yield=(1, 2, 3, 5, 7),
        tasks=("kaggle", "yield")) -> dict:
    raw: dict = {}

    def put(path, v):
        raw.setdefault(path, []).append(v)

    for rep in range(n_repeats):
        s = seed + rep
        for task in tasks:
            Xtr, ytr, Xte, yte, classify, names = (_task_kaggle(kaggle_csv, s, n_rows) if task == "kaggle" else _task_yield(panel_csv, s, n_rows))
            ks = ks_kaggle if task == "kaggle" else ks_yield
            Xte, yte = Xte[:shap_rows], yte[:shap_rows]                                         # TreeSHAP cost is rows x background x trees: keep the evaluated rows bounded
            rng = np.random.default_rng(900_000 + s)
            Model = RandomForestClassifier if classify else RandomForestRegressor
            base = Model(n_estimators=n_trees, random_state=s, n_jobs=-1).fit(Xtr, ytr)
            fill = Xtr.mean(axis=0)
            put(f"{task}/baseline_score", _score(base, Xte, yte, classify))
            bg = Xtr[rng.choice(len(Xtr), size=min(n_background, len(Xtr)), replace=False)]
            cls_tr = base.predict(Xtr).astype(int) if classify else None
            cls_te = base.predict(Xte).astype(int) if classify else None
            sub = rng.choice(len(Xtr), size=min(shap_rows, len(Xtr)), replace=False)                  # TreeSHAP on a subsample of training rows keeps the cost bounded
            phi_tr_sub = _shap_abs(base, Xtr[sub], bg, classify, cls_tr[sub] if classify else None)
            phi_te = _shap_abs(base, Xte, bg, classify, cls_te)
            order_shap = np.argsort(-phi_tr_sub.mean(axis=0))
            hold = rng.choice(len(Xtr), size=min(1500, len(Xtr)), replace=False)
            order_perm = _permutation_order(base, Xtr[hold], ytr[hold], classify, rng)
            # training rows without a TreeSHAP value reuse the global order of the same type; local order is used for the SHAP subsample and the test rows, so the
            # training set is the subsample for the local arm (and the same subsample for every arm: only the ranking differs)
            Xtr_s, ytr_s = Xtr[sub], ytr[sub]
            rankings = {
                "local_shap": (np.argsort(-phi_tr_sub, axis=1), np.argsort(-phi_te, axis=1)),
                "global_perm": (np.tile(order_perm, (len(Xtr_s), 1)), np.tile(order_perm, (len(Xte), 1))),
                "global_shap": (np.tile(order_shap, (len(Xtr_s), 1)), np.tile(order_shap, (len(Xte), 1))),
                "random": (np.array([rng.permutation(Xtr.shape[1]) for _ in range(len(Xtr_s))]), np.array([rng.permutation(Xtr.shape[1]) for _ in range(len(Xte))])),
            }
            ref = Model(n_estimators=n_trees, random_state=s, n_jobs=-1).fit(Xtr_s, ytr_s)
            put(f"{task}/subsample_baseline_score", _score(ref, Xte, yte, classify))
            for mode in ("roar", "kar"):
                for k in ks:
                    for name, (rtr, rte) in rankings.items():
                        m = Model(n_estimators=n_trees, random_state=s, n_jobs=-1).fit(_mask_top(Xtr_s, rtr, k, fill, mode == "kar"), ytr_s)
                        put(f"{task}/{mode}/k{k}/{name}", _score(m, _mask_top(Xte, rte, k, fill, mode == "kar"), yte, classify))
    summary = {p: stats.mean_ci(v) for p, v in raw.items()}
    # headline differences, paired by repeat
    diffs = {}
    for task in tasks:
        for mode in ("roar", "kar"):
            for k in (ks_kaggle if task == "kaggle" else ks_yield):
                for other in ("global_perm", "global_shap", "random"):
                    a, b = np.array(raw[f"{task}/{mode}/k{k}/local_shap"]), np.array(raw[f"{task}/{mode}/k{k}/{other}"])
                    diffs[f"{task}/{mode}/k{k}/local_shap_minus_{other}"] = stats.mean_ci(a - b)
    return {"protocol": {"kaggle": "RF classifier, accuracy, 70/30 stratified split", "yield": "RF regressor log yield, MAE (log), DES national panel, train <= 2014 (subsample), test 2017-18",
                         "removal": "replace by training mean, retrain", "repeats": n_repeats, "trees": n_trees, "rows_train_subsample": shap_rows, "test_rows": shap_rows, "shap_background_rows": n_background,
                         "note": "score = accuracy (kaggle, higher is better) or MAE (yield, lower is better); ROAR: a better ranking gives a WORSE score; KAR: a better ranking gives a BETTER score"},
            "results": summary, "differences": diffs}


__all__ = ["run"]
