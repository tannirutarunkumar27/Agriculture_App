"""Paper 3, real sensor data: scale-normalised and CQR scores with mask features, bounded / aggregated online trackers, and a decision layer.

Follow-up to ``exp_sensor_drift`` (docs/29), where a quantile tracker driven by delayed April errors reached coverage 0.89 at intervals about 15 % wider than
the best constant half-width in hindsight (the ``oracle``). Open questions answered here, on the same April stream with 6-h label delay and simulated dropout:

SCORES   Does a score that knows the mask make intervals adapt per row, so the same coverage costs less width?
  norm_*   locally weighted score |y - pred| / sigma(x, mask), sigma = gradient-boosted model of the absolute residual, fitted on OUT-OF-FOLD training residuals
           (4 contiguous time blocks with a gap) of masked inputs; the half-width is q * sigma(x_t, mask_t)
  cqr_*    conformalised quantile regression (Romano et al. 2019): gradient-boosted 5 % / 95 % quantiles of the change from the base forecast on masked inputs,
           scores max(lo - y, y - hi) calibrated on March (MCAR 0.2 masks)
  *_static the March quantile, fixed; *_track the same score driven through the delayed quantile tracker.
TRACKERS Can the tracker be made bounded and robust to its step size?
  track_bounded    tracker clipped to [0, 2 x the March q99] (the clip keeps widths finite when errors are heavy-tailed)
  ewa_trackers     fixed-share exponentially weighted aggregation of trackers with step multipliers {0.01, 0.03, 0.1, 0.3} on delayed pinball loss, in the spirit of
                   DtACI / AgACI (Gibbs & Candes 2022; Zaffran et al. 2022), NOT a faithful port
  sf_ogd_d{m}      scale-free online gradient descent on the pinball loss, step D / sqrt(sum g^2) with D = m x the March q99, in the spirit of Bhatnagar et al. (2023); the
                   exact algorithm of that paper was NOT checked against its reference code
DECISION What do the intervals buy a decision? Irrigate at step t when the LOWER bound of the forecast moisture is below a stress level theta; a stress event is a realised
         moisture below theta. theta is the 10 % or 25 % quantile of the April target moisture (a design choice that fixes the event rate; there is no agronomic threshold in the
         data). Reported: sensitivity, false-alarm rate and expected cost per step with miss : false-alarm cost ratios 2, 5 and 10 (false alarm = 1), for every interval
         method and for the point forecast with no interval.
Everything is simulated dropout on a real series (docs/28); numbers come from the run record, not from this docstring.
"""

from __future__ import annotations

import warnings
from functools import partial

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from . import stats
from .conformal import conformal_quantile, missing_count_bucket
from .exp_sensor_conformal import (
    BUCKET_CAP,
    CHANNELS,
    FARM_COL,
    HORIZON,
    Forecaster,
    aci_halfwidths,
    apply_mask,
    board_fail_mask,
    build_farm,
    mcar_channel_mask,
    split_masks,
)

TRACK_C = (0.02, 0.05, 0.1, 0.2)
EWA_STEPS = (0.01, 0.03, 0.1, 0.3)
SF_D = (0.1, 0.25, 0.5)
EWA_ETAS = (5.0, 20.0)     # fixed a priori and both reported (losses are divided by the March q90, so a step's loss is about 0.1); no selection between them
EWA_SHARE = 0.01
N_BLOCKS = 4
GAP = 2 * HORIZON
DECISION_LEVELS = (0.10, 0.25)
COST_RATIOS = (2.0, 5.0, 10.0)


# ---------------------------------------------------------------------------------------------------------------------------------- online trackers
def track(q0: float, scores: np.ndarray, step: float, alpha: float, delay: int = HORIZON, lo: float = 0.0, hi: float = np.inf) -> np.ndarray:
    """q <- clip(q + step * (err - alpha), lo, hi) driven by the error indicator of the forecast issued ``delay`` steps earlier; returns the q used at each step."""
    n = len(scores)
    q = np.empty(n)
    err = np.zeros(n)
    cur = float(q0)
    for t in range(n):
        if t >= delay:
            cur = min(max(cur + step * (err[t - delay] - alpha), lo), hi)
        q[t] = cur
        err[t] = float(scores[t] > cur)
    return q


