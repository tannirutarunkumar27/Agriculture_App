"""Prototype crop-field digital twin: a one-layer FAO-56-style root-zone water balance kept in sync with a soil-moisture sensor by an extended Kalman filter.

What this is. A *twin* here means three things together: (1) a process model of the field (``step``: evapotranspiration, drainage, water input), (2) a
state estimator that updates the model state from the sensor stream and carries it through sensor outages (``run_filter``), and (3) a what-if interface that
rolls the same model forward under a scenario such as an irrigation event (``rollout``, ``schedule_irrigation``). It is a software prototype that is
validated against a soil-moisture sensor only; it models no crop growth, yield, nutrients or pests, and nothing here has been validated against a real
field's irrigation records.

Units. Soil moisture ``theta`` is volumetric water content in percentage points (pp), as the sensor reports it. Water depths are mm. ``zr_mm`` is the
effective depth of the soil layer the sensor represents, so 1 mm of water changes ``theta`` by ``100 / zr_mm`` pp.

Equations (FAO Irrigation and Drainage Paper 56, Allen et al. 1998; the numbers of the equations are the paper's):
  Ra (eq. 21)           extraterrestrial radiation from latitude and day of year;
  ET0 (Hargreaves)      0.0023 (Tmean + 17.8) sqrt(Tmax - Tmin) Ra, Ra in mm/day (1 MJ m-2 day-1 = 0.408 mm/day);
  Ks (eq. 84)           water-stress coefficient, 1 above the readily available water and falling linearly to 0 at the wilting point;
  ETc = Kc Ks ET0       crop evapotranspiration.
Drainage of water above field capacity is a first-order decay with time constant ``tau_drain_h`` (an assumption, not a FAO-56 equation). The diurnal split of
daily ET0 over the day is a cosine over the daylight hours (an assumption).
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

GSC = 0.0820                      # solar constant, MJ m-2 min-1 (FAO-56)
MJ_TO_MM = 0.408                  # 1 MJ m-2 day-1 of radiation = 0.408 mm/day of evaporation (FAO-56)


@dataclass(frozen=True)
class TwinParams:
    zr_mm: float = 300.0          # effective depth of the sensed layer (mm); not separately identifiable from kc with moisture data only
    kc: float = 0.8               # lumped crop coefficient (includes any sensor-scale error)
    theta_wp: float = 9.0         # wilting point, pp
    theta_fc: float = 16.0        # field capacity, pp
    theta_sat: float = 22.0       # saturation, pp
    p: float = 0.5                # fraction of total available water that can be used before stress
    tau_drain_h: float = 24.0     # drainage time constant for water above field capacity (h)
    k_loss_per_h: float = 0.0     # first-order loss of water above the wilting point to redistribution below the sensed layer (1/h); 0 = pure FAO-56 balance
    lat_deg: float = 22.57        # Kolkata


# ----------------------------------------------------------------------------------------------------------------- atmosphere
def _decl(doy):
    return 0.409 * np.sin(2 * np.pi * np.asarray(doy, float) / 365.0 - 1.39)


def sunset_hour_angle(doy, lat_deg: float):
    phi, d = np.deg2rad(lat_deg), _decl(doy)
    return np.arccos(np.clip(-np.tan(phi) * np.tan(d), -1.0, 1.0))


def extraterrestrial_radiation(doy, lat_deg: float):
    """FAO-56 eq. 21, MJ m-2 day-1."""
    phi, d = np.deg2rad(lat_deg), _decl(doy)
    dr = 1.0 + 0.033 * np.cos(2 * np.pi * np.asarray(doy, float) / 365.0)
    ws = sunset_hour_angle(doy, lat_deg)
    return (24 * 60 / np.pi) * GSC * dr * (ws * np.sin(phi) * np.sin(d) + np.cos(phi) * np.cos(d) * np.sin(ws))


def hargreaves_et0(tmin, tmax, doy, lat_deg: float):
    """Daily reference evapotranspiration (mm/day), Hargreaves-Samani; needs only air temperature."""
    tmin, tmax = np.asarray(tmin, float), np.asarray(tmax, float)
    tmean = (tmin + tmax) / 2.0
    return np.maximum(0.0, 0.0023 * (tmean + 17.8) * np.sqrt(np.maximum(tmax - tmin, 0.0)) * MJ_TO_MM * extraterrestrial_radiation(doy, lat_deg))


def daily_et0(ts, temp, lat_deg: float) -> pd.Series:
    """Daily ET0 (mm/day) per calendar date from the day's min and max air temperature."""
    ts = pd.to_datetime(pd.Series(ts).reset_index(drop=True))
    df = pd.DataFrame({"date": ts.dt.normalize(), "t": np.asarray(temp, float)})
    daily = df.groupby("date")["t"].agg(["min", "max"])
    return pd.Series(hargreaves_et0(daily["min"], daily["max"], daily.index.dayofyear.to_numpy(), lat_deg), index=daily.index)


