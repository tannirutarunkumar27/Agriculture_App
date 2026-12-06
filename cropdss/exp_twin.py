"""Paper 7: a prototype digital twin of a field's soil moisture, evaluated on the EcoIrrigate sensor data (Kolkata, 2 farms, 15-min, 2025-01-05 to 2025-04-25).

The twin (``cropdss.twin``) is a one-layer FAO-56 water balance kept in sync with the sensor by an extended Kalman filter; its parameters (crop coefficient, drainage
time constant, moisture thresholds) are fitted on January-February dry-down windows only. Three questions, each with a baseline that uses no process model:

A. Forecast: from the causal filtered state at an origin, how well does the twin predict moisture 6, 24 and 72 h later, against persistence and a constant dry-down rate
   (fitted on the same training windows)? Future ET0 is the last complete day's ET0 (no look-ahead); ``oracle`` uses the observed future temperatures (an upper bound on what a
   better weather forecast could give). Conformal intervals (split, calibrated on March; adaptive, ACI, along the April stream) give the coverage a user could rely on.
B. Outage nowcast: if the soil sensor is out for L hours, how well does the twin fill the gap (causal state before the outage, observed air temperature during it) against
   last-observation-carried-forward, the constant dry-down rate and linear interpolation between the readings before and after the outage (which uses the post-outage reading and is
   therefore not causal)? Outage windows are SIMULATED by masking real readings, so the truth is known.
C. Structural checks: mass balance, monotonicity in irrigation and in evaporative demand, and how often the filter flags a water input.

Honest scope: soil moisture only (no crop growth, yield, water use or profit), two farms in one city, one season, no irrigation or rain records, so the twin cannot be validated on what-if
irrigation effects; the weather channel is an interpolated hourly airport report, not an on-site station. Strata marked ``dry`` are defined by hindsight (no observed rise in the window) and are
reported next to the unstratified numbers, never instead of them.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import stats, twin
from .conformal import conformal_quantile
from .exp_sensor_conformal import aci_halfwidths

DT_H = 0.25
RISE_PP = 0.5                # a rise of more than this within a window counts as a water-input event (hindsight stratum)


def _prep(df: pd.DataFrame, lat: float, train_end: str, cal_end: str) -> dict:
    df = df.sort_values("Timestamp").reset_index(drop=True)
    ts = pd.to_datetime(df["Timestamp"])
    th = df["Volumetric_Moisture_Pct"].to_numpy(float)
    temp = df["Atm_Temperature_C"].to_numpy(float)
    daily = twin.daily_et0(ts, temp, lat)
    return {"ts": ts, "th": th, "temp": temp, "daily": daily, "w": twin.diurnal_weights(ts, lat, DT_H), "et_obs": twin.et0_steps(ts, temp, lat, DT_H, "observed"),
            "et_yest": twin.et0_steps(ts, temp, lat, DT_H, "yesterday"), "date": ts.dt.normalize().to_numpy(),
            "train": (ts < pd.Timestamp(train_end)).to_numpy(), "cal": ((ts >= pd.Timestamp(train_end)) & (ts < pd.Timestamp(cal_end))).to_numpy(), "test": (ts >= pd.Timestamp(cal_end)).to_numpy()}


def _et_persist(f: dict, origins: np.ndarray, h: int) -> np.ndarray:
    """ET0 for steps o+1..o+h using the last COMPLETE day's ET0 before the origin and the step weights of the target steps. NaN if that day is unavailable."""
    last = pd.to_datetime(f["date"][origins]) - pd.Timedelta(days=1)
    d = f["daily"].reindex(last).to_numpy()
    idx = origins[:, None] + 1 + np.arange(h)[None, :]
    return d[:, None] * f["w"][idx]


