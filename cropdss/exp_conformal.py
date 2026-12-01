"""Paper 3 groundwork: conformal crop sets on the Kaggle table, clean vs missing sensors.

Per repeat: stratified 50 % train / 25 % calibration / 25 % test. Models are fit once.
Scenarios (test inputs get MCAR-missing cells, filled with *train means*):
  clean        no missingness
  mismatched   calibrated on CLEAN calibration data, tested on corrupted test data (exchangeability broken)
  matched      calibrated on equally corrupted calibration data (exchangeability restored)
Everything reported is aggregated from per-repeat metrics with t-intervals.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

from . import stats
from .conformal import ClassConditionalConformal, SplitConformal, evaluate


def make_cp(name: str, seed: int):
    """'lac', 'lac_nonempty', 'aps_rand_nonempty', 'cc_lac_nonempty' (class-conditional) ..."""
    nonempty = name.endswith("_nonempty")
    base = name[: -len("_nonempty")] if nonempty else name
    if base.startswith("cc_"):
        return ClassConditionalConformal(base[3:], ensure_nonempty=nonempty, seed=seed)
    return SplitConformal(base, ensure_nonempty=nonempty, seed=seed)


def make_mask(kind: str, X: np.ndarray, rate: float, rng) -> np.ndarray:
    """MCAR, MAR (driver = temperature, always observed), MNAR, or BLOCK (N,P,K missing together = 'no lab test')."""
    from .missingness import block_missing, mar, mnar
    if kind == "mcar":
        return mcar(X, rate, rng)
    if kind == "mar":
        return mar(X, rate, driver=FEATURES.index("temperature"), rng=rng)
    if kind == "mnar":
        return mnar(X, rate, rng)
    if kind == "block":
        return block_missing(X, [[FEATURES.index("N"), FEATURES.index("P"), FEATURES.index("K")]], rate, rng)
    raise ValueError(f"unknown missingness kind {kind!r}")
from .missingness import apply_mask, mcar

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def _models(seed: int) -> dict:
    return {
        "random_forest_100": lambda: RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1),
        "xgboost_100": lambda: XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, subsample=0.8,
                                              colsample_bytree=0.8, random_state=seed, n_jobs=-1,
                                              tree_method="hist", verbosity=0),
    }


def _impute(X: np.ndarray, mask: np.ndarray, train_mean: np.ndarray) -> np.ndarray:
    Xm = apply_mask(X, mask)
    return np.where(np.isnan(Xm), train_mean, Xm)


def _summ(vals) -> dict:
    return stats.mean_ci(vals)


def run(csv_path, seed: int = 0, n_repeats: int = 20, alphas=(0.01, 0.05, 0.10), miss_rates=(0.2, 0.4),
        scores=("lac", "lac_nonempty", "aps_rand_nonempty"), miss_types=("mcar",)) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    X = df[FEATURES].to_numpy(float)
    y = LabelEncoder().fit_transform(df["label"])
    n_classes = int(y.max()) + 1

    # raw[model][scenario][score][alpha] -> list of metric dicts over repeats
    raw: dict = {}
    point_acc: dict = {}

    def put(model, scen, score, alpha, m):
        raw.setdefault(model, {}).setdefault(scen, {}).setdefault(score, {}).setdefault(alpha, []).append(m)

    for rep in range(n_repeats):
        s = seed + rep
        Xtr, Xrest, ytr, yrest = train_test_split(X, y, train_size=0.5, stratify=y, random_state=s)
        Xcal, Xte, ycal, yte = train_test_split(Xrest, yrest, train_size=0.5, stratify=yrest, random_state=s)
        train_mean = Xtr.mean(axis=0)
        rng = np.random.default_rng(10_000 + s)
        # corrupted copies, one independent mask per (rate, split)
        corrupt = {(k, r): (_impute(Xcal, make_mask(k, Xcal, r, rng), train_mean),
                            _impute(Xte, make_mask(k, Xte, r, rng), train_mean))
                   for k in miss_types for r in miss_rates}
        for name, make in _models(s).items():
            model = make().fit(Xtr, ytr)
            p_cal, p_te = model.predict_proba(Xcal), model.predict_proba(Xte)
            point_acc.setdefault(name, {}).setdefault("clean", []).append(float((p_te.argmax(1) == yte).mean()))
            for score in scores:
                cp_clean = make_cp(score, s).calibrate(p_cal, ycal)
                for a in alphas:
                    put(name, "clean", score, a, evaluate(cp_clean.predict_sets(p_te, a), yte, n_classes))
                for (kind, r) in corrupt:
                    Xc_c, Xt_c = corrupt[(kind, r)]
                    p_cal_c, p_te_c = model.predict_proba(Xc_c), model.predict_proba(Xt_c)
                    if score == scores[0]:
                        point_acc[name].setdefault(f"{kind}_{r}", []).append(float((p_te_c.argmax(1) == yte).mean()))
                    cp_matched = make_cp(score, s).calibrate(p_cal_c, ycal)
                    for a in alphas:
                        put(name, f"mismatched_{kind}_{r}", score, a, evaluate(cp_clean.predict_sets(p_te_c, a), yte, n_classes))
                        put(name, f"matched_{kind}_{r}", score, a, evaluate(cp_matched.predict_sets(p_te_c, a), yte, n_classes))

    summary: dict = {}
    for model, scens in raw.items():
        for scen, by_score in scens.items():
            for score, by_alpha in by_score.items():
                for a, ms in by_alpha.items():
                    summary.setdefault(model, {}).setdefault(scen, {}).setdefault(score, {})[f"alpha_{a}"] = {
                        "target_coverage": 1 - a,
                        "coverage": _summ([m["coverage"] for m in ms]),
                        "mean_set_size": _summ([m["mean_set_size"] for m in ms]),
                        "singleton_share": _summ([m["singleton_share"] for m in ms]),
                        "empty_share": _summ([m["empty_share"] for m in ms]),
                        "worst_class_coverage": _summ([m["worst_class_coverage"] for m in ms]),
                        "n_test_per_repeat": ms[0]["n"],
                    }
    return {
        "protocol": {"split": "50/25/25 stratified", "repeats": n_repeats, "alphas": list(alphas),
                     "miss_rates": list(miss_rates), "miss_types": list(miss_types),
                     "missingness": "cal+test inputs masked (independent draws), filled with train means; "
                                    "mar driver = temperature; block = N,P,K together"},
        "point_accuracy": {m: {k: _summ(v) for k, v in d.items()} for m, d in point_acc.items()},
        "conformal": summary,
    }
