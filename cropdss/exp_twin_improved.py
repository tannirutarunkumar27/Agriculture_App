"""Paper 7, improved forecaster: can anything beat persistence on the Kolkata sensor record, and does the twin help when it is offered to a learner?

The twin loses to persistence (``exp_twin``, ``exp_twin_robust``). This experiment asks the next question, with the same split (train January-February, calibrate March, test April),
the same forecast origins (every 24 steps = 6 h, and a dense hourly stream) and the same paired block bootstrap:

* ``lad_dyn``: a gradient-boosting regression of the h-step CHANGE of moisture with an absolute-error loss (it predicts the conditional median, the MAE-optimal point forecast, where
  the squared-loss models of ``exp_twin_robust`` chase the rare water-input jumps), from features that need no weather and no model of the field: the hour of the day of the origin,
  and the changes of the sensed moisture over the last 1 h, 4 h and 24 h and above the minimum of the last 6 h.
* ``lad_dyn_twin``: the same learner offered the twin's own h-step forecast change, the forecast evaporative demand and the filter innovation as extra features.
* ``twin_shrunk``: persistence plus beta times the twin's forecast change, with beta a median regression on the training period (beta = 0 would be persistence).
* ``diurnal_shift`` and ``persistence``: the references. ``lad_dyn_refit``: ``lad_dyn`` refitted on January-March, the operational variant (never used for selection).

Protocol, fixed before the official run: every model is fitted on the TRAINING period only; the hyperparameters below are fixed (no search); the method that is reported as ``selected``
is the one with the lowest March (calibration) MAE, persistence included, so April is looked at once per method and never used to choose. Disclosure: before this experiment was
written, an exploratory script with the same hyperparameters was run and its April numbers were seen; nothing was tuned on them, but the choice of the feature set was made after that look.

Everything is on two farms and one season. A gain here is a gain on this record, not evidence about other fields or seasons.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import QuantileRegressor

from . import twin
from .exp_twin import DT_H, _et_persist, _fit_for, _prep
from .exp_twin_robust import _Baselines, _cov_metrics, _origins, block_ci, diebold_mariano, paired_ratio

CANDIDATES = ("persistence", "diurnal_shift", "lad_dyn", "lad_dyn_twin", "twin_shrunk")
REPORTED = ("persistence", "diurnal_shift", "lad_dyn", "lad_dyn_refit", "lad_dyn_twin", "twin_shrunk")
HYPER = {"max_iter": 100, "learning_rate": 0.05, "max_leaf_nodes": 6, "min_samples_leaf": 200, "early_stopping": False}
DYN_COLS = 6                                      # the first six feature columns need neither the twin nor the weather


def _hours(f: dict) -> np.ndarray:
    return (f["ts"].dt.hour + f["ts"].dt.minute / 60.0).to_numpy()


def dynamic_features(f: dict, o: np.ndarray) -> np.ndarray:
    """Hour of day (sin, cos) and the changes of the sensed moisture over the last 1 h, 4 h, 24 h and above the last 6 h minimum. Needs o >= 96."""
    th, hr = f["th"], _hours(f)
    low = np.nanmin(np.stack([th[o - k] for k in range(24)]), axis=0)
    return np.column_stack([np.sin(2 * np.pi * hr[o] / 24), np.cos(2 * np.pi * hr[o] / 24), th[o] - th[o - 4], th[o] - th[o - 16], th[o] - th[o - 96], th[o] - low])


def twin_features(f: dict, o: np.ndarray, h_steps: int, filt: dict, prm: twin.TwinParams) -> np.ndarray:
    """The twin's h-step forecast change, the forecast demand over the horizon, and the innovation (sensor minus filtered state) at the origin."""
    et = _et_persist(f, o, h_steps)
    tw = twin.rollout(filt["theta"][o], et, prm, DT_H)[:, -1] - f["th"][o]
    return np.column_stack([tw, et.sum(axis=1), f["th"][o] - filt["theta"][o]])


def _usable(f: dict, split: str, h_steps: int, stride: int, filt: dict, prm: twin.TwinParams) -> np.ndarray:
    """Origins of ``split`` at which every method (including the twin features) can be evaluated, so all methods are compared on identical origins."""
    o = _origins(f, split, h_steps, stride)
    ok = np.isfinite(dynamic_features(f, o)).all(axis=1) & np.isfinite(twin_features(f, o, h_steps, filt, prm)).all(axis=1)
    return o[ok]


