"""Conformal crop sets under spatial and temporal shift on a field-day panel (columns: date, district, crop + features).

Written against the SIMULATED AgriField-Manipur file now (the owner's decision: develop on simulated data, re-check on real data);
any panel with the same columns drops in. Conditions (all LAC, arg-max added to empty sets, one model family):
  random_rows       rows split at random (same fields in train/cal/test -> leakage; the optimistic reference)
  leave_district    each district held out in turn; model and calibration use the other districts (rows split 50/50)
  temporal_stale    train + calibrate in months <= ``train_end`` (calibration = random half of that period), test in months >= ``test_start``
  temporal_recent   train in months <= ``train_end``; calibrate on the months between train_end and test_start
Findings are descriptive; nothing here is a claim about real fields (the data are simulated, docs/01 §2.1c-d).
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from . import stats
from .conformal import SplitConformal, evaluate
from .models import PRESETS

KAGGLE7 = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def load_panel(csv_path, stride: int = 5) -> pd.DataFrame:
    df = pd.read_csv(csv_path, parse_dates=["date"])
    if stride > 1:
        df = df[df.groupby("field_id").cumcount() % stride == 0].reset_index(drop=True)
    df["y"] = pd.factorize(df["crop"], sort=True)[0]
    df["month_idx"] = (df["date"].dt.year - df["date"].dt.year.min()) * 12 + df["date"].dt.month
    df["month_idx"] -= df["month_idx"].min()
    return df


def _fit_eval(df, feats, fit_idx, cal_idx, test_idx, model_name, seed, alpha, n_classes):
    model = PRESETS[model_name](seed).fit(df.iloc[fit_idx][feats].to_numpy(float), df.iloc[fit_idx]["y"].to_numpy())
    def probs(idx):
        p = np.zeros((len(idx), n_classes))
        p[:, model.classes_] = model.predict_proba(df.iloc[idx][feats].to_numpy(float))      # classes absent from fit get probability 0
        return p
    ycal, yte = df.iloc[cal_idx]["y"].to_numpy(), df.iloc[test_idx]["y"].to_numpy()
    pte = probs(test_idx)
    sets = SplitConformal("lac", ensure_nonempty=True).calibrate(probs(cal_idx), ycal).predict_sets(pte, alpha)
    m = evaluate(sets, yte, n_classes)
    m["accuracy"] = float((pte.argmax(1) == yte).mean())
    return m


def run(csv_path, seed: int = 0, n_repeats: int = 5, alpha: float = 0.1, stride: int = 5, model: str = "random_forest_100",
        features=KAGGLE7 + ["soil_moisture"], train_end: int = 6, test_start: int = 9) -> dict:
    warnings.filterwarnings("ignore")
    df = load_panel(csv_path, stride)
    feats = list(features)
    n_classes = int(df["y"].max()) + 1
    districts = sorted(df["district"].unique())
    raw: dict = {}

    def put(name, m):
        raw.setdefault(name, []).append(m)

    for rep in range(n_repeats):
        s, g = seed + rep, np.random.default_rng(90_000 + seed + rep)
        n = len(df)
        perm = g.permutation(n)
        a, b = n // 2, 3 * n // 4
        put("random_rows", _fit_eval(df, feats, perm[:a], perm[a:b], perm[b:], model, s, alpha, n_classes))
        per_district = []
        for d in districts:
            test = np.flatnonzero(df["district"] == d)
            rest = g.permutation(np.flatnonzero(df["district"] != d))
            per_district.append(_fit_eval(df, feats, rest[: len(rest) // 2], rest[len(rest) // 2:], test, model, s, alpha, n_classes))
        put("leave_district", {k: float(np.mean([m[k] for m in per_district])) for k in per_district[0] if k != "n"}
            | {"worst_district_coverage": float(min(m["coverage"] for m in per_district))})
        early = np.flatnonzero(df["month_idx"] <= train_end)
        test_t = np.flatnonzero(df["month_idx"] >= test_start)
        half = g.permutation(early)
        put("temporal_stale", _fit_eval(df, feats, half[: len(half) // 2], half[len(half) // 2:], test_t, model, s, alpha, n_classes))
        gap = np.flatnonzero((df["month_idx"] > train_end) & (df["month_idx"] < test_start))
        put("temporal_recent", _fit_eval(df, feats, early, gap, test_t, model, s, alpha, n_classes))
    keys = ("coverage", "mean_set_size", "worst_class_coverage", "accuracy")
    summary = {c: {k: stats.mean_ci([m[k] for m in ms]) for k in keys} for c, ms in raw.items()}
    summary["leave_district"]["worst_district_coverage"] = stats.mean_ci([m["worst_district_coverage"] for m in raw["leave_district"]])
    return {"protocol": {"data": "simulated AgriField-Manipur (or any panel with date/district/crop/features)", "stride": stride,
                         "n_rows": int(len(df)), "n_classes": n_classes, "features": feats, "model": model, "alpha": alpha,
                         "repeats": n_repeats, "train_end_month_idx": train_end, "test_start_month_idx": test_start,
                         "districts": districts},
            "results": summary}