def _block_ci(x: np.ndarray, block: int = 16, n_boot: int = 1000, seed: int = 0) -> dict:
    """Mean and 95 % moving-block-bootstrap interval of a serially dependent series (block in origins)."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 2:
        return {"mean": float(x.mean()) if n else float("nan"), "lo": float("nan"), "hi": float("nan"), "n": n}
    g = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    starts = g.integers(0, max(n - block + 1, 1), size=(n_boot, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n_boot, -1)[:, :n]
    m = x[idx].mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.quantile(m, 0.025)), "hi": float(np.quantile(m, 0.975)), "n": n}


def _diagnosis(f: dict) -> dict:
    """What drives the sensed layer's moisture: per period, the dry-down of event-free 24-h windows, the evaporative demand over them, and the water inputs the sensor sees
    (positive increments), so the twin's failure can be traced to the data and not argued."""
    th = f["th"]
    h = 96
    out: dict = {}
    for name in ("train", "test"):
        m = f[name]
        idx = np.flatnonzero(m)
        st_all = twin.dry_windows(th, h, stride=12)
        st = st_all[m[st_all] & m[np.minimum(st_all + h, len(th) - 1)]]
        d = np.diff(th[idx])
        d = d[np.isfinite(d)]
        days = max(len(idx) / 96.0, 1e-9)
        out[name] = {"n_dry_windows": int(len(st)), "dry_window_change_pp_per_day": float(np.mean(th[st + h] - th[st])) if len(st) else float("nan"),
                     "daily_et0_mm_all_days": float(np.nansum(f["et_obs"][idx]) / days),
                     "daily_et0_mm_in_dry_windows": float(np.mean([np.nansum(f["et_obs"][s + 1 : s + h + 1]) for s in st])) if len(st) else float("nan"),
                     "positive_increments_pp_per_day": float(d[d > 0].sum() / days), "mean_moisture_pp": float(np.nanmean(th[idx]))}
    return out


def _fit_for(f: dict, lat: float) -> tuple[twin.TwinParams, float, float, float]:
    prm = twin.fit_params(f["th"][f["train"]], f["et_obs"][f["train"]], twin.TwinParams(lat_deg=lat), DT_H)
    q, r = twin.noise_scales(f["th"][f["train"]])
    h = int(round(24 / DT_H))
    st = twin.dry_windows(f["th"][f["train"]], h)
    slope = float(np.mean((f["th"][f["train"]][st + h] - f["th"][f["train"]][st]) / h)) if len(st) else 0.0     # constant dry-down rate, pp per step
    return prm, q, r, slope


def _forecast(f: dict, filt: dict, filt_ad: dict, prm: twin.TwinParams, slope: float, h_steps: int, split: str, stride: int) -> dict:
    n = len(f["th"])
    o = np.flatnonzero(f[split])
    o = o[(o >= 96) & (o + h_steps < n) & (o % stride == 0)]
    y0, yt = f["th"][o], f["th"][o + h_steps]
    ok = np.isfinite(y0) & np.isfinite(yt)
    et_fc = _et_persist(f, o, h_steps)
    ok &= np.isfinite(et_fc).all(axis=1)
    o, y0, yt, et_fc = o[ok], y0[ok], yt[ok], et_fc[ok]
    idx = o[:, None] + 1 + np.arange(h_steps)[None, :]
    fut = f["th"][idx]
    return {"o": o, "y": yt, "event": (fut.max(axis=1) - y0) > RISE_PP,
            "pred": {"twin": twin.rollout(filt["theta"][o], et_fc, prm, DT_H)[:, -1], "twin_adaptive": twin.rollout(filt_ad["theta"][o], et_fc, prm, DT_H, kc=filt_ad["kc"][o])[:, -1],
                     "twin_oracle_weather": twin.rollout(filt["theta"][o], f["et_obs"][idx], prm, DT_H)[:, -1],
                     "persistence": y0, "dry_rate": y0 + slope * h_steps}}


Q_KC_GRID = (0.0, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5)


def _select_qkc(f: dict, prm: twin.TwinParams, q: float, r: float, slope: float, gate: float, stride: int, h_steps: int = 96) -> tuple[float, dict]:
    """Choose the random-walk variance of the crop coefficient on the CALIBRATION period (March) by 24-h forecast error; the test period is never used."""
    best, best_filt, best_err = 0.0, None, np.inf
    for qk in Q_KC_GRID:
        fl = twin.run_filter(f["th"], f["et_yest"], prm, q, r, DT_H, gate=gate, q_kc=qk)
        c = _forecast(f, fl, fl, prm, slope, h_steps, "cal", stride)
        e = float(np.mean(np.abs(c["y"] - c["pred"]["twin_adaptive"])))
        if e < best_err:
            best, best_filt, best_err = qk, fl, e
    return best, best_filt