def _train_origins(f: dict, mask_key: str, h_steps: int, filt: dict, prm: twin.TwinParams, stride: int = 2) -> np.ndarray:
    n = len(f["th"])
    o = np.flatnonzero(f[mask_key])
    o = o[(o >= 96) & (o + h_steps < n) & (o % stride == 0)]
    o = o[f[mask_key][o + h_steps]]
    ok = np.isfinite(f["th"][o]) & np.isfinite(f["th"][o + h_steps])
    o = o[ok]
    ok = np.isfinite(dynamic_features(f, o)).all(axis=1) & np.isfinite(twin_features(f, o, h_steps, filt, prm)).all(axis=1)
    return o[ok]


def _fit(f: dict, o: np.ndarray, h_steps: int, filt: dict, prm: twin.TwinParams) -> dict:
    d = f["th"][o + h_steps] - f["th"][o]
    xd, xt = dynamic_features(f, o), twin_features(f, o, h_steps, filt, prm)
    lad = HistGradientBoostingRegressor(loss="absolute_error", random_state=0, **HYPER).fit(xd, d)
    ladt = HistGradientBoostingRegressor(loss="absolute_error", random_state=0, **HYPER).fit(np.hstack([xd, xt]), d)
    sub = slice(None, None, 4)                                                          # a thinned sample keeps the exact linear programme small
    beta = float(QuantileRegressor(quantile=0.5, alpha=0.0, fit_intercept=False, solver="highs").fit(xt[sub, :1], d[sub]).coef_[0])
    return {"lad": lad, "ladt": ladt, "beta": beta, "n": int(len(o))}


def _predict(f: dict, o: np.ndarray, h_steps: int, filt: dict, prm: twin.TwinParams, m: dict, base: _Baselines, refit: dict | None) -> dict:
    y0 = f["th"][o]
    xd, xt = dynamic_features(f, o), twin_features(f, o, h_steps, filt, prm)
    pred = {"persistence": y0, "diurnal_shift": base.predict(f, o, h_steps)["clim_hourly_shift"], "lad_dyn": y0 + m["lad"].predict(xd),
            "lad_dyn_twin": y0 + m["ladt"].predict(np.hstack([xd, xt])), "twin_shrunk": y0 + m["beta"] * xt[:, 0]}
    if refit is not None:
        pred["lad_dyn_refit"] = y0 + refit["lad"].predict(xd)
    return pred


