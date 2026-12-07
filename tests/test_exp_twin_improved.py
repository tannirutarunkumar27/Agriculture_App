"""Paper 7, improved forecaster: the features must be causal, every method is scored on identical origins, a learned median model must not lose to persistence on a series with a known
diurnal cycle (and must not 'win' on pure noise), selection must use the calibration month only, and the record must have the documented structure."""
import numpy as np
import pandas as pd

from cropdss import exp_twin_improved as I
from cropdss import twin as T
from cropdss.exp_twin import _prep
from tests.test_exp_twin_robust import _toy


def _prepared(farm="f1"):
    g = _toy()
    g = g[g["Farm_ID"] == farm].sort_values("Timestamp").reset_index(drop=True)
    return _prep(g, 22.57, "2025-02-15", "2025-03-10")


def test_dynamic_features_are_causal():
    f = _prepared()
    o = np.array([900])
    base = I.dynamic_features(f, o)
    f2 = dict(f)
    th = f["th"].copy()
    th[901:] = 99.0                                      # everything after the origin is changed
    f2["th"] = th
    assert np.allclose(I.dynamic_features(f2, o), base, equal_nan=True)
    th2 = f["th"].copy()
    th2[900] += 1.0                                      # the origin value itself does enter (a sanity check that the test can fail)
    f3 = dict(f)
    f3["th"] = th2
    assert not np.allclose(I.dynamic_features(f3, o), base, equal_nan=True)
    assert base.shape == (1, I.DYN_COLS)


def test_end_to_end_record_structure_and_identical_origins(tmp_path):
    csv = tmp_path / "toy.csv"
    _toy().to_csv(csv, index=False)
    r = I.run(csv, train_end="2025-02-15", cal_end="2025-03-10", horizons_h=(6, 24), n_boot=60)
    cell = r["cells"]["f1/6h"]
    assert set(I.REPORTED) <= set(cell["sparse"]["methods"]) and cell["selected"]["method"] in I.CANDIDATES
    cr = cell["selected"]["calibration_ratio_to_persistence"]
    assert abs(cr["persistence"] - 1.0) < 1e-12
    # the selection looks at the calibration month only: the chosen method has the lowest calibration MAE
    cm = cell["selected"]["calibration_mae"]
    assert cm[cell["selected"]["method"]] == min(cm.values())
    for tag in ("sparse", "dense"):
        for m, d in cell[tag]["methods"].items():
            assert d["mae"]["lo"] <= d["mae"]["mean"] <= d["mae"]["hi"]
            if m != "persistence":
                v = d["vs_persistence"]
                assert v["ratio_lo"] <= v["ratio"] <= v["ratio_hi"]
    assert cell["n_dense"] > cell["n_sparse"] > 10
    # a whole-day horizon: the diurnal shift cancels exactly
    assert abs(r["cells"]["f1/24h"]["sparse"]["methods"]["diurnal_shift"]["vs_persistence"]["ratio"] - 1.0) < 1e-9
    assert {"static", "aci_max_g0.02", "tracker_0.2"} <= set(r["conformal"]["f1/6h"]["sparse"]["lad_dyn"])
    assert 0.0 <= r["rolling"]["f1/6h"]["share_weeks_worse"] <= 1.0


def test_learned_median_model_uses_the_diurnal_cycle_but_not_on_pure_noise(tmp_path):
    rng = np.random.default_rng(3)
    ts = pd.date_range("2025-01-05", periods=96 * 95, freq="15min")
    hr = np.asarray(ts.hour) + np.asarray(ts.minute) / 60

    def frame(cycle):
        rows = []
        for farm in ("a", "b"):
            th = 12 + (cycle * np.sin(2 * np.pi * (hr - 9) / 24) if cycle else 0) + np.cumsum(rng.normal(0, 0.01, len(ts)))
            rows.append(pd.DataFrame({"Timestamp": ts, "Farm_ID": farm, "Volumetric_Moisture_Pct": th, "Atm_Temperature_C": 24 + 6 * np.sin(2 * np.pi * (hr - 9) / 24),
                                      "Sensor_Board_Temperature_C": 25 + 5 * np.sin(2 * np.pi * (hr - 10) / 24), "Soil_Temperature_C": 22.0 + 0 * hr, "Atm_Pressure_inHg": 30.0 + rng.normal(0, 0.02, len(ts))}))
        return pd.concat(rows, ignore_index=True)

    kw = dict(train_end="2025-02-15", cal_end="2025-03-10", horizons_h=(6,), n_boot=60)
    with_cycle = tmp_path / "c.csv"
    frame(0.6).to_csv(with_cycle, index=False)
    r = I.run(with_cycle, **kw)["cells"]["a/6h"]["sparse"]["methods"]["lad_dyn"]["vs_persistence"]
    assert r["ratio_hi"] < 1.0                           # a known cycle is found and beats persistence
    flat = tmp_path / "n.csv"
    frame(0.0).to_csv(flat, index=False)
    r0 = I.run(flat, **kw)["cells"]["a/6h"]["sparse"]["methods"]["lad_dyn"]["vs_persistence"]
    assert r0["ratio_lo"] > 0.85                         # a random walk has nothing to learn: no large false gain


def test_twin_features_have_the_expected_columns():
    f = _prepared()
    prm = T.TwinParams(lat_deg=22.57)
    filt = T.run_filter(f["th"], f["et_yest"], prm, 0.02, 0.05, 0.25, gate=4.0)
    o = np.array([600, 1200])
    x = I.twin_features(f, o, 24, filt, prm)
    assert x.shape == (2, 3) and np.isfinite(x).all()
    assert np.allclose(x[:, 2], f["th"][o] - filt["theta"][o])