def diurnal_weights(ts, lat_deg: float, dt_h: float = 0.25) -> np.ndarray:
    """Share of a day's ET0 that falls in each time step: a cosine over the daylight hours around 12:00 local time, summing to 1 over a full day."""
    ts = pd.to_datetime(pd.Series(ts).reset_index(drop=True))
    hour = (ts.dt.hour + ts.dt.minute / 60.0).to_numpy()
    n_day = 24.0 * sunset_hour_angle(ts.dt.dayofyear.to_numpy(), lat_deg) / np.pi          # daylight hours
    raw = np.where(np.abs(hour - 12.0) < n_day / 2.0, np.cos(np.pi * (hour - 12.0) / np.maximum(n_day, 1e-6)), 0.0)
    grid = np.arange(0.0, 24.0, dt_h)
    norm = np.array([np.where(np.abs(grid - 12.0) < nd / 2.0, np.cos(np.pi * (grid - 12.0) / max(nd, 1e-6)), 0.0).sum() for nd in n_day])
    return raw / np.maximum(norm, 1e-9)


def et0_steps(ts: pd.Series, temp, lat_deg: float, dt_h: float = 0.25, mode: str = "observed") -> np.ndarray:
    """ET0 per time step (mm) from an air-temperature series.

    ``observed``: the day's own min and max temperature (uses the whole day, so it is look-ahead for a forecast made earlier that day).
    ``yesterday``: the previous calendar day's ET0 (the first day uses its own); no look-ahead within the day. The daily total is spread over the daylight hours."""
    ts = pd.to_datetime(pd.Series(ts).reset_index(drop=True))
    et_day = daily_et0(ts, temp, lat_deg)
    if mode == "yesterday":
        et_day = et_day.shift(1).fillna(et_day.iloc[0])
    elif mode != "observed":
        raise ValueError("mode must be 'observed' or 'yesterday'")
    return et_day.reindex(ts.dt.normalize()).to_numpy() * diurnal_weights(ts, lat_deg, dt_h)


# ----------------------------------------------------------------------------------------------------------------- Penman-Monteith (FAO-56 eq. 6)
def saturation_vapour_pressure(t):
    """FAO-56 eq. 11, kPa, air temperature in degrees C."""
    t = np.asarray(t, float)
    return 0.6108 * np.exp(17.27 * t / (t + 237.3))