def _interval_metrics(cal: dict, tst: dict, alpha: float, h_steps: int, stride: int, gamma: float) -> dict:
    out: dict = {}
    for m in tst["pred"]:
        sc_cal = np.abs(cal["y"] - cal["pred"][m])
        err = np.abs(tst["y"] - tst["pred"][m])
        q = conformal_quantile(sc_cal, alpha)
        cov = err <= q
        a = aci_halfwidths(sc_cal, err, alpha, gamma=gamma, delay=max(1, int(np.ceil(h_steps / stride))))
        covb = err <= a
        out[m] = {"mae": _block_ci(err), "mae_dry": _block_ci(err[~tst["event"]]), "mae_event": _block_ci(err[tst["event"]]), "bias": float(np.mean(tst["pred"][m] - tst["y"])),
                  "static_coverage": float(cov.mean()), "static_width": float(2 * q), "aci_coverage": float(covb.mean()), "aci_width": float(2 * a.mean()), "n": int(len(err)),
                  "n_event": int(tst["event"].sum())}
    return out


def _outage(f: dict, filt: dict, filt_ad: dict, prm: twin.TwinParams, slope: float, length_steps: int, split: str, n_windows: int, rng) -> dict:
    n = len(f["th"])
    cand = np.flatnonzero(f[split])
    cand = cand[(cand >= 96) & (cand + length_steps + 1 < n)]
    s = rng.choice(cand, size=min(n_windows, len(cand)), replace=False)
    idx = s[:, None] + np.arange(length_steps)[None, :]
    truth = f["th"][idx]
    ok = np.isfinite(truth).all(axis=1) & np.isfinite(f["th"][s - 1]) & np.isfinite(f["th"][s + length_steps])
    s, idx, truth = s[ok], idx[ok], truth[ok]
    pre, post = f["th"][s - 1], f["th"][s + length_steps]
    k = np.arange(1, length_steps + 1)[None, :]
    pred = {"twin": twin.rollout(filt["theta"][s - 1], f["et_obs"][idx], prm, DT_H), "twin_adaptive": twin.rollout(filt_ad["theta"][s - 1], f["et_obs"][idx], prm, DT_H, kc=filt_ad["kc"][s - 1]), "locf": np.repeat(pre[:, None], length_steps, axis=1), "dry_rate": pre[:, None] + slope * k,
            "interpolation_uses_future": pre[:, None] + (post - pre)[:, None] * k / (length_steps + 1)}
    event = (truth.max(axis=1) - pre) > RISE_PP
    return {"truth": truth, "pred": pred, "event": event}