def sf_ogd(q0: float, scores: np.ndarray, d_scale: float, alpha: float, delay: int = HORIZON, lo: float = 0.0, hi: float = np.inf, g2_init: float = 1.0) -> np.ndarray:
    """Scale-free OGD on the pinball loss: q <- q + D / sqrt(g2_init + sum g^2) * (err - alpha), g = err - alpha, delayed feedback. A first version started the sum at 1e-12,
    which makes the first steps D / 0.1 (huge) and gave widths 6-19 pp in a smoke run; the initial sum is now 1 (one unit-gradient prior), fixed before the official run."""
    n = len(scores)
    q = np.empty(n)
    err = np.zeros(n)
    cur, g2 = float(q0), float(g2_init)
    for t in range(n):
        if t >= delay:
            g = err[t - delay] - alpha
            g2 += g * g
            cur = min(max(cur + d_scale / np.sqrt(g2) * g, lo), hi)
        q[t] = cur
        err[t] = float(scores[t] > cur)
    return q


def ewa_trackers(q0: float, scores: np.ndarray, steps, alpha: float, scale: float, delay: int = HORIZON, eta: float = 5.0, share: float = EWA_SHARE) -> dict:
    """Fixed-share exponentially weighted average of trackers with different steps; weights follow the delayed pinball loss (level 1 - alpha) of each expert's own q."""
    steps = np.asarray(steps, dtype=float) * scale
    n, k = len(scores), len(steps)
    cur = np.full(k, float(q0))
    w = np.full(k, 1.0 / k)
    q_e, err_e = np.empty((n, k)), np.zeros((n, k))
    q = np.empty(n)
    wsum = np.zeros(k)
    for t in range(n):
        if t >= delay:
            j = t - delay
            cur = np.maximum(cur + steps * (err_e[j] - alpha), 0.0)
            u = scores[j] - q_e[j]
            loss = ((1 - alpha) * np.maximum(u, 0.0) + alpha * np.maximum(-u, 0.0)) / scale
            w = w * np.exp(-eta * loss)
            w = w / w.sum()
            w = (1 - share) * w + share / k
        q_e[t] = cur
        q[t] = float(w @ cur)
        err_e[t] = (scores[t] > cur).astype(float)
        wsum += w
    return {"q": q, "mean_weights": (wsum / n).tolist()}


# ---------------------------------------------------------------------------------------------------------------------------------- scale and quantile models
def _feats(Z: np.ndarray, mask: np.ndarray) -> np.ndarray:
    return np.hstack([Z, mask.sum(axis=1, keepdims=True)])


def oof_abs_residuals(kind: str, X, y, chan, seed: int, rng) -> tuple[np.ndarray, np.ndarray]:
    """Out-of-fold absolute residuals of the forecaster on randomly masked training rows: 4 contiguous time blocks, the model for a block is fitted without the rows within
    ``GAP`` steps of that block. Returns masked features (with NaN) + missing count, and |y - pred|."""
    n = len(y)
    edges = np.linspace(0, n, N_BLOCKS + 1).astype(int)
    feats, res = [], []
    for k in range(N_BLOCKS):
        a, b = edges[k], edges[k + 1]
        tr = np.r_[0:max(a - GAP, 0), min(b + GAP, n):n]
        fc = Forecaster(kind, seed + 31 * k).fit(X[tr], y[tr], chan)
        rate = rng.uniform(0.0, 0.5, size=(b - a, 1))
        mask = rng.random((b - a, len(CHANNELS))) < rate
        pred = fc.predict(X[a:b], mask)
        feats.append(_feats(apply_mask(X[a:b], chan, mask), mask))
        res.append(np.abs(y[a:b] - pred))
    return np.vstack(feats), np.concatenate(res)


