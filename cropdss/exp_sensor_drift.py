"""Paper 3, real sensor data: drift-aware conformal intervals under sensor dropout (EcoIrrigate, Kolkata), a follow-up to ``exp_sensor_conformal``.

Problem found there (docs/28): static (mask-conditional) split conformal under-covers the April stream (0.70-0.84 vs 0.90) because April errors have a heavier
tail than March's, and adaptive conformal inference (ACI) restores coverage only with intervals 4-6x wider than the typical error, because our ACI draws its
quantile from the March calibration scores only (and is capped at their maximum).

Methods compared on the April stream, in time order, with the true label of a forecast available only ``delay`` = 24 steps (6 h) after it is issued:
* ``static``      marginal split conformal calibrated on March under MCAR 0.2 masks (the baseline that under-covers);
* ``aci``         adaptive conformal inference as in ``exp_sensor_conformal`` (gamma 0.02, capped at the largest calibration score);
* ``decay_h{d}``  recency-weighted conformal in the spirit of non-exchangeable conformal prediction (Barber et al. 2023): the pool is the March scores plus the
                  April scores whose labels have arrived, weighted ``rho ** age`` with half-life ``d`` days, the test point carrying unit weight at +inf;
* ``decay_bucket_h{d}``  the same, per missing-count bucket, falling back to the pooled quantile when the bucket's effective sample size is below 30;
* ``track_c{c}`` / ``track_bucket_c{c}``  a quantile tracker (the proportional term of conformal PID control, Angelopoulos et al. 2023), step = c x the March 90 %
                  score quantile, driven by the delayed error indicator; unbounded (no calibration-range cap).
* ``oracle``      the smallest constant half-width that covers 90 % of the April stream (not attainable online; used only as the width yardstick).

Everything is simulated dropout on a real series (see docs/28); a half-life is chosen on March alone (``select_half_life``) and reported next to the fixed grid,
because March has no drift and a half-life chosen there is expected to be too short for April. Numbers come from the run record, not from this docstring.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from . import stats
from .conformal import conformal_quantile, missing_count_bucket
from .exp_sensor_conformal import (
    BUCKET_CAP,
    CHANNELS,
    FARM_COL,
    HORIZON,
    Forecaster,
    aci_halfwidths,
    board_fail_mask,
    build_farm,
    mcar_channel_mask,
    split_masks,
)

STEP_DAYS = 1.0 / 96.0
HALF_LIVES_DAYS = (3.0, 7.0, 14.0)
TRACK_C = (0.02, 0.05, 0.1)
UPDATE_EVERY = 4            # recompute the weighted quantile hourly (4 x 15 min); labels arrive in 6 h blocks anyway


def weighted_quantile(scores: np.ndarray, w: np.ndarray, alpha: float) -> tuple[float, bool]:
    """Smallest score s with sum(w[score <= s]) >= (1 - alpha) * (sum(w) + 1): the +1 is the test point's unit weight at +inf. Returns (value, capped); capped=True
    when the level is beyond the pool (the exact conformal answer would be +inf) and the pool maximum is returned instead."""
    if len(scores) == 0:
        return float("nan"), True
    order = np.argsort(scores)
    cs = np.cumsum(w[order])
    k = int(np.searchsorted(cs, (1.0 - alpha) * (w.sum() + 1.0), side="left"))
    if k >= len(scores):
        return float(scores[order][-1]), True
    return float(scores[order][k]), False


def decay_halfwidths(cal_scores, cal_age0, cal_bucket, stream_scores, stream_bucket, alpha: float, half_life_days: float, bucketed: bool,
                     delay: int = HORIZON, update_every: int = UPDATE_EVERY, n_min_ess: float = 30.0) -> dict:
    """Recency-weighted conformal half-widths along the stream. ``cal_age0[j]`` = age (steps) of calibration score j at stream step 0 (>= 1).
    A stream score is used only from step ``j + delay`` on. Returns the half-widths, the share of capped quantiles and the mean effective sample size."""
    n = len(stream_scores)
    rho = 0.5 ** (STEP_DAYS / half_life_days)
    q = np.empty(n)
    capped = 0
    ess_sum, n_upd = 0.0, 0
    cur = np.nan
    cur_b = None
    for t in range(n):
        if t % update_every == 0:
            avail = max(t - delay + 1, 0)                  # stream scores 0 .. t - delay are known
            sc = np.concatenate([cal_scores, stream_scores[:avail]])
            age = np.concatenate([cal_age0 + t, t - np.arange(avail)])
            w = rho ** age
            bk = np.concatenate([cal_bucket, stream_bucket[:avail]])
            cur, cap_all = weighted_quantile(sc, w, alpha)
            ess_sum += w.sum() ** 2 / (w ** 2).sum()
            n_upd += 1
            capped += cap_all
            if bucketed:
                cur_b = np.empty(BUCKET_CAP + 1)
                for b in range(BUCKET_CAP + 1):
                    m = bk == b
                    if m.sum() >= 2 and w[m].sum() ** 2 / (w[m] ** 2).sum() >= n_min_ess:
                        cur_b[b], _ = weighted_quantile(sc[m], w[m], alpha)
                    else:
                        cur_b[b] = cur
        q[t] = cur_b[stream_bucket[t]] if bucketed else cur
    return {"q": q, "capped_share": capped / max(n_upd, 1), "ess": ess_sum / max(n_upd, 1)}


def tracker_halfwidths(q0, stream_scores, stream_bucket, alpha: float, step: float, delay: int = HORIZON, bucketed: bool = False, q0_bucket=None) -> np.ndarray:
    """Quantile tracker q <- max(q + step * (err - alpha), 0) driven by the error indicator of the forecast issued ``delay`` steps earlier."""
    n = len(stream_scores)
    q_used = np.empty(n)
    err = np.zeros(n)
    nb = BUCKET_CAP + 1
    cur = np.full(nb, q0) if not bucketed else np.array(q0_bucket, dtype=float)
    for t in range(n):
        if t >= delay:
            j = t - delay
            b = stream_bucket[j] if bucketed else 0
            cur[b] = max(cur[b] + step * (err[j] - alpha), 0.0)
        b_t = stream_bucket[t] if bucketed else 0
        q_used[t] = cur[b_t]
        err[t] = float(stream_scores[t] > q_used[t])
    return q_used


def select_half_life(cal_scores: np.ndarray, cal_bucket: np.ndarray, alpha: float, grid=HALF_LIVES_DAYS, delay: int = HORIZON) -> float:
    """Choose a half-life on the calibration month only: the first half is the pool, the second half a stream. Smallest mean width with coverage >= 1 - alpha - 0.02,
    else the highest coverage. March has no drift, so this tends to pick the shortest half-life; April then shows what that choice costs."""
    n = len(cal_scores)
    h = n // 2
    pool, pb = cal_scores[:h], cal_bucket[:h]
    stream, sb = cal_scores[h:], cal_bucket[h:]
    res = []
    for d in grid:
        out = decay_halfwidths(pool, np.arange(h, 0, -1).astype(float), pb, stream, sb, alpha, d, False, delay)
        cov = float((stream <= out["q"]).mean())
        res.append((d, cov, float(out["q"].mean())))
    ok = [r for r in res if r[1] >= 1 - alpha - 0.02]
    return min(ok, key=lambda r: r[2])[0] if ok else max(res, key=lambda r: r[1])[0]


def _make_mask(name: str, n: int, rng) -> np.ndarray:
    if name == "board_fail":
        return board_fail_mask(n, rng)
    return mcar_channel_mask(n, 0.2 if name == "mcar0.2" else 0.4, rng)


def _stream_metrics(q: np.ndarray, pred: np.ndarray, y: np.ndarray, mask: np.ndarray, oracle_half: float, extra: dict | None = None) -> dict:
    cov = np.abs(y - pred) <= q
    b = missing_count_bucket(mask, BUCKET_CAP)
    per = [float(cov[b == i].mean()) for i in range(BUCKET_CAP + 1) if (b == i).sum() >= 15]
    weeks = np.array_split(np.arange(len(y)), max(len(y) // 672, 1))
    wk = [float(cov[w].mean()) for w in weeks if len(w) >= 100]
    out = {"coverage": float(cov.mean()), "width": float(2 * q.mean()), "width_over_oracle": float(q.mean() / oracle_half),
           "worst_bucket": float(min(per)) if per else float("nan"), "worst_week": float(min(wk)) if wk else float("nan"),
           "coverage_first_half": float(cov[: len(y) // 2].mean()), "coverage_second_half": float(cov[len(y) // 2:].mean())}
    if extra:
        out.update(extra)
    return out


def run(csv_path, seed: int = 0, n_repeats: int = 5, alpha: float = 0.1, train_end: str = "2025-03-01", cal_end: str = "2025-04-01", cal_rate: float = 0.2,
        protocols=("within_farm_1", "within_farm_2", "cross_farm", "cross_farm_cal_target"), kinds=("aug", "base_only"),
        half_lives=HALF_LIVES_DAYS, track_c=TRACK_C) -> dict:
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
        rng = np.random.default_rng(700_000 + s)
        for prot in protocols:
            (ftr, mtr), (fcal, mcal_), (fte, mte_) = prot_data(prot)
            Xtr, ytr = ftr["X"][mtr], ftr["y"][mtr]
            Xc, yc, tc = fcal["X"][mcal_], fcal["y"][mcal_], fcal["t"][mcal_]
            Xt, yt, tt = fte["X"][mte_], fte["y"][mte_], fte["t"][mte_]
            t0 = tt[0]
            # age of every calibration score at stream step 0, in 15-minute steps (the March score of the forecast issued at tc is known by tc + 6 h)
            cal_age0 = ((t0 - tc) / np.timedelta64(15, "m")).astype(float)
            for kind in kinds:
                fc = Forecaster(kind, s).fit(Xtr, ytr, ftr["chan"])
                mcal_mask = mcar_channel_mask(len(yc), cal_rate, rng)
                s_cal = np.abs(yc - fc.predict(Xc, mcal_mask))
                b_cal = missing_count_bucket(mcal_mask, BUCKET_CAP)
                q_static = conformal_quantile(s_cal, alpha)
                q_bucket0 = np.array([conformal_quantile(s_cal[b_cal == b], alpha) if (b_cal == b).sum() >= 30 else q_static for b in range(BUCKET_CAP + 1)])
                s90 = float(np.quantile(s_cal, 1 - alpha))
                h_sel = select_half_life(s_cal, b_cal, alpha, half_lives)
                for tname in ("mcar0.2", "mcar0.4", "board_fail"):
                    ms = _make_mask(tname, len(yt), rng)
                    pred = fc.predict(Xt, ms)
                    sc = np.abs(yt - pred)
                    b_st = missing_count_bucket(ms, BUCKET_CAP)
                    oracle = float(np.quantile(sc, 1 - alpha))
                    base = f"{prot}/{tname}/{kind}"
                    put(f"{base}/oracle", _stream_metrics(np.full(len(sc), oracle), pred, yt, ms, oracle))
                    put(f"{base}/static", _stream_metrics(np.full(len(sc), q_static), pred, yt, ms, oracle))
                    qa = aci_halfwidths(s_cal, sc, alpha)
                    put(f"{base}/aci", _stream_metrics(qa, pred, yt, ms, oracle, {"at_cap_share": float((qa >= s_cal.max() - 1e-12).mean())}))
                    for d in half_lives:
                        for bucketed, tag in ((False, "decay"), (True, "decay_bucket")):
                            out = decay_halfwidths(s_cal, cal_age0, b_cal, sc, b_st, alpha, d, bucketed)
                            put(f"{base}/{tag}_h{d:g}", _stream_metrics(out["q"], pred, yt, ms, oracle, {"capped_share": out["capped_share"], "ess": out["ess"]}))
                    out = decay_halfwidths(s_cal, cal_age0, b_cal, sc, b_st, alpha, h_sel, False)
                    put(f"{base}/decay_selected_on_march", _stream_metrics(out["q"], pred, yt, ms, oracle, {"capped_share": out["capped_share"], "ess": out["ess"], "half_life_days": h_sel}))
                    for c in track_c:
                        put(f"{base}/track_c{c:g}", _stream_metrics(tracker_halfwidths(q_static, sc, b_st, alpha, c * s90), pred, yt, ms, oracle))
                        put(f"{base}/track_bucket_c{c:g}", _stream_metrics(tracker_halfwidths(q_static, sc, b_st, alpha, c * s90, bucketed=True, q0_bucket=q_bucket0), pred, yt, ms, oracle))
    summary = {p: {kk: stats.mean_ci([v[kk] for v in vals if not np.isnan(v[kk])]) for kk in vals[0]} for p, vals in raw.items()}
    return {"protocol": {"dataset": "EcoIrrigate Kolkata (CC BY 4.0), 2 farms, 15-min", "task": f"moisture {HORIZON} steps (6 h) ahead", "channels": CHANNELS, "alpha": alpha,
                         "repeats": n_repeats, "train_end": train_end, "cal_end": cal_end, "calibration_masks": f"MCAR {cal_rate}", "label_delay_steps": HORIZON,
                         "half_lives_days": list(half_lives), "tracker_step_multipliers": list(track_c), "update_every_steps": UPDATE_EVERY,
                         "dropout": "SIMULATED (released file has interpolated, unflagged gaps)"},
            "results": summary}


__all__ = ["run", "weighted_quantile", "decay_halfwidths", "tracker_halfwidths", "select_half_life"]
