"""Sensor-based irrigation decision helper: when to irrigate and how much, from a soil-moisture reading, with the uncertainty of the reading stated.

Why this exists. The twin of Paper 7 does not beat persistence, so it cannot be offered as a forecaster of when a field will dry out. What a farmer with a soil-moisture
sensor still needs is the standard FAO-56 allowable-depletion rule applied to the measured state: irrigate when the root zone has lost more than a fraction ``p`` of its readily
available water, and apply enough to bring it back to field capacity. That rule needs no forecast. This module applies it and makes two things explicit that sensor dashboards
usually hide: how uncertain the reading is, and what is assumed.

Design rules (each is tested in ``tests/test_irrigation.py``):
  * the sensor's field capacity and wilting point must be given (calibrated, or the sensor-relative estimates of ``sensor_relative_limits``, which say so);
  * the decision has three states, not two: ``irrigate_now`` only if the reading is below the trigger even at the favourable end of its uncertainty, ``check_soon`` if it could be
    below, ``ok`` otherwise; a forecast rain that covers the deficit turns ``irrigate_now`` into ``wait_for_rain``;
  * the uncertainty ``half_width_pp`` comes from the farm's own history (``halfwidth_from_history``, a split-conformal quantile of the changes persistence would have missed over the
    chosen look-ahead) or is supplied; it is never silently zero unless the caller says so;
  * every default that is a placeholder (allowable depletion 0.5, application efficiency 0.7, effective-rain fraction 0.7) is returned in ``assumptions`` so that nothing is hidden;
  * ``validated`` is always False: no farmer outcome has been measured.

Units: moisture in percentage points of volumetric water content (as the sensor reports), root-zone depth in mm; 1 pp over a depth of Z mm is Z / 100 mm of water.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .conformal import conformal_quantile

ENGINE_VERSION = "irrigation-0.1"
STATES = ("irrigate_now", "check_soon", "ok", "wait_for_rain")
DEFAULT_P = 0.5               # FAO-56 treats about half of the readily available water as a typical allowable depletion; crop-specific values differ. PLACEHOLDER.
DEFAULT_EFFICIENCY = 0.7      # fraction of applied water that reaches the root zone (method dependent). PLACEHOLDER.
DEFAULT_EFFECTIVE_RAIN = 0.7  # fraction of forecast rain that is stored in the root zone. PLACEHOLDER.


@dataclass
class IrrigationDecision:
    state: str                                      # one of STATES
    codes: list[str] = field(default_factory=list)  # stable reason codes for a translating interface
    theta: float = 0.0
    trigger: float = 0.0                            # irrigate when the reading falls below this (pp)
    field_capacity: float = 0.0
    wilting_point: float = 0.0
    deficit_pp: float = 0.0                         # field capacity minus the reading, never negative
    net_mm: float = 0.0                             # water to restore the root zone to field capacity, after the credited rain
    gross_mm: float = 0.0                           # net / application efficiency
    half_width_pp: float = 0.0
    assumptions: list[str] = field(default_factory=list)
    validated: bool = False
    engine_version: str = ENGINE_VERSION


def _check(theta: float, theta_fc: float, theta_wp: float, zr_mm: float, p: float, efficiency: float, half_width_pp: float, rain_mm: float, eff_rain: float) -> None:
    for name, v in (("theta", theta), ("theta_fc", theta_fc), ("theta_wp", theta_wp), ("zr_mm", zr_mm), ("p", p), ("efficiency", efficiency), ("half_width_pp", half_width_pp),
                    ("forecast_rain_mm", rain_mm), ("effective_rain_fraction", eff_rain)):
        if not np.isfinite(v):
            raise ValueError(f"{name} must be a finite number")
    if not (0.0 <= theta <= 100.0 and 0.0 <= theta_wp < theta_fc <= 100.0):
        raise ValueError("need 0 <= wilting point < field capacity <= 100 and 0 <= reading <= 100 (percent volumetric)")
    if zr_mm <= 0 or zr_mm > 3000:
        raise ValueError("root-zone depth must be in (0, 3000] mm")
    if not 0.0 < p < 1.0:
        raise ValueError("allowable depletion p must be in (0, 1)")
    if not 0.0 < efficiency <= 1.0 or not 0.0 <= eff_rain <= 1.0:
        raise ValueError("efficiencies must be in (0, 1] (effective rain fraction in [0, 1])")
    if half_width_pp < 0 or rain_mm < 0:
        raise ValueError("half_width_pp and forecast_rain_mm must not be negative")


def trigger_level(theta_fc: float, theta_wp: float, p: float = DEFAULT_P) -> float:
    """Reading below which the root zone has lost more than ``p`` of its readily available water: field capacity - p * (field capacity - wilting point)."""
    return float(theta_fc - p * (theta_fc - theta_wp))


def decide(theta: float, theta_fc: float, theta_wp: float, zr_mm: float, p: float | None = None, efficiency: float | None = None, half_width_pp: float = 0.0,
           forecast_rain_mm: float = 0.0, effective_rain_fraction: float | None = None) -> IrrigationDecision:
    """Apply the allowable-depletion rule to one reading. ``half_width_pp`` is the uncertainty of the reading over the look-ahead the decision must survive."""
    assumptions = []
    if p is None:
        p = DEFAULT_P
        assumptions.append("p_default")
    if efficiency is None:
        efficiency = DEFAULT_EFFICIENCY
        assumptions.append("efficiency_default")
    if effective_rain_fraction is None:
        effective_rain_fraction = DEFAULT_EFFECTIVE_RAIN
        if forecast_rain_mm > 0:
            assumptions.append("effective_rain_default")
    if half_width_pp == 0.0:
        assumptions.append("no_uncertainty_given")
    _check(theta, theta_fc, theta_wp, zr_mm, p, efficiency, half_width_pp, forecast_rain_mm, effective_rain_fraction)
    trig = trigger_level(theta_fc, theta_wp, p)
    deficit = max(theta_fc - theta, 0.0)
    gross_need = deficit * zr_mm / 100.0
    credited = forecast_rain_mm * effective_rain_fraction
    net = max(gross_need - credited, 0.0)
    codes: list[str] = []
    if theta + half_width_pp < trig:
        state = "irrigate_now"
        codes.append("below_trigger")
    elif theta - half_width_pp < trig:
        state = "check_soon"
        codes.append("near_trigger")
    else:
        state = "ok"
        codes.append("above_trigger")
    if theta > theta_fc:
        codes.append("above_field_capacity")             # wetter than the sensor's own field capacity: no irrigation, and the limits may be mis-set
    if theta < theta_wp:
        codes.append("below_wilting_point")              # drier than the sensor's own wilting point: crop stress is likely already present, or the limits are mis-set
    if state in ("irrigate_now", "check_soon") and forecast_rain_mm > 0:
        codes.append("rain_forecast_credited")
        if state == "irrigate_now" and credited >= gross_need:
            state = "wait_for_rain"
            codes.append("rain_covers_deficit")
    if state == "irrigate_now":
        net_out, gross_out = net, net / efficiency
    elif state == "wait_for_rain":
        net_out, gross_out = 0.0, 0.0
    else:
        net_out, gross_out = net, net / efficiency       # the dose that would be needed if irrigation were started now
    return IrrigationDecision(state, codes, float(theta), trig, float(theta_fc), float(theta_wp), float(deficit), float(net_out), float(gross_out), float(half_width_pp), assumptions)


def halfwidth_from_history(theta: np.ndarray, horizon_steps: int, alpha: float = 0.1, min_pairs: int = 30) -> float:
    """Split-conformal half-width of the change a persistence forecast would have missed over ``horizon_steps``: the ceil((n + 1)(1 - alpha))-th smallest of |theta[t+h] - theta[t]|
    over the history. It is the width of the interval ``reading +- half_width`` that has covered the future reading in at least 1 - alpha of the past cases, if the next days
    behave like the past (Paper 7 shows that a change of regime breaks this: check it again each month)."""
    th = np.asarray(theta, float)
    if not 0 < alpha < 1 or horizon_steps < 1:
        raise ValueError("need 0 < alpha < 1 and horizon_steps >= 1")
    d = np.abs(th[horizon_steps:] - th[:-horizon_steps])
    d = d[np.isfinite(d)]
    if len(d) < min_pairs:
        raise ValueError(f"only {len(d)} usable pairs in the history; need at least {min_pairs}")
    q = conformal_quantile(d, alpha)
    return float(q if np.isfinite(q) else d.max())


def sensor_relative_limits(theta: np.ndarray, q_lo: float = 0.02, q_hi: float = 0.98) -> dict:
    """Sensor-relative stand-ins for the wilting point and field capacity: low and high quantiles of the sensor's own history. They are NOT agronomic limits (an uncalibrated
    capacitive sensor reads on its own scale, and a history without a dry or a wet spell understates the range); use calibrated values when they exist."""
    th = np.asarray(theta, float)
    th = th[np.isfinite(th)]
    if len(th) < 200 or not 0 <= q_lo < q_hi <= 1:
        raise ValueError("need at least 200 readings and 0 <= q_lo < q_hi <= 1")
    lo, hi = float(np.quantile(th, q_lo)), float(np.quantile(th, q_hi))
    return {"theta_wp": lo, "theta_fc": hi, "calibrated": False, "note": "quantiles of the sensor's own history, not agronomic limits"}


__all__ = ["decide", "trigger_level", "halfwidth_from_history", "sensor_relative_limits", "IrrigationDecision", "STATES", "ENGINE_VERSION"]