def _block(hs: int, stride: int, n: int) -> int:
    return int(min(max(8, 2 * int(np.ceil(hs / stride))), max(n // 4, 1)))


def _summary(err: dict, block: int, n_boot: int, seed: int) -> dict:
    out = {}
    for m, e in err.items():
        d = {"mae": block_ci(e, block, n_boot, seed)}
        if m != "persistence":
            d["vs_persistence"] = paired_ratio(e, err["persistence"], block, n_boot, seed)
            d["dm_vs_persistence"] = diebold_mariano(e, err["persistence"], lag=block - 1)
        out[m] = d
    return out


def run(csv_path, seed: int = 0, alpha: float = 0.1, train_end: str = "2025-03-01", cal_end: str = "2025-04-01", horizons_h=(6, 24, 72), stride_steps: int = 24, dense_stride: int = 4,
        lat_deg: float = 22.57, n_boot: int = 2000) -> dict:
    warnings.filterwarnings("ignore")
    raw = pd.read_csv(csv_path, parse_dates=["Timestamp"])
    out: dict = {"protocol": {"data": "EcoIrrigate Kolkata, 2 farms, 15-min", "train_end": train_end, "cal_end": cal_end, "horizons_h": list(horizons_h), "origin_stride_steps": stride_steps,
                              "dense_stride_steps": dense_stride, "n_boot": n_boot, "hyperparameters": HYPER,
                              "selection": "lowest March (calibration) MAE among persistence, diurnal_shift, lad_dyn, lad_dyn_twin, twin_shrunk; April never used to choose",
                              "disclosure": "an exploratory run with these hyperparameters showed April numbers before this experiment was written; nothing was tuned on them but the feature set was chosen after that look",
                              "caveat": "two farms, one season; a gain is a gain on this record only"},
                 "cells": {}, "conformal": {}, "rolling": {}}
    for tgt in sorted(raw["Farm_ID"].unique()):
        g = raw[raw["Farm_ID"] == tgt].sort_values("Timestamp").reset_index(drop=True)
        f = _prep(g, lat_deg, train_end, cal_end)
        f["fit"] = f["train"] | f["cal"]                                               # January-March, for the operational refit only
        prm, q, r, _ = _fit_for(f, lat_deg)
        filt = twin.run_filter(f["th"], f["et_yest"], prm, q, r, DT_H, gate=4.0)
        for hh in horizons_h:
            hs = int(round(hh / DT_H))
            base = _Baselines(f, hs, seed)
            m = _fit(f, _train_origins(f, "train", hs, filt, prm), hs, filt, prm)
            m_refit = _fit(f, _train_origins(f, "fit", hs, filt, prm), hs, filt, prm)
            data = {}
            for tag, stride in (("sparse", stride_steps), ("dense", dense_stride)):
                for split in ("cal", "test"):
                    o = _usable(f, split, hs, stride, filt, prm)
                    pr = _predict(f, o, hs, filt, prm, m, base, m_refit if split == "test" else None)
                    data[(tag, split)] = {"o": o, "y": f["th"][o + hs], "pred": pr}
            err = {k: {mm: np.abs(v["y"] - p) for mm, p in v["pred"].items()} for k, v in data.items()}
            cal_mae = {mm: float(err[("sparse", "cal")][mm].mean()) for mm in CANDIDATES}
            sel = min(CANDIDATES, key=lambda mm: cal_mae[mm])
            cell = {"n_sparse": int(len(data[("sparse", "test")]["y"])), "n_dense": int(len(data[("dense", "test")]["y"])), "train_origins": m["n"], "twin_beta": m["beta"],
                    "selected": {"method": sel, "calibration_mae": cal_mae,
                                 "calibration_ratio_to_persistence": {mm: cal_mae[mm] / max(cal_mae["persistence"], 1e-12) for mm in CANDIDATES}}}
            for tag, stride in (("sparse", stride_steps), ("dense", dense_stride)):
                e = err[(tag, "test")]
                blk = _block(hs, stride, len(e["persistence"]))
                cell[tag] = {"block": blk, "methods": _summary(e, blk, n_boot, seed)}
                cell[tag]["pairs"] = {"lad_dyn_vs_diurnal_shift": paired_ratio(e["lad_dyn"], e["diurnal_shift"], blk, n_boot, seed),
                                      "lad_dyn_twin_vs_lad_dyn": paired_ratio(e["lad_dyn_twin"], e["lad_dyn"], blk, n_boot, seed)}
                cell[tag]["selected_vs_persistence"] = cell[tag]["methods"][sel].get("vs_persistence", {"ratio": 1.0})
            out["cells"][f"{tgt}/{hh}h"] = cell
            # conformal intervals around the learned forecaster, on the paper's stream and on the dense stream
            cc = {}
            for tag, delay in (("sparse", max(1, int(np.ceil(hs / stride_steps)))), ("dense", hs)):
                ec, et_ = err[(tag, "cal")], err[(tag, "test")]
                blk = cell[tag]["block"]
                cc[tag] = {mm: _cov_metrics(ec[mm], et_[mm], alpha, delay, blk, seed) for mm in ("persistence", "lad_dyn")}
            out["conformal"][f"{tgt}/{hh}h"] = cc
            # weekly ratio of lad_dyn to persistence over March and April (n >= 8 origins per week)
            ts = f["ts"].to_numpy()
            wk = np.concatenate([pd.Series(ts[data[("sparse", s)]["o"]]).dt.to_period("W").astype(str).to_numpy() for s in ("cal", "test")])
            ea = {mm: np.concatenate([err[("sparse", s)][mm] for s in ("cal", "test")]) for mm in ("persistence", "lad_dyn")}
            rows = [{"week": str(w), "n": int((wk == w).sum()), "ratio": float(ea["lad_dyn"][wk == w].mean() / max(ea["persistence"][wk == w].mean(), 1e-9))} for w in pd.unique(wk) if (wk == w).sum() >= 8]
            out["rolling"][f"{tgt}/{hh}h"] = {"weeks": rows, "share_weeks_worse": float(np.mean([r_["ratio"] > 1 for r_ in rows])) if rows else float("nan")}
    return out


__all__ = ["run", "dynamic_features", "twin_features", "CANDIDATES", "REPORTED"]
