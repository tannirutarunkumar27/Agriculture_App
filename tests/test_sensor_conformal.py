"""Mechanics of the real-sensor conformal experiment: masks, split leakage, base forecast, adaptive conformal."""
import numpy as np
import pandas as pd

from cropdss import exp_sensor_conformal as e


def _toy(n=400, seed=0):
    rng = np.random.default_rng(seed)
    ts = pd.date_range("2025-01-05", periods=n, freq="15min")
    vwc = 12 + np.cumsum(rng.normal(0, 0.05, n))
    d = pd.DataFrame({"Timestamp": ts, "Farm_ID": "f"})
    for c in e.CHANNELS:
        d[c] = rng.normal(size=n)
    d["Volumetric_Moisture_Pct"] = vwc
    d["Raw_Capacitive_ADC"] = 900 - 10 * vwc + rng.normal(0, 1, n)
    return d


def test_apply_mask_hits_only_masked_channel_columns():
    f = e.build_farm(_toy())
    m = np.zeros((len(f["y"]), len(e.CHANNELS)), bool)
    m[0, 0] = True                                           # moisture channel of row 0: current value AND its lags go missing together
    Z = e.apply_mask(f["X"], f["chan"], m)
    vwc_cols = np.flatnonzero(f["chan"] == 0)
    assert np.isnan(Z[0, vwc_cols]).all() and not np.isnan(Z[1, vwc_cols]).any()
    assert not np.isnan(Z[0, np.flatnonzero(f["chan"] != 0)]).any()
    assert np.isnan(f["X"]).sum() == 0                       # the original is not modified


def test_targets_never_cross_split_and_equal_future_moisture():
    d = _toy()
    f = e.build_farm(d)
    train, cal, test = e.split_masks(f, "2025-01-07", "2025-01-08")
    assert (f["t_target"][train] < np.datetime64("2025-01-07")).all()
    assert (f["t"][cal] >= np.datetime64("2025-01-07")).all() and (f["t_target"][cal] < np.datetime64("2025-01-08")).all()
    assert (f["t"][test] >= np.datetime64("2025-01-08")).all()
    i = 10
    j = np.flatnonzero(d["Timestamp"].to_numpy() == f["t_target"][i])[0]
    assert f["y"][i] == d["Volumetric_Moisture_Pct"].to_numpy()[j]


def test_base_forecast_falls_back_to_adc_then_mean():
    f = e.build_farm(_toy())
    fc = e.Forecaster("base_only", 0).fit(f["X"], f["y"], f["chan"])
    none = np.zeros((len(f["y"]), len(e.CHANNELS)), bool)
    assert np.allclose(fc.predict(f["X"], none), f["persist"])          # nothing masked: persistence
    m = none.copy(); m[:, 0] = True
    adc_based = fc.predict(f["X"], m)
    assert np.abs(adc_based - f["persist"]).mean() < 0.5                 # ADC calibration recovers the level (toy ADC is nearly deterministic)
    m[:, 1] = True
    assert np.allclose(fc.predict(f["X"], m), fc.mean_vwc)               # both down: training mean


def test_aci_restores_coverage_under_scale_shift():
    rng = np.random.default_rng(0)
    cal = np.abs(rng.normal(0, 1, 3000))
    stream = np.abs(rng.normal(0, 1.5, 4000))                            # test errors 1.5x larger than calibration (still inside the calibration range)
    static = np.quantile(cal, 0.9)
    assert (stream <= static).mean() < 0.8
    q = e.aci_halfwidths(cal, stream, 0.1, gamma=0.02, delay=24)
    assert 0.86 <= (stream <= q).mean() <= 0.94
    iid = np.abs(rng.normal(0, 1, 4000))
    q2 = e.aci_halfwidths(cal, iid, 0.1, gamma=0.02, delay=24)
    assert 0.86 <= (iid <= q2).mean() <= 0.94


def test_forecaster_runs_with_native_nan_and_impute_variants():
    f = e.build_farm(_toy(600))
    rng = np.random.default_rng(1)
    m = e.mcar_channel_mask(len(f["y"]), 0.3, rng)
    for kind in ("aug", "clean_impute"):
        p = e.Forecaster(kind, 0).fit(f["X"], f["y"], f["chan"]).predict(f["X"], m)
        assert p.shape == f["y"].shape and np.isfinite(p).all()


def test_aci_is_capped_at_largest_calibration_score():
    """Documented deviation from Gibbs & Candes: the half-width is capped at the largest calibration residual instead of +inf, so a shift beyond the
    calibration range cannot be fully repaired (coverage then stays below target)."""
    rng = np.random.default_rng(0)
    cal = np.abs(rng.normal(0, 1, 3000))
    stream = np.abs(rng.normal(0, 3, 4000))
    q = e.aci_halfwidths(cal, stream, 0.1)
    assert q.max() <= cal.max() + 1e-12
    assert (stream <= q).mean() < 0.88
