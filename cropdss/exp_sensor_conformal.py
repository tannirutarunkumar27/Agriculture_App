"""Paper 3 on REAL IoT sensor data: conformal forecast intervals for soil moisture when sensors drop out (EcoIrrigate, Kolkata, 2 farms, 15-min).

Task: predict volumetric moisture 6 h ahead (24 steps) from the current readings of 11 sensor channels, the 1 h and 6 h old moisture/ADC readings and the
hour of day. Regression, so the setting matches the published mask-conditional conformal work (Zaffran et al. 2023, Fan et al. 2026: interval width and
coverage per mask), unlike our classification experiments on the Kaggle table.

Honesty notes (also in docs/28):
* The released file has no usable missingness: the 128 gaps (< 1.1 %) were linearly interpolated and are not flagged, so sensor dropout is SIMULATED
  here on a real, genuinely non-stationary series; no claim is made about the real dropout mechanism.
* The "calibrated" moisture is largely a function of the raw capacitive ADC reading, and the soil temperature is identical across the two farms, so
  neither is an independent measurement.
* Split is temporal: train Jan 5 - Feb 28, calibrate in March, test in April (April is wetter on average: covariate shift). Targets never cross splits.

Protocols: within_farm_1, within_farm_2, cross_farm (train+calibrate on farm 1, test on farm 2) and cross_farm_cal_target (train on farm 1, calibrate
on farm 2's March data, test on farm 2's April data).
Methods (alpha = 0.1, absolute-residual score): clean_marginal (calibrate on complete rows), marginal_mcar (calibrate under MCAR 0.2 masks), bucket_mcar
(Mondrian by number of missing channels), cpmda_exact (per test mask, calibration rows are masked with that mask; needs no calibration masks). On the whole April stream in time order: stream_marginal_mcar (static) vs stream_aci_marginal (adaptive conformal inference, gamma 0.02, labels delayed by the 6 h horizon).
Models: aug (histogram gradient boosting trained with random channel masks, native NaN support), clean_impute (trained on complete rows, missing channels filled with the training mean) and base_only (no learning: the current moisture reading, or an ADC-calibrated estimate when that channel is down). All three forecast base + change.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from . import stats
from .conformal import conformal_quantile, missing_count_bucket

CHANNELS = ["Volumetric_Moisture_Pct", "Raw_Capacitive_ADC", "Sensor_Board_Temperature_C", "Sensor_Voltage_V", "Atm_Pressure_inHg", "Atm_Temperature_C",
            "Soil_Temperature_C", "SM_Level_15cm", "SM_Volume_15cm", "SM_Aggregate_Pct", "SM_Volume_Pct"]
LAG_CHANNELS = {0: (4, 24), 1: (4, 24)}            # channel index -> lags (steps) that are masked together with the channel
BOARD = (1, 2, 3)                                   # ADC, board temperature, voltage: one capacitive-sensor board
HORIZON = 24
BUCKET_CAP = 4
FARM_COL = "Farm_ID"


def build_farm(df: pd.DataFrame, horizon: int = HORIZON) -> dict:
    """Feature matrix with a channel id per column (-1 = always observed), target, row timestamps and the persistence prediction."""
    df = df.sort_values("Timestamp").reset_index(drop=True)
    n = len(df)
    arr = df[CHANNELS].to_numpy(float)
    cols, chan, names = [], [], []
    max_lag = max(max(v) for v in LAG_CHANNELS.values())
    for j, c in enumerate(CHANNELS):
        cols.append(arr[:, j])
        chan.append(j)
        names.append(c)
        for lag in LAG_CHANNELS.get(j, ()):
            v = np.full(n, np.nan)
            v[lag:] = arr[:-lag, j]
            cols.append(v)
            chan.append(j)
            names.append(f"{c}_lag{lag}")
    hour = df["Timestamp"].dt.hour.to_numpy() + df["Timestamp"].dt.minute.to_numpy() / 60
    for f, nm in ((np.sin, "hour_sin"), (np.cos, "hour_cos")):
        cols.append(f(2 * np.pi * hour / 24))
        chan.append(-1)
        names.append(nm)
    X = np.column_stack(cols)
    y = np.full(n, np.nan)
    y[:-horizon] = arr[horizon:, 0]
    idx = np.flatnonzero((np.arange(n) >= max_lag) & (np.arange(n) < n - horizon))
    ts = df["Timestamp"].to_numpy()
    return {"X": X[idx], "y": y[idx], "t": ts[idx], "t_target": ts[idx + horizon], "chan": np.array(chan), "names": names, "persist": arr[idx, 0]}


def split_masks(farm: dict, train_end: str, cal_end: str) -> tuple:
    t, tt = farm["t"], farm["t_target"]
    te, ce = np.datetime64(train_end), np.datetime64(cal_end)
    train = tt < te                                   # target (not just input) before the training end: no label crosses a split
    cal = (t >= te) & (tt < ce)
    test = t >= ce
    return train, cal, test


def mcar_channel_mask(n: int, rate: float, rng, n_ch: int = len(CHANNELS)) -> np.ndarray:
    return rng.random((n, n_ch)) < rate


def board_fail_mask(n: int, rng, n_ch: int = len(CHANNELS)) -> np.ndarray:
    """One capacitive-sensor board (ADC, board temperature, voltage) fails together w.p. 0.3 per row; every other channel is MCAR 0.1."""
    m = rng.random((n, n_ch)) < 0.1
    fail = rng.random(n) < 0.3
    for j in BOARD:
        m[:, j] = fail
    return m


def apply_mask(X: np.ndarray, chan: np.ndarray, mask: np.ndarray, fill: np.ndarray | None = None) -> np.ndarray:
    """Set the columns of every masked channel to NaN (or to ``fill`` = training column means for the impute baseline)."""
    Z = X.copy()
    for j in range(mask.shape[1]):
        cols = np.flatnonzero(chan == j)
        if len(cols) == 0:
            continue
        sel = mask[:, j]
        Z[np.ix_(sel, cols)] = np.nan if fill is None else fill[cols]
    return Z


class Forecaster:
    """Predicts moisture at t+H as ``base + f(features)``: base = the current moisture reading if that channel is observed, else a quadratic
    calibration of the raw ADC if the ADC is observed, else the training mean. Forecasting the CHANGE (not the level) matters: a tree cannot
    extrapolate, and April's moisture goes beyond the range seen in January-February."""

    def __init__(self, kind: str, seed: int, max_rate: float = 0.5, copies: int = 2):
        self.kind, self.seed, self.max_rate, self.copies = kind, seed, max_rate, copies
        self.model = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.08, max_leaf_nodes=15, random_state=seed)

    def _base(self, Z):
        v, a = Z[:, self.c_vwc], Z[:, self.c_adc]
        return np.where(~np.isnan(v), v, np.where(~np.isnan(a), np.polyval(self.poly, np.nan_to_num(a)), self.mean_vwc))

    def fit(self, X, y, chan):
        self.chan = chan
        self.c_vwc, self.c_adc = int(np.flatnonzero(chan == 0)[0]), int(np.flatnonzero(chan == 1)[0])
        self.poly = np.polyfit(X[:, self.c_adc], X[:, self.c_vwc], 2)
        self.mean_vwc = float(np.nanmean(X[:, self.c_vwc]))
        rng = np.random.default_rng(900_000 + self.seed)
        if self.kind == "base_only":                       # no learning: forecast = base (persistence, or the ADC-calibrated estimate when moisture is down)
            return self
        if self.kind == "aug":
            Zs = [X]
            for _ in range(self.copies):
                rate = rng.uniform(0, self.max_rate, size=(len(X), 1))
                Zs.append(apply_mask(X, chan, rng.random((len(X), len(CHANNELS))) < rate))
            Z, yy = np.vstack(Zs), np.tile(y, len(Zs))
            self.model.fit(Z, yy - self._base(Z))
        else:
            self.fill = np.nanmean(X, axis=0)
            self.model.fit(np.where(np.isnan(X), self.fill, X), y - self._base(X))
        return self

    def predict(self, X, mask):
        Z = apply_mask(X, self.chan, mask)
        if self.kind == "base_only":
            return self._base(Z)
        feats = Z if self.kind == "aug" else np.where(np.isnan(Z), self.fill, Z)
        return self._base(Z) + self.model.predict(feats)