def penman_monteith_et0(tmin, tmax, doy, lat_deg: float, rs_mj, u2_ms, rh_mean=None, ea_kpa=None, elev_m: float = 6.0, albedo: float = 0.23):
    """Daily FAO-56 Penman-Monteith reference evapotranspiration (mm/day, eq. 6) with G = 0.

    Inputs: daily min/max air temperature (C), day of year, latitude, incoming shortwave radiation ``rs_mj`` (MJ m-2 day-1), wind speed at 2 m ``u2_ms`` (m/s), and either the actual
    vapour pressure ``ea_kpa`` or the mean relative humidity ``rh_mean`` (%; eq. 19 variant, ea = RHmean/100 * es). Net radiation follows eqs. 37-39 and 21-23 (clear-sky radiation
    from Ra and elevation, cloudiness from Rs/Rso). A reference grass surface, so no crop coefficient is applied here."""
    tmin, tmax = np.asarray(tmin, float), np.asarray(tmax, float)
    tmean = (tmin + tmax) / 2.0
    es = (saturation_vapour_pressure(tmax) + saturation_vapour_pressure(tmin)) / 2.0
    if ea_kpa is None:
        if rh_mean is None:
            raise ValueError("give ea_kpa or rh_mean")
        ea = np.asarray(rh_mean, float) / 100.0 * es
    else:
        ea = np.asarray(ea_kpa, float)
    ra = extraterrestrial_radiation(doy, lat_deg)
    rso = (0.75 + 2e-5 * elev_m) * ra
    rs = np.asarray(rs_mj, float)
    rns = (1.0 - albedo) * rs
    rnl = 4.903e-9 * (((tmax + 273.16) ** 4 + (tmin + 273.16) ** 4) / 2.0) * (0.34 - 0.14 * np.sqrt(np.clip(ea, 0.0, None))) * (1.35 * np.clip(rs / np.maximum(rso, 1e-9), 0.3, 1.0) - 0.35)
    rn = rns - rnl
    pressure = 101.3 * ((293.0 - 0.0065 * elev_m) / 293.0) ** 5.26
    gamma = 0.000665 * pressure
    delta = 4098.0 * saturation_vapour_pressure(tmean) / (tmean + 237.3) ** 2
    u2 = np.asarray(u2_ms, float)
    et0 = (0.408 * delta * rn + gamma * 900.0 / (tmean + 273.0) * u2 * (es - ea)) / (delta + gamma * (1.0 + 0.34 * u2))
    return np.maximum(0.0, et0)


# ----------------------------------------------------------------------------------------------------------------- process model
def stress_coefficient(theta, prm: TwinParams):
    """FAO-56 eq. 84 in moisture units: 1 while the depletion is within the readily available water, then linear to 0 at the wilting point."""
    theta = np.asarray(theta, float)
    taw = prm.theta_fc - prm.theta_wp
    raw = prm.p * taw
    dep = np.clip(prm.theta_fc - theta, 0.0, None)
    return np.where(dep <= raw, 1.0, np.clip((taw - dep) / max(taw - raw, 1e-9), 0.0, 1.0))


def step(theta, et0_mm, input_mm, prm: TwinParams, dt_h: float = 0.25, kc=None):
    """One time step of the water balance: ``theta`` (pp) after crop evapotranspiration, water input (rain + irrigation, mm) and drainage. Vectorised."""
    theta = np.asarray(theta, float)
    etc = (prm.kc if kc is None else np.asarray(kc, float)) * stress_coefficient(theta, prm) * np.asarray(et0_mm, float)             # mm
    th = theta - etc * 100.0 / prm.zr_mm + np.asarray(input_mm, float) * 100.0 / prm.zr_mm
    th = th - prm.k_loss_per_h * dt_h * np.clip(th - prm.theta_wp, 0.0, None)              # redistribution below the sensed layer (0 in the pure FAO-56 balance)
    th = np.clip(th, 0.5 * prm.theta_wp, prm.theta_sat)                                    # air-dry floor; saturation excess is lost as runoff
    excess = np.clip(th - prm.theta_fc, 0.0, None)
    return th - excess * (1.0 - np.exp(-dt_h / prm.tau_drain_h))


