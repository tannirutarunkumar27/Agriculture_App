"""Paper 7 robustness study: does the twin's loss to persistence survive a fairer, better-controlled evaluation, and was the diagnosis right?

It reuses the fitted twin, the splits and the forecast origins of ``exp_twin`` (train January-February, calibrate March, test April, own-farm parameters) and adds what a
reviewer would ask for after reading that experiment.

1. ``baselines``: persistence, persistence plus a constant dry-down rate, persistence plus an ET0-proportional drift, a pure climatology (training mean), a diurnal climatology
   shift, a linear autoregression on lagged moisture, a ridge regression with temperature, hour and forecast ET0, a histogram gradient-boosting model (the model family of
   Paper 3), the twin, the twin with an adaptive crop coefficient, and an ORACLE twin that is told the future water inputs (an upper bound, not a forecast).
   For every method and horizon: MAE with a moving-block bootstrap interval, the MAE ratio to persistence with a PAIRED moving-block bootstrap interval (both methods are
   resampled on the same origins), and a Diebold-Mariano test with a Newey-West variance.
2. ``conformal``: split conformal and adaptive conformal inference (ACI) with the cap at the largest calibration residual that ``aci_halfwidths`` uses, the share of steps on
   which the cap binds, ACI without a cap and with a 2x cap, larger ACI step sizes, a quantile tracker, the width an interval would need to cover 90 % of the test errors, the
   effective sample size, and the same on a dense stream (an origin at every step) to separate short-stream effects from the method. The coverage of Paper 3's committed record
   is read next to it so the two papers can be reconciled.
3. ``sensitivity``: one-at-a-time perturbations of every twin parameter, filter setting and the redistribution-loss term, plus a grid in which the parameters are chosen on
   the TEST period (a deliberately optimistic bound): is there any setting where the twin matches persistence?
4. ``artefacts``: whether the "water inputs the sensor sees" of the first analysis are real. The sum of positive 15-minute increments is dominated by sensor noise, so it is
   compared with its noise-only expectation, with persistent rises of the median-filtered series, with the diurnal cycle and the sensor temperature coefficient, and with
   independent channels (air pressure, daily temperature range) and the hour of day.
5. ``rolling``: the 24 h loss ratio by week, to see whether a few events drive the result.
6. ``ablations``: Penman-Monteith ET0 and recorded or reconstructed water inputs, when a weather file / input log is supplied. Without files they are reported as not run.

Honest scope: two farms, one season, no rain or irrigation record, a weather channel that is only air temperature and pressure; nothing here is a second site or season.
"""

from __future__ import annotations

import warnings
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from . import twin
from .conformal import conformal_quantile
from .exp_twin import DT_H, RISE_PP, _et_persist, _fit_for, _prep, _select_qkc

LAGS = (0, 4, 12, 24, 48, 96)              # steps (15 min): now, 1 h, 3 h, 6 h, 12 h, 24 h back
CORE = ("persistence", "twin", "twin_adaptive")
BASELINES = ("persistence", "dry_rate", "et0_drift", "clim_mean", "clim_hourly_shift", "ar", "ridge_exog", "gbm", "twin", "twin_adaptive", "twin_oracle_inputs")
ACI_VARIANTS = (("aci_max_g0.02", "max", 0.02), ("aci_none_g0.02", "none", 0.02), ("aci_2x_g0.02", "2x", 0.02), ("aci_max_g0.05", "max", 0.05), ("aci_max_g0.1", "max", 0.1))
TRACKERS = (("tracker_0.05", 0.05), ("tracker_0.2", 0.2))


# ----------------------------------------------------------------------------------------------------------------- paired statistics
def block_indices(n: int, block: int, n_boot: int, seed: int) -> np.ndarray:
    """Moving-block bootstrap index matrix (n_boot, n): blocks of ``block`` consecutive origins are drawn with replacement and concatenated."""
    block = int(max(1, min(block, n)))
    g = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    starts = g.integers(0, n - block + 1, size=(n_boot, nb))
    return (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n_boot, -1)[:, :n]


def _q(x, lo=2.5, hi=97.5):
    return float(np.percentile(x, lo)), float(np.percentile(x, hi))


def paired_ratio(err_a: np.ndarray, err_b: np.ndarray, block: int, n_boot: int = 2000, seed: int = 0) -> dict:
    """MAE(a) / MAE(b) with a 95 % PAIRED moving-block bootstrap interval (the same origins are resampled for both), the difference, and the bootstrap share of resamples in which a
    has the lower error (a 'win probability', not a p-value)."""
    a, b = np.asarray(err_a, float), np.asarray(err_b, float)
    idx = block_indices(len(a), block, n_boot, seed)
    ma, mb = a[idx].mean(axis=1), b[idx].mean(axis=1)
    lo, hi = _q(ma / np.maximum(mb, 1e-12))
    dlo, dhi = _q(ma - mb)
    return {"ratio": float(a.mean() / max(b.mean(), 1e-12)), "ratio_lo": lo, "ratio_hi": hi, "diff": float(a.mean() - b.mean()), "diff_lo": dlo, "diff_hi": dhi,
            "win_prob_a": float((ma < mb).mean()), "n": int(len(a)), "block": int(block)}