def aci_halfwidths(cal_scores: np.ndarray, scores_stream: np.ndarray, alpha: float, gamma: float = 0.02, delay: int = HORIZON) -> np.ndarray:
    """Adaptive conformal inference (Gibbs & Candes 2021) along the test stream: the working miscoverage level moves by ``gamma * (alpha - err)`` and the
    half-width is the matching quantile of the calibration scores, CAPPED at the largest calibration residual (the original method returns +inf when the level exceeds 1, i.e. an uninformative interval; the cap keeps widths finite but means a shift beyond the calibration range cannot be fully repaired). The label of step t arrives ``delay`` steps later (the forecast horizon), so only
    errors of steps <= t - delay are used at step t. ``scores_stream[t]`` is the realised absolute error |y_t - pred_t| (used only after it is due)."""
    s = np.sort(np.asarray(cal_scores, dtype=float))
    n = len(s)
    a_t = np.full(len(scores_stream), alpha)
    err = (scores_stream > 0).astype(float)                      # placeholder, replaced below once the half-width is known
    q = np.empty(len(scores_stream))
    for t in range(len(scores_stream)):
        if t >= delay:
            a_t[t] = a_t[t - 1] + gamma * (alpha - err[t - delay])
        elif t > 0:
            a_t[t] = a_t[t - 1]
        lvl = 1.0 - a_t[t]
        k = int(np.ceil((n + 1) * lvl)) if lvl > 0 else 0
        q[t] = 0.0 if k <= 0 else s[min(k, n) - 1]
        err[t] = float(scores_stream[t] > q[t])
    return q


