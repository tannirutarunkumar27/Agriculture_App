"""Faithfulness, stability and counterfactual audit of explanations for the Kaggle crop model (XGBoost, 22 crops).

Per repeat: 70/30 stratified split, XGBoost (frozen preset ``xgboost_small``); ``n_rows`` random test rows are explained for their predicted crop.
Attribution methods: local sampling Shapley (``n_perm`` permutations, training rows as background), global permutation importance and XGBoost gain
importance (one ranking for all rows). Metrics: deletion/insertion areas against random orderings (``faithfulness``), rank stability of the local
attribution under 1 % input noise and across sampling seeds, counterfactual success / cost under the physical HARD_BOUNDS and under the observed
training range, and the pass rate of ``verify_record`` on full explanation records (which also carry the conformal set and the knowledge rule trace).
Kaggle is saturated, so this audits the EXPLANATION machinery, not agronomic usefulness; whether explanations help users is a separate user study.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from . import explain as ex
from . import stats
from .conformal import SplitConformal
from .constants import FEATURES, HARD_BOUNDS
from .knowledge import KnowledgeBase
from .models import PRESETS


def run(csv_path, seed: int = 0, n_repeats: int = 5, n_rows: int = 30, n_perm: int = 60, alpha: float = 0.1, noise_frac: float = 0.01) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    le = LabelEncoder().fit(df["label"])
    X, y = df[FEATURES].to_numpy(float), le.transform(df["label"])
    crops = list(le.classes_)
    raw: dict = {}

    def put(key, v):
        raw.setdefault(key, []).append(v)

    for rep in range(n_repeats):
        s = seed + rep
        Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=s)
        Xtr, Xcal, ytr, ycal = train_test_split(Xtr, ytr, test_size=0.25, stratify=ytr, random_state=s)
        model = PRESETS["xgboost_small"](s).fit(Xtr, ytr)
        proba = model.predict_proba
        cp = SplitConformal("lac", ensure_nonempty=True).calibrate(proba(Xcal), ycal)
        kb = KnowledgeBase.from_training_data(Xtr, np.array(ytr), crops, FEATURES)
        base = Xtr.mean(axis=0)
        scale = Xtr.std(axis=0)
        g = np.random.default_rng(10_000 + s)
        rows = g.choice(len(Xte), size=min(n_rows, len(Xte)), replace=False)
        perm_imp = _permutation_importance(model, Xcal, ycal, g)
        gain_imp = np.asarray(model.feature_importances_, dtype=float)
        acc = {"shapley": [], "perm_global": [], "gain_global": []}
        stab_noise, stab_seed = [], []
        for r in rows:
            x = Xte[r]
            pred = int(np.argmax(proba(x[None])[0]))
            f = _class_prob(proba, pred)
            phi, b0 = ex.shapley_sampling(f, x, Xtr, n_perm, seed=s * 1000 + int(r))
            put("additivity_gap", ex.additivity_gap(phi, b0, float(f(x[None])[0])))
            for name, att in (("shapley", phi), ("perm_global", perm_imp), ("gain_global", gain_imp)):
                acc[name].append(ex.faithfulness(f, x[None], att[None], base, n_random=10, seed=s))
            xn = x + g.normal(0, noise_frac, size=len(x)) * scale
            phi_n, _ = ex.shapley_sampling(f, xn, Xtr, n_perm, seed=s * 1000 + int(r))
            phi_s, _ = ex.shapley_sampling(f, x, Xtr, n_perm, seed=s * 1000 + int(r) + 777)
            stab_noise.append(ex.spearman(np.abs(phi), np.abs(phi_n)))
            stab_seed.append(ex.spearman(np.abs(phi), np.abs(phi_s)))
        for name, lst in acc.items():
            for k in ("gain_deletion", "gain_insertion", "deletion_auc", "random_deletion_auc", "insertion_auc", "random_insertion_auc"):
                put(f"{name}:{k}", float(np.mean([m[k] for m in lst])))
        put("stability_noise_spearman", float(np.nanmean(stab_noise)))
        put("stability_seed_spearman", float(np.nanmean(stab_seed)))
        # counterfactuals for the second most probable crop
        for tag, bounds in (("hard_bounds", [HARD_BOUNDS[f] for f in FEATURES]), ("train_range", list(zip(Xtr.min(axis=0), Xtr.max(axis=0), strict=True)))):
            succ, cost, nch, inb = [], [], [], []
            for r in rows[: max(10, n_rows // 3)]:
                x = Xte[r]
                alt = int(np.argsort(-proba(x[None])[0])[1])
                cf = ex.counterfactual(proba, x, alt, bounds, scale)
                succ.append(cf["success"])
                if cf["success"]:
                    cost.append(cf["cost"])
                    nch.append(cf["n_changed"])
                inb.append(all(lo <= v <= hi for v, (lo, hi) in zip(cf["x_cf"], bounds, strict=True)))
            put(f"cf_{tag}:success_rate", float(np.mean(succ)))
            put(f"cf_{tag}:mean_cost", float(np.mean(cost)) if cost else float("nan"))
            put(f"cf_{tag}:mean_changed_features", float(np.mean(nch)) if nch else float("nan"))
            put(f"cf_{tag}:in_bounds_rate", float(np.mean(inb)))
        # explanation records and their verification
        passes, n_fail = [], 0
        for r in rows[:10]:
            x = Xte[r]
            cset = cp.predict_sets(proba(x[None]), alpha)[0]
            rec = ex.explanation_record(proba, x, FEATURES, crops, Xtr, cset, kb=kb, n_perm=n_perm, seed=s)
            fails = ex.verify_record(rec, proba, FEATURES, crops, Xtr, kb=kb)
            passes.append(not fails)
            n_fail += len(fails)
        put("record_verification_pass_rate", float(np.mean(passes)))
    summary = {k: stats.mean_ci(v) for k, v in raw.items()}
    return {"protocol": {"dataset": "kaggle", "model": "xgboost_small", "repeats": n_repeats, "rows_explained_per_repeat": n_rows, "n_perm": n_perm,
                         "noise_frac": noise_frac, "alpha": alpha, "background": "training rows", "baseline_for_deletion": "training mean",
                         "knowledge_base": "data-derived envelopes (NOT independent knowledge; used only to exercise the rule-trace verification)"},
            "results": summary}


def _permutation_importance(model, X, y, g, n_rep: int = 3) -> np.ndarray:
    base = float((model.predict(X) == y).mean())
    out = np.zeros(X.shape[1])
    for j in range(X.shape[1]):
        drops = []
        for _ in range(n_rep):
            Z = X.copy()
            Z[:, j] = g.permutation(Z[:, j])
            drops.append(base - float((model.predict(Z) == y).mean()))
        out[j] = np.mean(drops)
    return out


def _class_prob(proba, cls: int):
    def f(Z):
        return proba(Z)[:, cls]
    return f
