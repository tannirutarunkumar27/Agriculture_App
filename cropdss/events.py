"""Turn the sensor into the irrigation / rain record that a valid twin needs, and check the sensor itself.

Paper 7's main limit is that no rain or irrigation record exists: the sensor shows rises in moisture, but nothing says whether they were rain or irrigation, or how much water
was applied. This module closes the loop with the farmer or technician:

  1. ``detect_wetting_events`` finds the persistent rises of a moisture series (noise-robust, ``exp_twin_robust.detect_rises``) and the water they imply for a root-zone depth;
  2. ``label_template`` writes them as a table with empty ``kind`` and ``mm_applied`` columns for a person to fill in (rain / irrigation / other / none);
  3. ``labelled_log`` reads the filled table back into the ``timestamp, mm`` log that ``exp_twin_robust.run(input_log_csv=...)`` and the twin's ``input_mm`` accept.

``sensor_health`` flags the problems that make any forecast untrustworthy before it is made: a stuck sensor, readings outside the physical range, long gaps and isolated spikes.
A detected rise is a candidate, not a fact: the template is for confirmation, and an unlabelled row is never turned into an input.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .exp_twin_robust import detect_rises

KINDS = ("rain", "irrigation", "other", "none")


def detect_wetting_events(theta: np.ndarray, timestamps, zr_mm: float = 300.0, step_minutes: int = 15, thr_pp: float = 0.5) -> pd.DataFrame:
    """One row per persistent rise: timestamp, rise_pp, persists, implied_mm (= rise_pp * zr_mm / 100). ``step_minutes`` is the sampling interval; the detector's windows are in
    steps of 15 minutes, so a different interval needs the series to be resampled first."""
    if step_minutes != 15:
        raise ValueError("the detector is tuned for 15-minute data; resample the series to 15 minutes first")
    if zr_mm <= 0:
        raise ValueError("zr_mm must be positive")
    th = np.asarray(theta, float)
    ts = pd.to_datetime(pd.Series(timestamps)).reset_index(drop=True)
    if len(ts) != len(th):
        raise ValueError("theta and timestamps must have the same length")
    ev = detect_rises(th, thr_pp=thr_pp)
    out = pd.DataFrame({"timestamp": ts.iloc[ev["step"]].to_numpy(), "rise_pp": ev["rise_pp"], "persists": ev["persists"]})
    out["implied_mm"] = out["rise_pp"] * zr_mm / 100.0
    return out.reset_index(drop=True)


def label_template(events: pd.DataFrame) -> pd.DataFrame:
    """The table a person fills in: the detected rows plus empty ``kind`` (one of KINDS) and ``mm_applied`` (water actually applied or measured, mm; empty = use implied_mm)."""
    t = events.copy()
    t["kind"] = ""
    t["mm_applied"] = np.nan
    return t[["timestamp", "rise_pp", "implied_mm", "persists", "kind", "mm_applied"]]


def labelled_log(table: pd.DataFrame, farm_id: str | None = None, kinds: tuple[str, ...] = ("rain", "irrigation")) -> pd.DataFrame:
    """The ``timestamp, mm`` (and ``kind``, optional ``farm_id``) log of the rows a person labelled as water inputs. Rows with an empty or unknown kind are dropped, never guessed."""
    t = table.copy()
    t["kind"] = t["kind"].astype(str).str.strip().str.lower()
    bad = sorted(set(t["kind"]) - set(KINDS) - {"", "nan"})
    if bad:
        raise ValueError(f"unknown kind(s) {bad}; use one of {KINDS} or leave empty")
    t = t[t["kind"].isin(kinds)].copy()
    t["mm"] = t["mm_applied"].where(t["mm_applied"].notna(), t["implied_mm"]).astype(float)
    if (t["mm"] < 0).any():
        raise ValueError("mm must not be negative")
    out = t[["timestamp", "mm", "kind"]].reset_index(drop=True)
    if farm_id is not None:
        out["farm_id"] = farm_id
    return out


def sensor_health(theta: np.ndarray, timestamps, valid_range: tuple[float, float] = (0.0, 100.0), stuck_steps: int = 96, spike_pp: float = 3.0, gap_minutes: int = 60) -> dict:
    """Plain checks on a moisture series. ``stuck``: runs of at least ``stuck_steps`` identical readings (a frozen sensor or logger); ``out_of_range``: readings outside the physical
    range; ``spikes``: single readings that jump by more than ``spike_pp`` and return within two steps; ``gaps``: spacing between timestamps above ``gap_minutes``.
    ``status`` is ``ok`` or ``check_sensor``; the numbers are returned so the person can judge."""
    th = np.asarray(theta, float)
    ts = pd.to_datetime(pd.Series(timestamps)).reset_index(drop=True)
    if len(ts) != len(th):
        raise ValueError("theta and timestamps must have the same length")
    n = len(th)
    finite = np.isfinite(th)
    out_of_range = int(np.sum(finite & ((th < valid_range[0]) | (th > valid_range[1]))))
    stuck_runs, run = 0, 1
    for i in range(1, n):
        if finite[i] and finite[i - 1] and th[i] == th[i - 1]:
            run += 1
            if run == stuck_steps:
                stuck_runs += 1
        else:
            run = 1
    spikes = 0
    for i in range(1, n - 2):
        if np.isfinite(th[i - 1 : i + 3]).all() and abs(th[i] - th[i - 1]) > spike_pp and abs(th[i + 1] - th[i - 1]) <= spike_pp / 3 and abs(th[i] - th[i + 1]) > spike_pp:
            spikes += 1
    dt = ts.diff().dt.total_seconds().to_numpy() / 60.0
    gaps = int(np.nansum(dt > gap_minutes))
    longest_gap_h = float(np.nanmax(dt) / 60.0) if n > 1 and np.isfinite(dt[1:]).any() else 0.0
    missing = float(1.0 - finite.mean()) if n else 1.0
    ok = out_of_range == 0 and stuck_runs == 0 and spikes == 0 and gaps == 0 and missing < 0.05
    return {"n": int(n), "missing_share": missing, "out_of_range": out_of_range, "stuck_runs": int(stuck_runs), "spikes": int(spikes), "gaps": gaps, "longest_gap_hours": longest_gap_h,
            "status": "ok" if ok else "check_sensor"}


__all__ = ["detect_wetting_events", "label_template", "labelled_log", "sensor_health", "KINDS"]