def rollout(theta0, et0_future, prm: TwinParams, dt_h: float = 0.25, inputs=None, kc=None) -> np.ndarray:
    """Roll the model forward from initial states ``theta0`` (n,) over ``et0_future`` (n, H) mm per step (optionally with ``inputs`` (n, H) mm). Returns (n, H) states."""
    et0_future = np.atleast_2d(np.asarray(et0_future, float))
    n, h = et0_future.shape
    th = np.broadcast_to(np.asarray(theta0, float), (n,)).copy()
    inp = np.zeros_like(et0_future) if inputs is None else np.atleast_2d(np.asarray(inputs, float))
    out = np.empty((n, h))
    for k in range(h):
        th = step(th, et0_future[:, k], inp[:, k], prm, dt_h, kc)
        out[:, k] = th
    return out


# ----------------------------------------------------------------------------------------------------------------- state estimation
def run_filter(theta_obs, et0_mm, prm: TwinParams, q: float, r: float, dt_h: float = 0.25, gate: float = 4.0, theta_init: float | None = None, q_kc: float = 0.0, input_mm=None) -> dict:
    """Causal extended Kalman filter. State: soil moisture (pp) and, if ``q_kc > 0``, the crop coefficient (a random walk with variance ``q_kc`` per step), so the twin can
    re-calibrate its own evaporative demand from the sensor stream (joint state-and-parameter estimation). ``theta_obs`` has NaN where the sensor is out. ``q``/``r``: process and
    measurement variance (pp^2 per step). A reading more than ``gate`` predicted standard deviations away is treated as an unmodelled water input (rain or irrigation) or a sensor
    jump: the moisture state is reset to the reading (the coefficient is kept) and the step is flagged in ``event``. During an outage both states are only propagated and their
    variances grow. ``input_mm`` (optional, one value per step) is a recorded or reconstructed water input (rain + irrigation, mm) that the process model applies at that step;
    omitted, the twin is told of no water input at all (the setting of the main experiment)."""
    y = np.asarray(theta_obs, float)
    n = len(y)
    inp = np.zeros(n) if input_mm is None else np.nan_to_num(np.asarray(input_mm, float))
    x, kcs, pvar, event = np.empty(n), np.empty(n), np.empty(n), np.zeros(n, bool)
    first = np.flatnonzero(np.isfinite(y))
    th = float(theta_init if theta_init is not None else (y[first[0]] if len(first) else prm.theta_fc))
    kc = float(prm.kc)
    adapt = q_kc > 0.0
    P = np.array([[r, 0.0], [0.0, 10.0 * q_kc if adapt else 0.0]])
    eps = 1e-4
    for t in range(n):
        xp = float(step(th, et0_mm[t], inp[t], prm, dt_h, kc))
        f_th = (float(step(th + eps, et0_mm[t], inp[t], prm, dt_h, kc)) - xp) / eps
        f_kc = (float(step(th, et0_mm[t], inp[t], prm, dt_h, kc + eps)) - xp) / eps if adapt else 0.0
        F = np.array([[f_th, f_kc], [0.0, 1.0]])
        Pp = F @ P @ F.T + np.array([[q, 0.0], [0.0, q_kc]])
        if np.isfinite(y[t]):
            s = Pp[0, 0] + r
            innov = y[t] - xp
            if abs(innov) > gate * np.sqrt(s):
                th, event[t] = y[t], True
                P = np.array([[r, 0.0], [0.0, Pp[1, 1]]])
            else:
                K = Pp[:, 0] / s
                th, kc = xp + K[0] * innov, float(np.clip(kc + K[1] * innov, 0.02, 3.0)) if adapt else kc
                P = (np.eye(2) - np.outer(K, [1.0, 0.0])) @ Pp
        else:
            th, P = xp, Pp
        x[t], kcs[t], pvar[t] = th, kc, P[0, 0]
    return {"theta": x, "kc": kcs, "var": pvar, "event": event}


# ----------------------------------------------------------------------------------------------------------------- calibration
def noise_scales(theta_obs) -> tuple[float, float]:
    """(q, r) in pp^2 per step from the robust spread of one-step differences: half of the difference variance is attributed to sensor noise, half to the process."""
    d = np.diff(np.asarray(theta_obs, float))
    d = d[np.isfinite(d)]
    sig = 1.4826 * np.median(np.abs(d - np.median(d)))
    return float(0.25 * sig**2 + 1e-6), float(0.25 * sig**2 + 1e-6)