def run(csv_path, seed: int = 0, n_repeats: int = 5, alpha: float = 0.1, train_end: str = "2025-03-01", cal_end: str = "2025-04-01", horizons_h=(6, 24, 72), outage_h=(6, 24, 72),
        n_windows: int = 150, stride_steps: int = 24, lat_deg: float = 22.57, aci_gamma: float = 0.02, theta_noise_gate: float = 4.0) -> dict:
    raw = pd.read_csv(csv_path, parse_dates=["Timestamp"])
    farms = sorted(raw["Farm_ID"].unique())
    F = {fm: _prep(raw[raw["Farm_ID"] == fm], lat_deg, train_end, cal_end) for fm in farms}
    P = {fm: _fit_for(F[fm], lat_deg) for fm in farms}
    out: dict = {"params": {fm: {"kc": P[fm][0].kc, "tau_drain_h": P[fm][0].tau_drain_h, "theta_wp": P[fm][0].theta_wp, "theta_fc": P[fm][0].theta_fc, "theta_sat": P[fm][0].theta_sat,
                                 "zr_mm": P[fm][0].zr_mm, "q": P[fm][1], "r": P[fm][2], "dry_rate_pp_per_h": P[fm][3] / DT_H} for fm in farms},
                 "diagnosis": {fm: _diagnosis(F[fm]) for fm in farms}, "forecast": {}, "outage": {}, "structure": {}}
    for tgt in farms:
        f = F[tgt]
        for src in farms:
            prm, q, r, slope = P[src]
            filt = twin.run_filter(f["th"], f["et_yest"], prm, q, r, DT_H, gate=theta_noise_gate)
            qk, filt_ad = _select_qkc(f, prm, q, r, slope, theta_noise_gate, stride_steps)
            out.setdefault("q_kc_selected", {})[f"{tgt}/params_from_{'own' if src == tgt else 'other'}"] = qk
            for hh in horizons_h:
                hs = int(round(hh / DT_H))
                cal = _forecast(f, filt, filt_ad, prm, slope, hs, "cal", stride_steps)
                tst = _forecast(f, filt, filt_ad, prm, slope, hs, "test", stride_steps)
                out["forecast"][f"{tgt}/params_from_{'own' if src == tgt else 'other'}/{hh}h"] = _interval_metrics(cal, tst, alpha, hs, stride_steps, aci_gamma)
    raw_b: dict = {}
    for rep in range(n_repeats):
        rng = np.random.default_rng(970_000 + seed + rep)
        for tgt in farms:
            f = F[tgt]
            prm, q, r, slope = P[tgt]
            filt = twin.run_filter(f["th"], f["et_yest"], prm, q, r, DT_H, gate=theta_noise_gate)
            _, filt_ad = _select_qkc(f, prm, q, r, slope, theta_noise_gate, stride_steps)
            for hh in outage_h:
                ls = int(round(hh / DT_H))
                cal = _outage(f, filt, filt_ad, prm, slope, ls, "cal", n_windows, rng)
                tst = _outage(f, filt, filt_ad, prm, slope, ls, "test", n_windows, rng)
                for m in cal["pred"]:
                    e_blk = np.abs(tst["pred"][m] - tst["truth"])
                    cell = raw_b.setdefault(f"{tgt}/{hh}h/{m}", {})
                    cell.setdefault("mae_block", []).append(float(e_blk.mean()))
                    cell.setdefault("mae_block_dry", []).append(float(e_blk[~tst["event"]].mean()) if (~tst["event"]).any() else float("nan"))
                    cell.setdefault("mae_end", []).append(float(e_blk[:, -1].mean()))
                    cell.setdefault("event_share", []).append(float(tst["event"].mean()))
                    if m != "interpolation_uses_future":              # an interval for a non-causal baseline would be misleading
                        qh = conformal_quantile(np.abs(cal["pred"][m][:, -1] - cal["truth"][:, -1]), alpha)
                        cell.setdefault("end_coverage", []).append(float((e_blk[:, -1] <= qh).mean()))
                        cell.setdefault("end_width", []).append(float(2 * qh))
    out["outage"] = {k: {met: stats.mean_ci([v for v in vals if np.isfinite(v)]) for met, vals in cell.items()} for k, cell in raw_b.items()}
    # C. structural checks on the fitted twin
    prm = P[farms[0]][0]
    et = np.full((1, 96), 4.5 / 96.0 * 2.0)
    base = twin.rollout(np.array([prm.theta_fc]), et, prm, DT_H)[0]
    no_drain = twin.TwinParams(**{**prm.__dict__, "tau_drain_h": 1e12, "theta_sat": 100.0, "p": 1.0})
    th0 = no_drain.theta_fc - 1.0
    r0 = twin.rollout(np.array([th0]), np.full((1, 96), 0.01), no_drain, DT_H)[0]
    doses = [0.0, 5.0, 10.0, 20.0, 40.0]
    wet = [float(twin.rollout(np.array([prm.theta_wp + 1.0]), et, prm, DT_H, inputs=np.where(np.arange(96)[None, :] == 0, d, 0.0))[0, 0]) for d in doses]
    hot = [float(twin.rollout(np.array([prm.theta_fc]), et * m, prm, DT_H)[0, -1]) for m in (0.5, 1.0, 1.5, 2.0)]
    ev = {fm: float(twin.run_filter(F[fm]["th"], F[fm]["et_yest"], P[fm][0], P[fm][1], P[fm][2], DT_H, gate=theta_noise_gate)["event"].mean()) for fm in farms}
    out["structure"] = {"mass_balance_residual_mm": float(abs((th0 - r0[-1]) * no_drain.zr_mm / 100.0 - 96 * 0.01 * no_drain.kc)), "irrigation_response_pp": wet,
                        "irrigation_monotone": bool(np.all(np.diff(wet) >= -1e-12) and wet[-1] > wet[0]), "end_theta_by_et_multiplier": hot, "evaporative_demand_monotone": bool(np.all(np.diff(hot) <= 1e-12)),
                        "theta_one_day_dry_from_fc": float(base[-1]), "flagged_event_share": ev}
    out["protocol"] = {"data": "EcoIrrigate Kolkata, 2 farms, 15-min", "train_end": train_end, "cal_end": cal_end, "horizons_h": list(horizons_h), "outage_h": list(outage_h), "alpha": alpha,
                       "repeats": n_repeats, "n_windows": n_windows, "origin_stride_steps": stride_steps, "rise_pp_event": RISE_PP, "lat_deg": lat_deg,
                       "caveat": "soil moisture only; two farms, one season; outages are simulated by masking real readings; no irrigation or rain records"}
    return out


__all__ = ["run"]
