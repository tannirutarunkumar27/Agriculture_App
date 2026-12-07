"""Conformal yield intervals on the REAL Manipur district x crop x season panel: does coverage survive a temporal or spatial shift?

Task: forecast log(yield) of a district-crop-season in year t from observations of years < t (lags, peer districts, area). Intervals are
split conformal (absolute residual on the log scale, exact order-statistic threshold, ``cropdss.conformal.conformal_quantile``). The data
are observed-practice statistics (no weather, soil or price), so this is a test of *interval validity under shift* on real data, not a crop
recommender. Conditions (era = complete-panel years, default 2008-2018):
  random_rows        rows split 50/25/25 at random (exchangeable reference)
  leave_district     each district held out in turn; model and calibration from the other districts
  temporal_stale     fit on years <= train_end, calibrate on a random half of that period, test on the last ``test_years`` years
  temporal_recent    fit on years <= train_end, calibrate on the ``cal_years`` just before the test years, same test years
Models: random forest on the lag features; baselines persistence (lag1) and district-crop history mean. Reported per condition: coverage,
mean interval half-width as a multiplicative factor exp(q), MAE in t/ha and the baselines' MAE, plus coverage and log-MAE on FRESH rows only
(rows whose reported yield differs from last year's; from 2014 on many district-crop yields are repeated unchanged, which flatters persistence).
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from . import real_apy, stats, weather
from .conformal import conformal_quantile
from .models import random_forest_reg_100


def _fit_predict(df, fit_idx, idx_sets, seed, feats=None):
    X = df[feats or real_apy.FEATURES].to_numpy(float)
    y = df["log_y"].to_numpy(float)
    m = random_forest_reg_100(seed).fit(X[fit_idx], y[fit_idx])
    return [m.predict(X[i]) for i in idx_sets]


def _evaluate(df, pred_cal, cal_idx, pred_te, te_idx, alpha):
    y = df["log_y"].to_numpy(float)
    q = conformal_quantile(np.abs(y[cal_idx] - pred_cal), alpha)
    cover = np.abs(y[te_idx] - pred_te) <= q
    mae_t = float(np.mean(np.abs(np.exp(pred_te) - np.exp(y[te_idx]))))
    persist = float(np.mean(np.abs(np.exp(df["lag1"].to_numpy(float)[te_idx]) - np.exp(y[te_idx]))))
    hist = float(np.mean(np.abs(np.exp(df["hist_mean"].to_numpy(float)[te_idx]) - np.exp(y[te_idx]))))
    fresh = ~df["carry"].to_numpy(bool)[te_idx]                                  # rows whose reported yield differs from last year's
    lag1 = df["lag1"].to_numpy(float)[te_idx]
    mae_log = np.abs(y[te_idx] - pred_te)
    mae_log_persist = np.abs(y[te_idx] - lag1)
    return {"coverage": float(cover.mean()), "coverage_fresh": float(cover[fresh].mean()) if fresh.any() else float("nan"),
            "share_carry_forward": float(1.0 - fresh.mean()), "width_factor": float(np.exp(q)), "q_log": float(q), "mae_t_ha": mae_t,
            "mae_persistence": persist, "mae_history_mean": hist, "mae_log_model_fresh": float(mae_log[fresh].mean()) if fresh.any() else float("nan"),
            "mae_log_persistence_fresh": float(mae_log_persist[fresh].mean()) if fresh.any() else float("nan"),
            "n_test": int(len(te_idx)), "cover_flags": cover.astype(int).tolist()}


def _conditions(df, feats, seed, n_repeats, alpha, train_end, cal_years, test_years):
    n = len(df)
    yr = df["year0"].to_numpy()
    out: dict = {}
    # 1) random rows
    rs = []
    for rep in range(n_repeats):
        g = np.random.default_rng(seed + rep)
        p = g.permutation(n)
        tr, ca, te = p[: n // 2], p[n // 2: 3 * n // 4], p[3 * n // 4:]
        pc, pt = _fit_predict(df, tr, [ca, te], seed + rep, feats)
        rs.append(_evaluate(df, pc, ca, pt, te, alpha))
    out["random_rows"] = rs
    # 2) leave-district-out
    ld = []
    for d in sorted(df["district"].unique()):
        te = np.flatnonzero(df["district"] == d)
        rest = np.random.default_rng(seed).permutation(np.flatnonzero(df["district"] != d))
        tr, ca = rest[: 2 * len(rest) // 3], rest[2 * len(rest) // 3:]
        pc, pt = _fit_predict(df, tr, [ca, te], seed, feats)
        ld.append({"district": d, **_evaluate(df, pc, ca, pt, te, alpha)})
    out["leave_district"] = ld
    # 3) temporal
    te = np.flatnonzero(np.isin(yr, test_years))
    early = np.flatnonzero(yr <= train_end)
    cal_recent = np.flatnonzero(np.isin(yr, cal_years))
    st, rc = [], []
    for rep in range(max(1, n_repeats // 4)):
        g = np.random.default_rng(seed + rep)
        p = g.permutation(early)
        fit, cal = p[: len(p) // 2], p[len(p) // 2:]
        pc, pt = _fit_predict(df, fit, [cal, te], seed + rep, feats)
        st.append(_evaluate(df, pc, cal, pt, te, alpha))
        pc2, pt2 = _fit_predict(df, early, [cal_recent, te], seed + rep, feats)
        rc.append(_evaluate(df, pc2, cal_recent, pt2, te, alpha))
    out["temporal_stale"], out["temporal_recent"] = st, rc
    # summary
    keys = ("coverage", "coverage_fresh", "share_carry_forward", "width_factor", "mae_t_ha", "mae_persistence", "mae_history_mean",
            "mae_log_model_fresh", "mae_log_persistence_fresh")
    summary = {c: {k: stats.mean_ci([r[k] for r in rs_]) for k in keys} for c, rs_ in out.items() if c != "leave_district"}
    summary["leave_district"] = {k: stats.mean_ci([r[k] for r in ld]) for k in keys}
    summary["leave_district"]["worst_district_coverage"] = float(min(r["coverage"] for r in ld))
    summary["leave_district"]["per_district_coverage"] = {r["district"]: r["coverage"] for r in ld}
    for c in ("temporal_stale", "temporal_recent"):
        flat = np.mean([r["cover_flags"] for r in out[c]], axis=0)
        summary[c]["n_test"] = int(out[c][0]["n_test"])
        summary[c]["coverage_by_test_year"] = {int(y): float(flat[yr[te] == y].mean()) for y in test_years}
    return summary


def run(csv_path, state: str = "Manipur", seed: int = 0, n_repeats: int = 20, alpha: float = 0.1, era=(2008, 2018), train_end: int = 2014,
        cal_years=(2015, 2016), test_years=(2017, 2018), crosscheck=None, weather_csv=None) -> dict:
    """With ``weather_csv`` (output of scripts/download_nasa_power_manipur.py) every condition is run twice on the SAME rows: lag features only
    and lag features + the target season's weather, so the paired difference isolates what weather adds."""
    warnings.filterwarnings("ignore")
    raw = real_apy.load_panel(csv_path, state)
    audit = real_apy.audit_panel(raw, era)
    panel = real_apy.clean_panel(raw)
    full = real_apy.encode(real_apy.add_lag_features(panel))
    df = full[(full["year0"] >= era[0]) & (full["year0"] <= era[1])].reset_index(drop=True)
    wfeats = None
    if weather_csv is not None:
        wdf = pd.read_csv(weather_csv)
        df = weather.join_weather(df, wdf).reset_index(drop=True)
        wfeats = [f for f in weather.WEATHER_FEATURES if f in df.columns and df[f].notna().all()]
    n = len(df)
    results = _conditions(df, real_apy.FEATURES, seed, n_repeats, alpha, train_end, cal_years, test_years)
    results_w = _conditions(df, real_apy.FEATURES + wfeats, seed, n_repeats, alpha, train_end, cal_years, test_years) if wfeats else None
    return {"protocol": {"state": state, "era": list(era), "n_rows_modelled": int(n), "n_keys": int(df.groupby(["district", "crop", "season"]).ngroups),
                         "districts": sorted(df["district"].unique().tolist()), "alpha": alpha, "repeats": n_repeats, "train_end": train_end,
                         "cal_years": list(cal_years), "test_years": list(test_years), "model": "random_forest_100 on lag features",
                         "features": real_apy.FEATURES, "target": "log yield (t/ha)",
                         "data_note": "observed-practice statistics; yield = production/area; no soil or price covariates" + ("; weather = NASA POWER gridded rainfall, humidity and temperature of the target season (a nowcast), no gauge or field-sensor data" if wfeats else "; no weather covariates")},
            "audit": audit, "crosscheck": crosscheck or {}, "results": results, **({"results_with_weather": results_w, "weather_features": wfeats} if results_w else {})}