def diebold_mariano(err_a: np.ndarray, err_b: np.ndarray, lag: int) -> dict:
    """Diebold-Mariano test of equal mean absolute error. The loss differential d = |e_a| - |e_b| gets a Newey-West (Bartlett) long-run variance with ``lag`` lags and a
    t reference with n - 1 degrees of freedom (a small-sample choice; with strongly autocorrelated multi-step errors it is still liberal, so read it next to the bootstrap)."""
    d = np.asarray(err_a, float) - np.asarray(err_b, float)
    n = len(d)
    dc = d - d.mean()
    s = float(dc @ dc) / n
    for k in range(1, min(lag, n - 1) + 1):
        s += 2.0 * (1.0 - k / (lag + 1.0)) * float(dc[k:] @ dc[:-k]) / n
    se = np.sqrt(max(s, 1e-18) / n)
    stat = float(d.mean() / se)
    return {"stat": stat, "p": float(2.0 * sps.t.sf(abs(stat), n - 1)), "lag": int(lag)}


def block_ci(x: np.ndarray, block: int, n_boot: int = 2000, seed: int = 0) -> dict:
    x = np.asarray(x, float)
    idx = block_indices(len(x), block, n_boot, seed)
    m = x[idx].mean(axis=1)
    lo, hi = _q(m)
    return {"mean": float(x.mean()), "lo": lo, "hi": hi, "n": int(len(x))}


def effective_sample_size(ind: np.ndarray, max_lag: int = 30) -> float:
    """n / (1 + 2 sum of positive-lag autocorrelations until the first non-positive one) of a 0/1 coverage series: how many independent test points the stream is worth."""
    x = np.asarray(ind, float)
    n = len(x)
    xc = x - x.mean()
    v = float(xc @ xc)
    if n < 3 or v <= 0.0:
        return float(n)
    tau = 1.0
    for k in range(1, min(max_lag, n - 1) + 1):
        rho = float(xc[k:] @ xc[:-k]) / v
        if rho <= 0.0:
            break
        tau += 2.0 * rho
    return float(n / tau)


# ----------------------------------------------------------------------------------------------------------------- water-input events
def detect_rises(theta, thr_pp: float = 0.5, pre: int = 16, post=(4, 20), later_steps: int = 96, merge: int = 16, smooth: int = 9) -> dict:
    """Persistent rises of a moisture series, robust to sensor noise: on the median-filtered series, a rise is the median of the 1-4 h after a step minus the median of the 4 h before it;
    steps with a rise above ``thr_pp`` are merged within ``merge`` steps (the largest is kept). ``persists`` is true if the median one day later is still above the pre-rise level by
    more than a third of the rise (a thermal or electrical artefact reverses, a water input does not). Returns step indices, rise sizes (pp) and the persistence flag."""
    th = np.asarray(theta, float)
    n = len(th)
    sm = pd.Series(th).rolling(smooth, center=True, min_periods=1).median().to_numpy()
    idx, rise, pers = [], [], []
    lo_i, hi_i = max(pre, 1), n - later_steps - 8
    cand = []
    for i in range(lo_i, hi_i):
        pre_m = np.median(sm[i - pre : i])
        post_m = np.median(sm[i + post[0] : i + post[1]])
        if post_m - pre_m > thr_pp:
            cand.append((i, post_m - pre_m, np.median(sm[i + later_steps - 8 : i + later_steps + 8]) - pre_m))
    for i, r, later in cand:
        if idx and i - idx[-1] <= merge:
            if r > rise[-1]:
                idx[-1], rise[-1], pers[-1] = i, r, later > r / 3.0
            continue
        idx.append(i)
        rise.append(r)
        pers.append(later > r / 3.0)
    return {"step": np.asarray(idx, int), "rise_pp": np.asarray(rise, float), "persists": np.asarray(pers, bool)}


def input_series_mm(n: int, ev: dict, zr_mm: float, only_persistent: bool = True) -> np.ndarray:
    """Per-step water input (mm) implied by detected rises: rise (pp) x zr / 100, placed at the step of the rise."""
    out = np.zeros(n)
    for s, r, p in zip(ev["step"], ev["rise_pp"], ev["persists"], strict=True):
        if p or not only_persistent:
            out[s] += r * zr_mm / 100.0
    return out


# ----------------------------------------------------------------------------------------------------------------- features and baselines
def _features(f: dict, o: np.ndarray, h_steps: int) -> tuple[np.ndarray, np.ndarray]:
    """(moisture-only lag features, exogenous features) at forecast origins ``o`` (every origin must be >= 96)."""
    th, temp = f["th"], f["temp"]
    lag = np.column_stack([th[o - k] for k in LAGS])
    hr = (f["ts"].dt.hour + f["ts"].dt.minute / 60.0).to_numpy()
    ho, ht = hr[o], hr[np.minimum(o + h_steps, len(hr) - 1)]
    t6 = np.array([temp[k - 24 : k + 1].mean() for k in o])
    et = _et_persist(f, o, h_steps).sum(axis=1)
    exo = np.column_stack([lag, temp[o], t6, np.sin(2 * np.pi * ho / 24), np.cos(2 * np.pi * ho / 24), np.sin(2 * np.pi * ht / 24), np.cos(2 * np.pi * ht / 24), et])
    return lag, exo