def dry_windows(theta, horizon_steps: int, stride: int = 24, rise_pp: float = 0.3) -> np.ndarray:
    """Start indices of windows of ``horizon_steps`` in which the observed moisture never rises more than ``rise_pp`` above its start (no rain or irrigation event)."""
    th = np.asarray(theta, float)
    starts = np.arange(0, len(th) - horizon_steps, stride)
    ok = [s for s in starts if np.isfinite(th[s : s + horizon_steps + 1]).all() and (th[s + 1 : s + horizon_steps + 1] - th[s]).max() <= rise_pp]
    return np.asarray(ok, int)


def fit_params(theta, et0_mm, prm0: TwinParams, dt_h: float = 0.25, horizon_h: float = 24.0) -> TwinParams:
    """Set ``theta_wp``, ``theta_fc``, ``theta_sat`` from quantiles of the training moisture (2 %, 90 %, 99.9 %), then fit ``kc`` and ``tau_drain_h`` by minimising the
    squared error of 24-h open-loop forecasts from the observed state on training windows without a water-input event. ``zr_mm`` stays at its nominal value
    because with moisture data alone only kc / zr is identifiable in the unstressed regime."""
    from scipy.optimize import minimize

    th = np.asarray(theta, float)
    ok = th[np.isfinite(th)]
    base = replace(prm0, theta_wp=float(np.quantile(ok, 0.02)), theta_fc=float(np.quantile(ok, 0.90)), theta_sat=float(np.quantile(ok, 0.999)) + 2.0)
    h = int(round(horizon_h / dt_h))
    starts = dry_windows(th, h)
    if len(starts) < 5:
        return base
    idx = starts[:, None] + 1 + np.arange(h)[None, :]
    et = np.asarray(et0_mm, float)[idx]
    y0, yt = th[starts], th[idx]

    def loss(v):
        prm = replace(base, kc=float(np.clip(v[0], 0.05, 3.0)), tau_drain_h=float(np.clip(v[1], 1.0, 200.0)))
        return float(np.mean((rollout(y0, et, prm, dt_h) - yt) ** 2))

    best = min((minimize(loss, [k0, base.tau_drain_h], method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-8, "maxiter": 200}) for k0 in (0.3, 0.8, 1.4)), key=lambda r: r.fun)
    return replace(base, kc=float(np.clip(best.x[0], 0.05, 3.0)), tau_drain_h=float(np.clip(best.x[1], 1.0, 200.0)))


# ----------------------------------------------------------------------------------------------------------------- what-if
def schedule_irrigation(theta0: float, et0_future, prm: TwinParams, dt_h: float = 0.25, target_pp: float | None = None, dose_mm: float = 20.0) -> list[tuple[int, float]]:
    """Greedy irrigation plan on the twin: whenever the forecast moisture would fall below the stress threshold (field capacity minus the readily available
    water, or ``target_pp``), apply ``dose_mm`` at that step. Returns a list of (step index, mm). A scenario tool, not a validated agronomic recommendation."""
    thr = target_pp if target_pp is not None else prm.theta_fc - prm.p * (prm.theta_fc - prm.theta_wp)
    et = np.asarray(et0_future, float)
    th, plan = float(theta0), []
    for t in range(len(et)):
        nxt = float(step(th, et[t], 0.0, prm, dt_h))
        if nxt < thr:
            plan.append((t, dose_mm))
            nxt = float(step(th, et[t], dose_mm, prm, dt_h))
        th = nxt
    return plan


__all__ = ["TwinParams", "hargreaves_et0", "penman_monteith_et0", "saturation_vapour_pressure", "extraterrestrial_radiation", "daily_et0", "diurnal_weights", "et0_steps", "stress_coefficient", "step", "rollout", "run_filter", "noise_scales", "fit_params", "dry_windows", "schedule_irrigation"]