class ScaleModel:
    def __init__(self, seed: int):
        self.m = HistGradientBoostingRegressor(max_iter=100, learning_rate=0.08, max_leaf_nodes=8, min_samples_leaf=40, random_state=seed)

    def fit(self, F, r):
        self.m.fit(F, r)
        self.floor = 0.1 * float(np.median(r)) + 1e-6
        return self

    def sigma(self, F):
        return np.maximum(self.m.predict(F), self.floor)


class QuantileBand:
    """Gradient-boosted lower / upper quantiles of the change y - base(Z) on masked inputs (CQR base)."""

    def __init__(self, fc: Forecaster, alpha: float, seed: int):
        kw = {"max_iter": 100, "learning_rate": 0.08, "max_leaf_nodes": 8, "min_samples_leaf": 40, "random_state": seed}
        self.fc = fc
        self.lo = HistGradientBoostingRegressor(loss="quantile", quantile=alpha / 2, **kw)
        self.hi = HistGradientBoostingRegressor(loss="quantile", quantile=1 - alpha / 2, **kw)

    def fit(self, X, y, chan, rng, copies: int = 2, max_rate: float = 0.5):
        Zs, ys = [X], [y]
        for _ in range(copies):
            rate = rng.uniform(0, max_rate, size=(len(X), 1))
            Zs.append(apply_mask(X, chan, rng.random((len(X), len(CHANNELS))) < rate))
            ys.append(y)
        Z, yy = np.vstack(Zs), np.concatenate(ys)
        target = yy - self.fc._base(Z)
        self.lo.fit(Z, target)
        self.hi.fit(Z, target)
        self.chan = chan
        return self

    def band(self, X, mask):
        Z = apply_mask(X, self.chan, mask)
        base = self.fc._base(Z)
        lo, hi = base + self.lo.predict(Z), base + self.hi.predict(Z)
        return np.minimum(lo, hi), np.maximum(lo, hi)