def _pattern_keys(mask: np.ndarray) -> np.ndarray:
    return mask.astype(np.int64) @ (1 << np.arange(mask.shape[1], dtype=np.int64))


def _metrics(lo, hi, y, mask, mae) -> dict:
    cov = (y >= lo) & (y <= hi)
    b = missing_count_bucket(mask, BUCKET_CAP)
    per = [float(cov[b == i].mean()) for i in range(BUCKET_CAP + 1) if (b == i).sum() >= 15]
    return {"coverage": float(cov.mean()), "width": float(np.mean(hi - lo)), "worst_bucket": float(min(per)) if per else float("nan"), "mae": float(mae)}


def run(csv_path, seed: int = 0, n_repeats: int = 5, alpha: float = 0.1, train_end: str = "2025-03-01", cal_end: str = "2025-04-01", test_rows: int = 500,
        cal_rate: float = 0.2, protocols=("within_farm_1", "within_farm_2", "cross_farm", "cross_farm_cal_target")) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path, parse_dates=["Timestamp"])
    farms = {fid: build_farm(g) for fid, g in df.groupby(FARM_COL)}
    ids = sorted(farms)
    f1, f2 = farms[ids[0]], farms[ids[1]]
    parts = {k: split_masks(f, train_end, cal_end) for k, f in farms.items()}
    raw: dict = {}

    def put(path, v):
        raw.setdefault(path, []).append(v)

    def prot_data(name):
        s1, s2 = parts[ids[0]], parts[ids[1]]
        if name == "within_farm_1":
            return (f1, s1[0]), (f1, s1[1]), (f1, s1[2])
        if name == "within_farm_2":
            return (f2, s2[0]), (f2, s2[1]), (f2, s2[2])
        if name == "cross_farm":
            return (f1, s1[0]), (f1, s1[1]), (f2, s2[2])
        return (f1, s1[0]), (f2, s2[1]), (f2, s2[2])          # cross_farm_cal_target

    for rep in range(n_repeats):
        s = seed + rep
        rng = np.random.default_rng(300_000 + s)
        for prot in protocols:
            (ftr, mtr), (fcal, mcal_), (fte, mte_) = prot_data(prot)
            Xtr, ytr = ftr["X"][mtr], ftr["y"][mtr]
            Xc, yc = fcal["X"][mcal_], fcal["y"][mcal_]
            Xt_all, yt_all, pers_all = fte["X"][mte_], fte["y"][mte_], fte["persist"][mte_]
            sel = np.sort(rng.choice(len(yt_all), size=min(test_rows, len(yt_all)), replace=False))
            Xt, yt, pers = Xt_all[sel], yt_all[sel], pers_all[sel]
            none_c, none_t = np.zeros((len(yc), len(CHANNELS)), bool), np.zeros((len(yt), len(CHANNELS)), bool)
            put(f"{prot}/reference/persistence", {"mae": float(np.abs(yt - pers).mean())})
            for kind in ("aug", "clean_impute", "base_only"):
                fc = Forecaster(kind, s).fit(Xtr, ytr, ftr["chan"])
                put(f"{prot}/reference/{kind}_full_sensors", {"mae": float(np.abs(yt - fc.predict(Xt, none_t)).mean())})
                s_clean = np.abs(yc - fc.predict(Xc, none_c))
                mcal_mcar = mcar_channel_mask(len(yc), cal_rate, rng)
                s_mcar = np.abs(yc - fc.predict(Xc, mcal_mcar))
                b_cal = missing_count_bucket(mcal_mcar, BUCKET_CAP)
                q_b = {b: conformal_quantile(s_mcar[b_cal == b], alpha) for b in range(BUCKET_CAP + 1)}
                q_m = conformal_quantile(s_mcar, alpha)
                q_c = conformal_quantile(s_clean, alpha)
                for tname, mt in (("mcar0.2", mcar_channel_mask(len(yt), 0.2, rng)), ("mcar0.4", mcar_channel_mask(len(yt), 0.4, rng)), ("board_fail", board_fail_mask(len(yt), rng))):
                    pred = fc.predict(Xt, mt)
                    mae = np.abs(yt - pred).mean()
                    bt = missing_count_bucket(mt, BUCKET_CAP)
                    base = f"{prot}/{tname}/{kind}"
                    put(f"{base}/clean_marginal", _metrics(pred - q_c, pred + q_c, yt, mt, mae))
                    put(f"{base}/marginal_mcar", _metrics(pred - q_m, pred + q_m, yt, mt, mae))
                    qb = np.array([q_b[b] if np.isfinite(q_b[b]) else q_m for b in bt])
                    put(f"{base}/bucket_mcar", _metrics(pred - qb, pred + qb, yt, mt, mae))
                    keys = _pattern_keys(mt)
                    qx = np.empty(len(yt))
                    for k in np.unique(keys):
                        rows = keys == k
                        pat = mt[np.flatnonzero(rows)[0]]
                        sc = np.abs(yc - fc.predict(Xc, np.tile(pat, (len(yc), 1))))
                        qx[rows] = conformal_quantile(sc, alpha)
                    put(f"{base}/cpmda_exact", _metrics(pred - qx, pred + qx, yt, mt, mae))
                    # whole April stream in time order: static marginal vs adaptive (ACI) calibration under the same masks
                    ms = {"mcar0.2": mcar_channel_mask(len(yt_all), 0.2, rng), "mcar0.4": mcar_channel_mask(len(yt_all), 0.4, rng), "board_fail": board_fail_mask(len(yt_all), rng)}[tname]
                    ps = fc.predict(Xt_all, ms)
                    sc = np.abs(yt_all - ps)
                    mae_s = sc.mean()
                    put(f"{base}/stream_marginal_mcar", _metrics(ps - q_m, ps + q_m, yt_all, ms, mae_s))
                    qa = aci_halfwidths(s_mcar, sc, alpha)
                    put(f"{base}/stream_aci_marginal", _metrics(ps - qa, ps + qa, yt_all, ms, mae_s))
    summary = {p: {kk: stats.mean_ci([v[kk] for v in vals if not np.isnan(v[kk])]) for kk in vals[0]} for p, vals in raw.items()}
    a, b = df[df[FARM_COL] == ids[0]].sort_values("Timestamp"), df[df[FARM_COL] == ids[1]].sort_values("Timestamp")
    audit = {"rows": int(len(df)), "farms": ids,
             "identical_across_farms": {c: float(np.mean(a[c].to_numpy() == b[c].to_numpy())) for c in ("Soil_Temperature_C", "Atm_Temperature_C", "Raw_Capacitive_ADC")},
             "corr_adc_vwc": {i: float(np.corrcoef(g["Raw_Capacitive_ADC"], g["Volumetric_Moisture_Pct"])[0, 1]) for i, g in zip(ids, (a, b), strict=True)},
             "monthly_mean_vwc": {f"{i}/{m}": float(v) for i, g in zip(ids, (a, b), strict=True) for m, v in g.groupby(g["Timestamp"].dt.month)["Volumetric_Moisture_Pct"].mean().items()}}
    return {"protocol": {"dataset": "EcoIrrigate Kolkata (CC BY 4.0), 2 farms, 15-min, 2025-01-05..2025-04-25", "task": f"moisture {HORIZON} steps (6 h) ahead", "channels": CHANNELS,
                         "model": "HistGradientBoostingRegressor(150 it)", "alpha": alpha, "repeats": n_repeats, "train_end": train_end, "cal_end": cal_end, "test_rows_per_repeat": test_rows,
                         "calibration_masks": f"MCAR {cal_rate}", "dropout": "SIMULATED (released file has interpolated, unflagged gaps)", "audit": audit},
            "results": summary}


__all__ = ["run", "build_farm", "Forecaster", "apply_mask"]