class _Baselines:
    """Everything fitted on the TRAINING period only (a label never crosses the training end)."""

    def __init__(self, f: dict, h_steps: int, seed: int, train_stride: int = 4):
        n = len(f["th"])
        o = np.flatnonzero(f["train"])
        o = o[(o >= 96) & (o + h_steps < n) & (o % train_stride == 0)]
        o = o[f["train"][o + h_steps]]
        y0, yt = f["th"][o], f["th"][o + h_steps]
        et = _et_persist(f, o, h_steps).sum(axis=1)
        keep = np.isfinite(y0) & np.isfinite(yt) & np.isfinite(et)
        o, y0, yt = o[keep], y0[keep], yt[keep]
        self.n_train = int(len(o))
        lag, exo = _features(f, o, h_steps)
        sc_ar, sc_rx = StandardScaler().fit(lag), StandardScaler().fit(exo)
        self.ar = (sc_ar, Ridge(alpha=1.0).fit(sc_ar.transform(lag), yt - y0))
        self.rx = (sc_rx, Ridge(alpha=1.0).fit(sc_rx.transform(exo), yt - y0))
        self.gbm = HistGradientBoostingRegressor(max_iter=150, learning_rate=0.08, max_leaf_nodes=15, random_state=seed).fit(exo, yt - y0)
        th_tr = f["th"][f["train"]]
        slot = ((f["ts"].dt.hour * 4 + f["ts"].dt.minute // 15).to_numpy())
        self.mean = float(np.nanmean(th_tr))
        self.clim = np.array([np.nanmean(f["th"][f["train"] & (slot == s)]) for s in range(96)])
        # ET0-proportional dry-down: pp lost per mm of (observed) ET0 over event-free 24 h training windows
        st = twin.dry_windows(th_tr, 96)
        et_tr = f["et_obs"][f["train"]]
        lost = np.array([th_tr[s] - th_tr[s + 96] for s in st])
        dem = np.array([np.nansum(et_tr[s + 1 : s + 97]) for s in st])
        self.b_et = float(lost.sum() / max(dem.sum(), 1e-9)) if len(st) else 0.0
        self.slot = slot

    def predict(self, f: dict, o: np.ndarray, h_steps: int) -> dict:
        y0 = f["th"][o]
        lag, exo = _features(f, o, h_steps)
        et = _et_persist(f, o, h_steps).sum(axis=1)
        tgt = np.minimum(o + h_steps, len(self.slot) - 1)
        return {"clim_mean": np.full(len(o), self.mean), "clim_hourly_shift": y0 + self.clim[self.slot[tgt]] - self.clim[self.slot[o]], "et0_drift": y0 - self.b_et * et,
                "ar": y0 + self.ar[1].predict(self.ar[0].transform(lag)), "ridge_exog": y0 + self.rx[1].predict(self.rx[0].transform(exo)), "gbm": y0 + self.gbm.predict(exo)}


def _origins(f: dict, split: str, h_steps: int, stride: int) -> np.ndarray:
    n = len(f["th"])
    o = np.flatnonzero(f[split])
    o = o[(o >= 96) & (o + h_steps < n) & (o % stride == 0)]
    ok = np.isfinite(f["th"][o]) & np.isfinite(f["th"][o + h_steps]) & np.isfinite(_et_persist(f, o, h_steps)).all(axis=1)
    return o[ok]


def _forecasts(f: dict, ctx: dict, h_steps: int, split: str, stride: int, extended: bool, oracle_inputs: np.ndarray | None) -> dict:
    """Predictions of every method at the origins of ``split``. ``extended`` adds the fitted baselines and the oracle-input twin."""
    o = _origins(f, split, h_steps, stride)
    prm, filt, filt_ad, slope = ctx["prm"], ctx["filt"], ctx["filt_ad"], ctx["slope"]
    y0, yt = f["th"][o], f["th"][o + h_steps]
    et_fc = _et_persist(f, o, h_steps)
    idx = o[:, None] + 1 + np.arange(h_steps)[None, :]
    pred = {"persistence": y0, "twin": twin.rollout(filt["theta"][o], et_fc, prm, DT_H)[:, -1], "twin_adaptive": twin.rollout(filt_ad["theta"][o], et_fc, prm, DT_H, kc=filt_ad["kc"][o])[:, -1]}
    if extended:
        pred["dry_rate"] = y0 + slope * h_steps
        pred.update(ctx["base"][h_steps].predict(f, o, h_steps))
        if oracle_inputs is not None:
            pred["twin_oracle_inputs"] = twin.rollout(filt["theta"][o], et_fc, prm, DT_H, inputs=oracle_inputs[idx])[:, -1]
    return {"o": o, "y": yt, "pred": pred, "event": (f["th"][idx].max(axis=1) - y0) > RISE_PP}


# ----------------------------------------------------------------------------------------------------------------- conformal variants
def aci_stream(cal_scores, stream, alpha: float, gamma: float, delay: int, cap: str = "max") -> dict:
    """Adaptive conformal inference with delayed labels. ``cap`` = ``max`` reproduces ``exp_sensor_conformal.aci_halfwidths`` exactly (half-width limited to the largest calibration
    residual); ``none`` returns an infinite interval when the working level asks for more than the calibration set can give (the original method); ``2x`` limits it to twice the largest
    residual. ``capped`` is the share of steps on which the requested quantile lay beyond the calibration set, i.e. on which the cap changed the interval."""
    s = np.sort(np.asarray(cal_scores, float))
    n = len(s)
    st = np.asarray(stream, float)
    a_t = np.full(len(st), alpha)
    err = np.zeros(len(st))
    q = np.empty(len(st))
    beyond = np.zeros(len(st), bool)
    for t in range(len(st)):
        if t >= delay:
            a_t[t] = a_t[t - 1] + gamma * (alpha - err[t - delay])
        elif t > 0:
            a_t[t] = a_t[t - 1]
        lvl = 1.0 - a_t[t]
        k = int(np.ceil((n + 1) * lvl)) if lvl > 0 else 0
        if k <= 0:
            q[t] = 0.0
        elif k > n:
            beyond[t] = True
            q[t] = s[-1] if cap == "max" else (np.inf if cap == "none" else 2.0 * s[-1])
        else:
            q[t] = s[k - 1]
        err[t] = float(st[t] > q[t])
    return {"q": q, "beyond": beyond, "err": err}


def quantile_tracker(cal_scores, stream, alpha: float, eta_mult: float, delay: int) -> np.ndarray:
    """Integrator-style quantile tracking (the 'I' term of conformal PID, our implementation, not tuned): start at the calibration quantile and move it by
    eta * (missed - alpha) as delayed labels arrive; eta is ``eta_mult`` times the largest calibration residual. No cap and no guarantee."""
    s = np.asarray(cal_scores, float)
    cur, eta = conformal_quantile(s, alpha), eta_mult * float(s.max())
    cur = cur if np.isfinite(cur) else float(s.max())
    st = np.asarray(stream, float)
    q, err = np.empty(len(st)), np.zeros(len(st))
    for t in range(len(st)):
        if t >= delay:
            cur = max(cur + eta * (err[t - delay] - alpha), 0.0)
        q[t] = cur
        err[t] = float(st[t] > cur)
    return q


def _cov_metrics(cal: np.ndarray, err: np.ndarray, alpha: float, delay: int, block: int, seed: int) -> dict:
    q0 = conformal_quantile(cal, alpha)
    out = {"static": {"coverage": float((err <= q0).mean()), "width": float(2 * q0)}}
    mx = float(np.max(cal))
    for name, cap, gamma in ACI_VARIANTS:
        r = aci_stream(cal, err, alpha, gamma, delay, cap)
        cov = err <= r["q"]
        width = np.where(np.isfinite(r["q"]), r["q"], 2.0 * mx)               # an infinite interval is scored at twice the largest residual (width only; it counts as covering)
        out[name] = {"coverage": float(cov.mean()), "width": float(2 * width.mean()), "share_beyond_calibration": float(r["beyond"].mean()), "n_eff": effective_sample_size(cov)}
        if name == "aci_max_g0.02":
            out[name]["coverage_ci"] = block_ci(cov.astype(float), block, 1000, seed)
    for name, eta in TRACKERS:
        q = quantile_tracker(cal, err, alpha, eta, delay)
        cov = err <= q
        out[name] = {"coverage": float(cov.mean()), "width": float(2 * q.mean()), "n_eff": effective_sample_size(cov)}
    out["oracle_width_for_90pct"] = float(2 * np.quantile(err, 1 - alpha))
    out["max_cal_residual"] = mx
    out["test_error_above_max_cal"] = float((err > mx).mean())
    out["n"] = int(len(err))
    return out


# ----------------------------------------------------------------------------------------------------------------- sensitivity
def _test_mae(f: dict, prm: twin.TwinParams, q: float, r: float, gate: float, h_steps: int, stride: int) -> float:
    filt = twin.run_filter(f["th"], f["et_yest"], prm, q, r, DT_H, gate=gate)
    o = _origins(f, "test", h_steps, stride)
    pred = twin.rollout(filt["theta"][o], _et_persist(f, o, h_steps), prm, DT_H)[:, -1]
    return float(np.mean(np.abs(f["th"][o + h_steps] - pred)))


def _sensitivity(f: dict, ctx: dict, stride: int, h_h: int = 24) -> dict:
    prm, q, r = ctx["prm"], ctx["q"], ctx["r"]
    hs = int(round(h_h / DT_H))
    o = _origins(f, "test", hs, stride)
    pers = float(np.mean(np.abs(f["th"][o + hs] - f["th"][o])))
    base = _test_mae(f, prm, q, r, 4.0, hs, stride)
    cells = {"base": base}
    for m in (0.5, 0.75, 1.25, 1.5):
        cells[f"kc_x{m}"] = _test_mae(f, replace(prm, kc=prm.kc * m), q, r, 4.0, hs, stride)
    for zr in (150.0, 600.0):
        cells[f"zr_{int(zr)}"] = _test_mae(f, replace(prm, zr_mm=zr), q, r, 4.0, hs, stride)
    for p in (0.3, 0.7):
        cells[f"p_{p}"] = _test_mae(f, replace(prm, p=p), q, r, 4.0, hs, stride)
    for tau in (12.0, 72.0):
        cells[f"tau_{int(tau)}h"] = _test_mae(f, replace(prm, tau_drain_h=tau), q, r, 4.0, hs, stride)
    for d, nm in ((-1.0, "fc_minus1"), (1.0, "fc_plus1")):
        cells[nm] = _test_mae(f, replace(prm, theta_fc=prm.theta_fc + d), q, r, 4.0, hs, stride)
    for d, nm in ((-1.0, "wp_minus1"), (1.0, "wp_plus1")):
        cells[nm] = _test_mae(f, replace(prm, theta_wp=prm.theta_wp + d), q, r, 4.0, hs, stride)
    for k in (0.0005, 0.002):
        cells[f"loss_{k}"] = _test_mae(f, replace(prm, k_loss_per_h=k), q, r, 4.0, hs, stride)
    for m in (0.1, 10.0):
        cells[f"q_x{m}"] = _test_mae(f, prm, q * m, r, 4.0, hs, stride)
        cells[f"r_x{m}"] = _test_mae(f, prm, q, r * m, 4.0, hs, stride)
    for gte in (2.0, 3.0, 6.0, 1e9):
        cells[f"gate_{gte:g}"] = _test_mae(f, prm, q, r, gte, hs, stride)
    ratios = {k: v / pers for k, v in cells.items()}
    # optimistic bound: choose kc and the redistribution loss on the TEST period itself
    grid = {}
    for hh in (6, 24, 72):
        h2 = int(round(hh / DT_H))
        o2 = _origins(f, "test", h2, stride)
        p2 = float(np.mean(np.abs(f["th"][o2 + h2] - f["th"][o2])))
        best = (np.inf, None)
        for kc in (0.05, 0.1, 0.2, 0.3, 0.45, 0.6, 0.8, 1.0, 1.3):
            for kl in (0.0, 0.0005, 0.002):
                m = _test_mae(f, replace(prm, kc=kc, k_loss_per_h=kl), q, r, 4.0, h2, stride)
                if m < best[0]:
                    best = (m, {"kc": kc, "k_loss_per_h": kl})
        grid[f"{hh}h"] = {"best_mae": best[0], "persistence_mae": p2, "best_ratio": best[0] / p2, "at": best[1]}
    return {"persistence_mae_24h": pers, "mae_24h": cells, "ratio_24h": ratios, "min_ratio_24h": float(min(ratios.values())), "max_ratio_24h": float(max(ratios.values())),
            "test_tuned_grid": grid, "grid_note": "kc and redistribution loss chosen on the TEST period: optimistic, never a result"}


# ----------------------------------------------------------------------------------------------------------------- artefacts
def _perm_p(stat_fn, steps: np.ndarray, n: int, n_perm: int, seed: int) -> float:
    """Circular-shift permutation p-value (two-sided) of ``stat_fn(step indices)``: event times are shifted together by a random offset, which keeps their spacing and the
    autocorrelation of the covariates, and asks whether the observed value is unusual."""
    g = np.random.default_rng(seed)
    obs = stat_fn(steps)
    sims = np.array([stat_fn((steps + g.integers(1, n)) % n) for _ in range(n_perm)])
    return float((1 + np.sum(np.abs(sims - np.mean(sims)) >= abs(obs - np.mean(sims)))) / (n_perm + 1))


def _artefacts(g: pd.DataFrame, f: dict, zr_mm: float, seed: int, n_perm: int = 1000) -> dict:
    th = f["th"]
    n = len(th)
    days = n / 96.0
    d = np.diff(th)
    sig = float(1.4826 * np.median(np.abs(d - np.median(d))))
    pos_sum = float(d[d > 0].sum() / days)
    noise_only = float(96.0 * sig / np.sqrt(2.0 * np.pi))
    out: dict = {"sigma_step_pp": sig, "positive_increments_pp_per_day": pos_sum, "noise_only_expectation_pp_per_day": noise_only,
                 "share_of_positive_increments_explained_by_noise": float(min(noise_only / max(pos_sum, 1e-9), 1.0))}
    day = g["Timestamp"].dt.normalize().to_numpy()
    slot = (g["Timestamp"].dt.hour * 4 + g["Timestamp"].dt.minute // 15).to_numpy()

    def cycle(x):
        a = np.asarray(x, float)
        anom = a - pd.Series(a).groupby(day).transform("mean").to_numpy()
        return pd.Series(anom).groupby(slot).mean().to_numpy()

    cth, ctb, cta = cycle(th), cycle(g["Sensor_Board_Temperature_C"]), cycle(g["Atm_Temperature_C"])
    out["diurnal_peak_to_peak_pp"] = float(cth.max() - cth.min())
    out["diurnal_corr_with_board_temp"] = float(np.corrcoef(cth, ctb)[0, 1])
    out["diurnal_corr_with_air_temp"] = float(np.corrcoef(cth, cta)[0, 1])
    h = pd.DataFrame({"th": th, "tb": g["Sensor_Board_Temperature_C"].to_numpy(), "ts": g["Soil_Temperature_C"].to_numpy(), "ta": g["Atm_Temperature_C"].to_numpy()}).rolling(4, min_periods=4).mean().iloc[3::4]
    dd = h.diff().dropna().clip(-1.0, 1.0)
    A = np.column_stack([dd["tb"], dd["ts"], dd["ta"]])
    beta, *_ = np.linalg.lstsq(A, dd["th"], rcond=None)
    out["temperature_coefficient_pp_per_C"] = {"board": float(beta[0]), "soil": float(beta[1]), "air": float(beta[2])}
    out["temperature_regression_r2"] = float(1 - ((dd["th"] - A @ beta) ** 2).sum() / ((dd["th"] - dd["th"].mean()) ** 2).sum())
    ev = detect_rises(th)
    pers = ev["persists"]
    per = {}
    for name in ("train", "cal", "test"):
        m = f[name]
        sel = m[ev["step"]]
        nd = max(m.sum() / 96.0, 1e-9)
        per[name] = {"days": float(nd), "persistent_rises": int((sel & pers).sum()), "per_day": float((sel & pers).sum() / nd), "pp_per_day": float(ev["rise_pp"][sel & pers].sum() / nd),
                     "non_persistent_rises": int((sel & ~pers).sum()), "positive_increments_pp_per_day": float(np.maximum(np.diff(th[m]), 0).sum() / nd)}
    out["rises"] = {"threshold_pp": 0.5, "n": int(len(ev["step"])), "share_persisting_one_day": float(pers.mean()) if len(pers) else float("nan"), "by_period": per, "median_rise_pp": float(np.median(ev["rise_pp"])) if len(pers) else float("nan"),
                    "implied_mm_per_rise": float(np.median(ev["rise_pp"]) * zr_mm / 100.0) if len(pers) else float("nan")}
    hour = g["Timestamp"].dt.hour.to_numpy()[ev["step"]] if len(ev["step"]) else np.array([], int)
    bins = np.bincount(hour // 6, minlength=4) if len(hour) else np.zeros(4, int)
    out["rises"]["by_6h_block_of_day"] = bins.tolist()
    out["rises"]["uniform_hour_chi2_p"] = float(sps.chisquare(bins).pvalue) if bins.sum() >= 8 else float("nan")
    # independent channels: 24 h air-pressure change before the rise, and the daily temperature range on the rise day
    p = g["Atm_Pressure_inHg"].to_numpy()
    dp = np.full(n, np.nan)
    dp[96:] = p[96:] - p[:-96]
    ta = g["Atm_Temperature_C"]
    dtr = (ta.groupby(day).transform("max") - ta.groupby(day).transform("min")).to_numpy()
    if len(ev["step"]) >= 5:
        st = ev["step"]
        f_dp = lambda s: float(np.nanmean(dp[s]))  # noqa: E731
        f_dtr = lambda s: float(np.nanmean(dtr[s]))  # noqa: E731
        out["rises"]["pressure_change_24h_inHg_mean_before_rises"] = f_dp(st)
        out["rises"]["pressure_change_24h_inHg_all_steps"] = float(np.nanmean(dp))
        out["rises"]["pressure_perm_p"] = _perm_p(f_dp, st, n, n_perm, seed)
        out["rises"]["daily_temp_range_C_on_rise_days"] = f_dtr(st)
        out["rises"]["daily_temp_range_C_all_days"] = float(np.nanmean(dtr))
        out["rises"]["temp_range_perm_p"] = _perm_p(f_dtr, st, n, n_perm, seed + 1)
    return out


# ----------------------------------------------------------------------------------------------------------------- ablations
def _et_from_daily(f: dict, daily: pd.Series, lat: float, mode: str) -> np.ndarray:
    d = daily.copy()
    d.index = pd.to_datetime(d.index).normalize()
    d = d.reindex(pd.date_range(d.index.min(), d.index.max(), freq="D")).interpolate(limit_direction="both")
    if mode == "yesterday":
        d = d.shift(1).fillna(d.iloc[0])
    return d.reindex(pd.to_datetime(f["date"])).to_numpy() * f["w"]


def read_weather(path) -> pd.DataFrame:
    """Daily weather for the ablations. Columns (case-insensitive): ``date`` and any of ``tmin, tmax`` (C), ``rh_mean`` (%), ``wind_ms`` (m/s at 2 m), ``rs_mj`` (MJ m-2 day-1),
    ``precip_mm``. ``scripts/download_nasa_power_kolkata.py`` writes this file."""
    w = pd.read_csv(path)
    w.columns = [c.strip().lower() for c in w.columns]
    w["date"] = pd.to_datetime(w["date"]).dt.normalize()
    return w.set_index("date").sort_index()


def read_input_log(path, farm: str) -> pd.DataFrame:
    """An irrigation / rain log: ``timestamp, mm`` and optionally ``farm_id`` (rows without a farm apply to every farm)."""
    lg = pd.read_csv(path, parse_dates=["timestamp"])
    lg.columns = [c.strip().lower() for c in lg.columns]
    if "farm_id" in lg.columns:
        lg = lg[lg["farm_id"].isna() | (lg["farm_id"] == farm)]
    return lg


def _ablation(f: dict, ctx: dict, lat: float, stride: int, weather: pd.DataFrame | None, log: pd.DataFrame | None) -> dict:
    out: dict = {}
    prm0, q, r = ctx["prm"], ctx["q"], ctx["r"]
    hs_all = {hh: int(round(hh / DT_H)) for hh in (6, 24, 72)}

    def evaluate(prm, filt, et_future_fn=None, fut_inputs=None):
        res = {}
        for hh, hs in hs_all.items():
            o = _origins(f, "test", hs, stride)
            idx = o[:, None] + 1 + np.arange(hs)[None, :]
            et = _et_persist(f, o, hs) if et_future_fn is None else et_future_fn(o, hs)
            inp = None if fut_inputs is None else fut_inputs[idx]
            pred = twin.rollout(filt["theta"][o], et, prm, DT_H, inputs=inp)[:, -1]
            e, ep = np.abs(f["th"][o + hs] - pred), np.abs(f["th"][o + hs] - f["th"][o])
            res[f"{hh}h"] = {"mae": float(e.mean()), "persistence_mae": float(ep.mean()), "ratio": float(e.mean() / ep.mean())}
        return res

    if weather is not None and {"tmin", "tmax", "rh_mean", "wind_ms", "rs_mj"} <= set(weather.columns):
        w = weather.reindex(pd.to_datetime(f["daily"].index)).interpolate(limit_direction="both")
        doy = w.index.dayofyear.to_numpy()
        pm = pd.Series(twin.penman_monteith_et0(w["tmin"], w["tmax"], doy, lat, w["rs_mj"], w["wind_ms"], rh_mean=w["rh_mean"]), index=w.index)
        g2 = dict(f)
        g2["et_obs"], g2["et_yest"], g2["daily"] = _et_from_daily(f, pm, lat, "observed"), _et_from_daily(f, pm, lat, "yesterday"), pm
        prm = twin.fit_params(f["th"][f["train"]], g2["et_obs"][f["train"]], twin.TwinParams(lat_deg=lat), DT_H)
        filt = twin.run_filter(f["th"], g2["et_yest"], prm, q, r, DT_H)
        out["penman_monteith"] = {"mean_et0_pm_mm_day": float(pm.mean()), "mean_et0_hargreaves_mm_day": float(f["daily"].mean()), "kc_fitted": float(prm.kc),
                                  "daily_corr_with_hargreaves": float(np.corrcoef(pm.to_numpy(), f["daily"].reindex(pm.index).to_numpy())[0, 1]),
                                  "forecast": evaluate(prm, filt, lambda o, hs: _et_persist(g2, o, hs))}
    else:
        out["penman_monteith"] = {"status": "not run", "reason": "no weather file with tmin, tmax, rh_mean, wind_ms, rs_mj was supplied (the hosts that serve gridded weather are blocked in the build environment)"}
    inputs = None
    if log is not None and not len(log):
        out["recorded_inputs"] = {"status": "not run", "reason": "the input log has no rows for this farm"}
        return out
    if log is not None:
        inputs = np.zeros(len(f["th"]))
        pos = np.searchsorted(f["ts"].to_numpy(), log["timestamp"].to_numpy())
        for i, mm in zip(np.clip(pos, 0, len(inputs) - 1), log["mm"].to_numpy(float), strict=True):
            inputs[i] += mm
        src = "input_log"
    elif weather is not None and "precip_mm" in weather.columns:
        pr = weather["precip_mm"].reindex(pd.to_datetime(f["date"])).fillna(0.0).to_numpy()
        inputs = pr / 96.0                                    # daily rain spread evenly over the day's 96 steps (timing unknown)
        src = "daily_precip_spread_evenly"
    if inputs is not None:
        filt = twin.run_filter(f["th"], f["et_yest"], prm0, q, r, DT_H, input_mm=inputs)
        out["recorded_inputs"] = {"source": src, "total_mm": float(inputs.sum()), "filter_event_share": float(filt["event"].mean()),
                                  "forecast_filter_only": evaluate(prm0, filt), "forecast_with_future_inputs_oracle": evaluate(prm0, filt, fut_inputs=inputs)}
    else:
        out["recorded_inputs"] = {"status": "not run", "reason": "no rain/irrigation log or daily precipitation supplied; the dataset has none"}
    return out


# ----------------------------------------------------------------------------------------------------------------- driver
def _paper3_coverage(path) -> dict:
    import json

    p = Path(path)
    if not p.exists():
        return {"status": "record not found", "path": str(path)}
    rec = json.load(open(p))
    r = rec["metrics"]["results"]
    out = {"run": p.parent.name, "git_sha": (rec.get("git_sha") or "")[:7], "task": rec["metrics"]["protocol"]["task"], "stream": "April rows in time order (about 2 800 per farm), gamma 0.02, labels delayed 24 steps"}
    for k in (1, 2):
        base = f"within_farm_{k}/mcar0.2/base_only"
        out[f"farm{k}"] = {m: {"coverage": r[f"{base}/{m}"]["coverage"]["mean"], "width": r[f"{base}/{m}"]["width"]["mean"]} for m in ("clean_marginal", "stream_marginal_mcar", "stream_aci_marginal") if f"{base}/{m}" in r}
        out[f"farm{k}"]["persistence_mae_6h"] = r[f"within_farm_{k}/reference/persistence"]["mae"]["mean"]
    return out


def run(csv_path, seed: int = 0, alpha: float = 0.1, train_end: str = "2025-03-01", cal_end: str = "2025-04-01", horizons_h=(6, 24, 72), stride_steps: int = 24, lat_deg: float = 22.57,
        n_boot: int = 2000, weather_csv: str | None = None, input_log_csv: str | None = None, paper3_record: str | None = "results/sensor_conformal_s0_315a895c_e3feb1a6/metrics.json",
        dense_conformal: bool = True, sensitivity: bool = True) -> dict:
    warnings.filterwarnings("ignore")
    raw = pd.read_csv(csv_path, parse_dates=["Timestamp"])
    farms = sorted(raw["Farm_ID"].unique())
    weather = read_weather(weather_csv) if weather_csv else None
    out: dict = {"protocol": {"data": "EcoIrrigate Kolkata, 2 farms, 15-min", "train_end": train_end, "cal_end": cal_end, "horizons_h": list(horizons_h), "alpha": alpha, "origin_stride_steps": stride_steps,
                              "n_boot": n_boot, "bootstrap": "paired moving-block bootstrap over forecast origins, block = max(8, 2 x ceil(horizon / origin spacing)) origins",
                              "caveat": "two farms, one season, no rain or irrigation record; the oracle-input twin is non-causal and is an upper bound, not a forecast; the test-tuned grid is optimistic"},
                 "baselines": {}, "conformal": {}, "sensitivity": {}, "artefacts": {}, "rolling": {}, "ablations": {}}
    for tgt in farms:
        g = raw[raw["Farm_ID"] == tgt].sort_values("Timestamp").reset_index(drop=True)
        f = _prep(g, lat_deg, train_end, cal_end)
        prm, q, r, slope = _fit_for(f, lat_deg)
        filt = twin.run_filter(f["th"], f["et_yest"], prm, q, r, DT_H, gate=4.0)
        _, filt_ad = _select_qkc(f, prm, q, r, slope, 4.0, stride_steps)
        ev = detect_rises(f["th"])
        oracle_in = input_series_mm(len(f["th"]), ev, prm.zr_mm)
        ctx = {"prm": prm, "q": q, "r": r, "slope": slope, "filt": filt, "filt_ad": filt_ad, "base": {}}
        for hh in horizons_h:
            hs = int(round(hh / DT_H))
            ctx["base"][hs] = _Baselines(f, hs, seed)
            cal = _forecasts(f, ctx, hs, "cal", stride_steps, True, oracle_in)
            tst = _forecasts(f, ctx, hs, "test", stride_steps, True, oracle_in)
            err = {m: np.abs(tst["y"] - p) for m, p in tst["pred"].items()}
            block = int(min(max(8, 2 * int(np.ceil(hs / stride_steps))), max(len(tst["y"]) // 4, 1)))
            cell = {"n": int(len(tst["y"])), "block": block, "train_origins": ctx["base"][hs].n_train, "methods": {}}
            for m in BASELINES:
                if m not in err:
                    continue
                d = {"mae": block_ci(err[m], block, n_boot, seed)}
                if m != "persistence":
                    d["vs_persistence"] = paired_ratio(err[m], err["persistence"], block, n_boot, seed)
                    d["dm_vs_persistence"] = diebold_mariano(err[m], err["persistence"], lag=block - 1)
                cell["methods"][m] = d
            for a, b in (("twin_adaptive", "twin"), ("gbm", "twin_adaptive"), ("ridge_exog", "ar")):
                cell.setdefault("pairs", {})[f"{a}_vs_{b}"] = paired_ratio(err[a], err[b], block, n_boot, seed)
            best = min((m for m in err if m not in ("persistence", "twin_oracle_inputs")), key=lambda m: err[m].mean())
            cell["best_non_oracle"] = {"method": best, "mae": float(err[best].mean()), "ratio_to_persistence": float(err[best].mean() / err["persistence"].mean())}
            out["baselines"][f"{tgt}/{hh}h"] = cell
            # conformal on the paper's origin stream
            ds = max(1, int(np.ceil(hs / stride_steps)))
            cc = {"paper_stream": {m: _cov_metrics(np.abs(cal["y"] - cal["pred"][m]), err[m], alpha, ds, block, seed) for m in ("persistence", "twin", "twin_adaptive", "gbm")}}
            if dense_conformal:
                cald, tstd = _forecasts(f, ctx, hs, "cal", 1, False, None), _forecasts(f, ctx, hs, "test", 1, False, None)
                cc["dense_stream"] = {m: _cov_metrics(np.abs(cald["y"] - cald["pred"][m]), np.abs(tstd["y"] - tstd["pred"][m]), alpha, hs, max(hs, 8), seed) for m in CORE}
            out["conformal"][f"{tgt}/{hh}h"] = cc
            if hh == 24:
                wk = pd.Series(f["ts"].to_numpy()[np.concatenate([cal["o"], tst["o"]])]).dt.to_period("W").astype(str).to_numpy()
                e_all = {m: np.concatenate([np.abs(cal["y"] - cal["pred"][m]), err[m]]) for m in ("persistence", "twin", "twin_adaptive", "gbm", "ridge_exog")}
                rows = []
                for wv in pd.unique(wk):
                    s = wk == wv
                    if s.sum() >= 8:
                        rows.append({"week": str(wv), "n": int(s.sum()), **{f"{m}_ratio": float(e_all[m][s].mean() / max(e_all["persistence"][s].mean(), 1e-9)) for m in e_all if m != "persistence"}})
                out["rolling"][tgt] = {"horizon_h": 24, "weeks": rows, "share_weeks_twin_worse": float(np.mean([w_["twin_ratio"] > 1 for w_ in rows])) if rows else float("nan"),
                                       "share_weeks_gbm_worse": float(np.mean([w_["gbm_ratio"] > 1 for w_ in rows])) if rows else float("nan")}
        if sensitivity:
            out["sensitivity"][tgt] = _sensitivity(f, ctx, stride_steps)
        out["artefacts"][tgt] = _artefacts(g, f, prm.zr_mm, seed)
        log = read_input_log(input_log_csv, tgt) if input_log_csv else None
        out["ablations"][tgt] = _ablation(f, ctx, lat_deg, stride_steps, weather, log)
    out["paper3_reconciliation"] = _paper3_coverage(Path(__file__).resolve().parents[1] / paper3_record) if paper3_record else {"status": "not requested"}
    return out


__all__ = ["run", "paired_ratio", "diebold_mariano", "block_ci", "block_indices", "aci_stream", "quantile_tracker", "detect_rises", "input_series_mm", "effective_sample_size", "read_weather", "read_input_log"]