# ---------------------------------------------------------------------------------------------------------------------------------- metrics
def interval_metrics(lo, hi, y, mask, oracle_width: float, extra: dict | None = None) -> dict:
    cov = (y >= lo) & (y <= hi)
    b = missing_count_bucket(mask, BUCKET_CAP)
    per = [float(cov[b == i].mean()) for i in range(BUCKET_CAP + 1) if (b == i).sum() >= 15]
    weeks = np.array_split(np.arange(len(y)), max(len(y) // 672, 1))
    wk = [float(cov[w].mean()) for w in weeks if len(w) >= 100]
    out = {"coverage": float(cov.mean()), "width": float(np.mean(hi - lo)), "width_over_oracle": float(np.mean(hi - lo) / oracle_width),
           "worst_bucket": float(min(per)) if per else float("nan"), "worst_week": float(min(wk)) if wk else float("nan"),
           "coverage_second_half": float(cov[len(y) // 2:].mean())}
    if extra:
        out.update(extra)
    return out


def decision_metrics(lower: np.ndarray, y: np.ndarray, theta: float, ratios=COST_RATIOS) -> dict:
    """Irrigate when the lower bound is below ``theta``; stress = realised moisture below ``theta``. Costs per step: ratio * missed stress + 1 * false alarm."""
    irr, stress = lower < theta, y < theta
    n = len(y)
    miss, fa = float((stress & ~irr).sum()) / n, float((~stress & irr).sum()) / n
    out = {"sensitivity": float((irr & stress).sum() / max(stress.sum(), 1)), "false_alarm_rate": float((irr & ~stress).sum() / max((~stress).sum(), 1)),
           "stress_rate": float(stress.mean())}
    for r in ratios:
        out[f"cost_r{r:g}"] = r * miss + fa
    return out


def _emit(put, base: str, name: str, lo, hi, extra: dict | None = None, *, y, mask, oracle_width: float, thetas: dict) -> None:
    put(f"{base}/{name}", interval_metrics(lo, hi, y, mask, oracle_width, extra))
    for lv, th in thetas.items():
        put(f"{base}/{name}/decision_q{lv:g}", decision_metrics(lo, y, th))


def _make_mask(name: str, n: int, rng) -> np.ndarray:
    if name == "board_fail":
        return board_fail_mask(n, rng)
    return mcar_channel_mask(n, 0.2 if name == "mcar0.2" else 0.4, rng)


def run(csv_path, seed: int = 0, n_repeats: int = 5, alpha: float = 0.1, train_end: str = "2025-03-01", cal_end: str = "2025-04-01", cal_rate: float = 0.2,
        protocols=("within_farm_1", "within_farm_2", "cross_farm", "cross_farm_cal_target"), kinds=("aug", "base_only"), track_c=TRACK_C, ewa_steps=EWA_STEPS,
        sf_d=SF_D, decision_levels=DECISION_LEVELS) -> dict:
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
        return (f1, s1[0]), (f2, s2[1]), (f2, s2[2])

    for rep in range(n_repeats):
        s = seed + rep
        rng = np.random.default_rng(800_000 + s)
        cache: dict = {}
        for prot in protocols:
            (ftr, mtr), (fcal, mcal_), (fte, mte_) = prot_data(prot)
            Xtr, ytr = ftr["X"][mtr], ftr["y"][mtr]
            Xc, yc = fcal["X"][mcal_], fcal["y"][mcal_]
            Xt, yt = fte["X"][mte_], fte["y"][mte_]
            for kind in kinds:
                key = (id(ftr), kind)
                if key not in cache:                                                   # the trained models depend only on the training farm, not on the protocol
                    fc = Forecaster(kind, s).fit(Xtr, ytr, ftr["chan"])
                    F_oof, r_oof = oof_abs_residuals(kind, Xtr, ytr, ftr["chan"], s, rng) if kind == "aug" else (None, None)
                    if kind == "base_only":
                        n = len(ytr)
                        rate = rng.uniform(0.0, 0.5, size=(n, 1))
                        m_tr = rng.random((n, len(CHANNELS))) < rate
                        F_oof, r_oof = _feats(apply_mask(Xtr, ftr["chan"], m_tr), m_tr), np.abs(ytr - fc.predict(Xtr, m_tr))
                    sm = ScaleModel(s).fit(F_oof, r_oof)
                    qb = QuantileBand(fc, alpha, s).fit(Xtr, ytr, ftr["chan"], rng)
                    cache[key] = (fc, sm, qb)
                fc, sm, qb = cache[key]
                mcal_mask = mcar_channel_mask(len(yc), cal_rate, rng)
                pc = fc.predict(Xc, mcal_mask)
                s_cal = np.abs(yc - pc)
                sig_cal = sm.sigma(_feats(apply_mask(Xc, ftr["chan"], mcal_mask), mcal_mask))
                lo_c, hi_c = qb.band(Xc, mcal_mask)
                e_cal = np.maximum(lo_c - yc, yc - hi_c)
                n_cal = len(yc)
                q_static = conformal_quantile(s_cal, alpha)
                s90, s99 = float(np.quantile(s_cal, 1 - alpha)), float(np.quantile(s_cal, 0.99))
                z_cal = s_cal / sig_cal
                qn_static, z90 = conformal_quantile(z_cal, alpha), float(np.quantile(z_cal, 1 - alpha))
                qc_static = conformal_quantile(e_cal, alpha) if n_cal > 20 else 0.0
                w90 = float(np.mean(hi_c - lo_c)) / 2
                for tname in ("mcar0.2", "mcar0.4", "board_fail"):
                    ms = _make_mask(tname, len(yt), rng)
                    pred = fc.predict(Xt, ms)
                    sc = np.abs(yt - pred)
                    sig = sm.sigma(_feats(apply_mask(Xt, ftr["chan"], ms), ms))
                    lo_b, hi_b = qb.band(Xt, ms)
                    e_st = np.maximum(lo_b - yt, yt - hi_b)
                    oracle = float(np.quantile(sc, 1 - alpha))
                    base = f"{prot}/{tname}/{kind}"
                    thetas = {lv: float(np.quantile(yt, lv)) for lv in decision_levels}

                    emit = partial(_emit, put, base, y=yt, mask=ms, oracle_width=2 * oracle, thetas=thetas)

                    emit("point", pred, pred)
                    emit("oracle", pred - oracle, pred + oracle)
                    emit("static", pred - q_static, pred + q_static)
                    qa = aci_halfwidths(s_cal, sc, alpha)
                    emit("aci", pred - qa, pred + qa, {"at_cap_share": float((qa >= s_cal.max() - 1e-12).mean())})
                    for c in track_c:
                        q = track(q_static, sc, c * s90, alpha)
                        emit(f"track_c{c:g}", pred - q, pred + q)
                    q = track(q_static, sc, 0.1 * s90, alpha, hi=2 * s99)
                    emit("track_bounded_c0.1", pred - q, pred + q, {"at_bound_share": float((q >= 2 * s99 - 1e-12).mean())})
                    for eta in EWA_ETAS:
                        out = ewa_trackers(q_static, sc, ewa_steps, alpha, s90, eta=eta)
                        emit(f"ewa_trackers_eta{eta:g}", pred - out["q"], pred + out["q"])
                    for m in sf_d:
                        q = sf_ogd(q_static, sc, m * s99, alpha)
                        emit(f"sf_ogd_d{m:g}", pred - q, pred + q)
                    # decision-calibrated ONE-SIDED lower bound: irrigate iff P(stress) >= 1 / (1 + r), i.e. use the lower bound that holds with probability r / (1 + r)
                    for r in COST_RATIOS:
                        a_r = 1.0 / (1.0 + r)
                        q0 = conformal_quantile(pc - yc, a_r)
                        q0 = q0 if np.isfinite(q0) else float(np.max(pc - yc))
                        q = track(q0, pred - yt, 0.1 * s90, a_r, lo=-np.inf)
                        for lv, th in thetas.items():
                            put(f"{base}/onesided_r{r:g}/decision_q{lv:g}", decision_metrics(pred - q, yt, th))
                        put(f"{base}/onesided_r{r:g}", {"one_sided_coverage": float((yt >= pred - q).mean()), "target": 1.0 - a_r, "mean_lower_offset": float(q.mean())})
                    # normalised score
                    emit("norm_static", pred - qn_static * sig, pred + qn_static * sig)
                    for c in track_c:
                        z = track(qn_static, sc / sig, c * z90, alpha)
                        emit(f"norm_track_c{c:g}", pred - z * sig, pred + z * sig)
                    # CQR
                    emit("cqr_static", lo_b - qc_static, hi_b + qc_static)
                    for c in track_c:
                        q = track(qc_static, e_st, c * w90, alpha, lo=-np.inf)
                        half = np.maximum((hi_b - lo_b) / 2 + q, 0.0)
                        mid = (hi_b + lo_b) / 2
                        emit(f"cqr_track_c{c:g}", mid - half, mid + half)
    summary: dict = {}
    for path, vals in raw.items():
        keys = vals[0].keys()
        summary[path] = {kk: stats.mean_ci([v[kk] for v in vals if not np.isnan(v[kk])]) for kk in keys}
    return {"protocol": {"dataset": "EcoIrrigate Kolkata (CC BY 4.0), 2 farms, 15-min", "task": f"moisture {HORIZON} steps (6 h) ahead", "alpha": alpha, "repeats": n_repeats,
                         "train_end": train_end, "cal_end": cal_end, "calibration_masks": f"MCAR {cal_rate}", "label_delay_steps": HORIZON,
                         "tracker_step_multipliers": list(track_c), "ewa_steps": list(ewa_steps), "ewa_etas": list(EWA_ETAS), "ewa_share": EWA_SHARE, "sf_ogd_D_multipliers": list(sf_d),
                         "scale_model": f"HistGB on out-of-fold training residuals ({N_BLOCKS} time blocks, gap {GAP} steps) of randomly masked inputs",
                         "decision": {"levels": list(decision_levels), "cost_ratios": list(COST_RATIOS), "rule": "irrigate when the lower bound is below theta; theta = quantile of the April target"},
                         "dropout": "SIMULATED (released file has interpolated, unflagged gaps)"},
            "results": summary}


__all__ = ["run", "track", "sf_ogd", "ewa_trackers", "decision_metrics", "interval_metrics"]
