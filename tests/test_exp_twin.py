"""Mechanics of the twin experiment on a toy two-farm series: splits, ET0 persistence without look-ahead, and that every arm and stratum is reported."""
import numpy as np
import pandas as pd

from cropdss import exp_twin as E


def _toy(n_days=70, seed=0):
    rng = np.random.default_rng(seed)
    ts = pd.date_range("2025-01-05", periods=96 * n_days, freq="15min")
    hr = np.asarray(ts.hour) + np.asarray(ts.minute) / 60
    rows = []
    for farm in ("f1", "f2"):
        th = 12 + np.cumsum(rng.normal(0, 0.02, len(ts))) - 0.0002 * np.arange(len(ts))
        rows.append(pd.DataFrame({"Timestamp": ts, "Farm_ID": farm, "Volumetric_Moisture_Pct": np.clip(th, 9, 20), "Atm_Temperature_C": 24 + 6 * np.sin(2 * np.pi * (hr - 9) / 24)}))
    return pd.concat(rows, ignore_index=True)


def test_run_reports_every_arm_and_stratum(tmp_path):
    p = tmp_path / "toy.csv"
    _toy().to_csv(p, index=False)
    r = E.run(p, n_repeats=1, n_windows=20, train_end="2025-02-10", cal_end="2025-02-25", horizons_h=(6, 24), outage_h=(6,))
    cell = r["forecast"]["f1/params_from_own/24h"]
    assert {"twin", "twin_adaptive", "twin_oracle_weather", "persistence", "dry_rate"} <= set(cell)
    for m in cell.values():
        assert {"mae", "mae_dry", "static_coverage", "aci_coverage", "static_width", "n"} <= set(m)
        assert 0.0 <= m["static_coverage"] <= 1.0
    assert "f1/6h/twin" in r["outage"] and "f1/6h/interpolation_uses_future" in r["outage"]
    assert "end_coverage" not in r["outage"]["f1/6h/interpolation_uses_future"]        # no interval is claimed for the non-causal baseline
    assert set(r["diagnosis"]["f1"]) == {"train", "test"} and r["diagnosis"]["f1"]["train"]["daily_et0_mm_all_days"] > 0
    assert r["structure"]["irrigation_monotone"] and r["structure"]["evaporative_demand_monotone"]
    assert r["structure"]["mass_balance_residual_mm"] < 1e-6


def test_et_persistence_uses_only_the_previous_complete_day():
    d = _toy(n_days=6)
    f = E._prep(d[d.Farm_ID == "f1"], 22.57, "2025-01-08", "2025-01-09")
    o = np.array([96 * 3 + 10])
    et = E._et_persist(f, o, 8)
    day_before = pd.Timestamp(f["date"][o[0]]) - pd.Timedelta(days=1)
    assert np.allclose(et[0], f["daily"].loc[day_before] * f["w"][o[0] + 1 : o[0] + 9])
