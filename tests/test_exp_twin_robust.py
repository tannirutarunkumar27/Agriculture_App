"""Paper 7 robustness study: paired bootstrap, Diebold-Mariano, ACI variants (the capped one must equal the committed implementation), persistent-rise detection that is blind to
sensor noise, FAO-56 Penman-Monteith against the paper's worked example, the water-input argument of the filter, and the end-to-end record on a toy two-farm series."""
import numpy as np
import pandas as pd
import pytest

from cropdss import exp_twin_robust as R
from cropdss import twin as T
from cropdss.exp_sensor_conformal import aci_halfwidths


def test_paired_ratio_is_one_for_identical_errors_and_detects_a_clear_loss():
    g = np.random.default_rng(0)
    e = np.abs(g.normal(0, 1, 120))
    same = R.paired_ratio(e, e, block=6, n_boot=300)
    assert same["ratio"] == 1.0 and same["ratio_lo"] == 1.0 and same["ratio_hi"] == 1.0
    worse = R.paired_ratio(2.0 * e, e, block=6, n_boot=300)
    assert worse["ratio_lo"] > 1.9 and worse["win_prob_a"] == 0.0


def test_pairing_matters_the_paired_interval_is_tighter_than_independent_resampling():
    g = np.random.default_rng(1)
    base = np.abs(g.normal(0, 1, 200)) + np.repeat(g.normal(0, 1, 20), 10) ** 2     # strongly shared, autocorrelated difficulty
    a, b = base * 1.3, base
    paired = R.paired_ratio(a, b, block=10, n_boot=500)
    ia, ib = R.block_indices(200, 10, 500, 1), R.block_indices(200, 10, 500, 2)
    indep = a[ia].mean(axis=1) / b[ib].mean(axis=1)
    assert paired["ratio_hi"] - paired["ratio_lo"] < np.percentile(indep, 97.5) - np.percentile(indep, 2.5)


def test_diebold_mariano_separates_a_real_difference_from_noise():
    g = np.random.default_rng(2)
    a = np.abs(g.normal(0, 1, 300))
    assert R.diebold_mariano(a + 0.5, a, lag=5)["p"] < 0.001
    assert R.diebold_mariano(a, np.abs(g.normal(0, 1, 300)), lag=5)["p"] > 0.01


def test_block_indices_stay_in_range_and_have_the_requested_length():
    idx = R.block_indices(50, 8, 40, 0)
    assert idx.shape == (40, 50) and idx.min() >= 0 and idx.max() < 50
    assert R.block_indices(5, 99, 3, 0).shape == (3, 5)                 # a block longer than the series is shortened


def test_effective_sample_size_shrinks_with_autocorrelation():
    g = np.random.default_rng(3)
    iid = (g.random(2000) < 0.9).astype(float)
    runs = np.repeat((g.random(200) < 0.9).astype(float), 10)
    assert R.effective_sample_size(iid) > 0.8 * len(iid) and R.effective_sample_size(runs) < 0.3 * len(runs)


def test_capped_aci_equals_the_committed_implementation_and_uncapped_can_be_infinite():
    g = np.random.default_rng(4)
    cal, stream = np.abs(g.normal(0, 1, 80)), np.abs(g.normal(0, 3, 150))                  # the test errors are 3x the calibration errors: the cap must bind
    ref = aci_halfwidths(cal, stream, 0.1, gamma=0.05, delay=4)
    capped = R.aci_stream(cal, stream, 0.1, 0.05, 4, "max")
    assert np.array_equal(capped["q"], ref)
    assert capped["beyond"].mean() > 0.3 and capped["q"].max() <= cal.max()
    unc = R.aci_stream(cal, stream, 0.1, 0.05, 4, "none")
    assert np.isinf(unc["q"]).any() and (stream <= unc["q"]).mean() > (stream <= capped["q"]).mean()
    two = R.aci_stream(cal, stream, 0.1, 0.05, 4, "2x")
    assert np.isfinite(two["q"]).all() and two["q"].max() <= 2 * cal.max()


def test_quantile_tracker_widens_under_shift_without_a_cap():
    g = np.random.default_rng(5)
    cal, stream = np.abs(g.normal(0, 1, 100)), np.abs(g.normal(0, 4, 400))
    q = R.quantile_tracker(cal, stream, 0.1, 0.2, delay=3)
    assert q.max() > 2 * cal.max() and (stream <= q).mean() > 0.8


def test_detect_rises_ignores_noise_and_finds_persistent_steps():
    g = np.random.default_rng(6)
    th = 12 + np.cumsum(g.normal(0, 0.01, 96 * 12)) * 0 + g.normal(0, 0.03, 96 * 12)          # noise only
    assert len(R.detect_rises(th)["step"]) == 0
    th2 = th.copy()
    th2[500:] += 2.0                                                                         # a lasting 2 pp rise
    th2[900:1000] += 2.5                                                                     # a transient bump that reverses within a day
    ev = R.detect_rises(th2)
    assert 485 <= ev["step"][0] <= 505 and abs(ev["rise_pp"][0] - 2.0) < 0.3 and ev["persists"][0]
    mm = R.input_series_mm(len(th2), ev, 300.0)
    assert abs(mm[ev["step"][0]] - ev["rise_pp"][0] * 3.0) < 1e-9


def test_positive_increment_sum_of_pure_noise_matches_its_expectation():
    g = np.random.default_rng(7)
    th = 12 + g.normal(0, 0.03, 96 * 40)
    d = np.diff(th)
    sig = 1.4826 * np.median(np.abs(d - np.median(d)))
    got = d[d > 0].sum() / 40
    assert abs(got - 96 * sig / np.sqrt(2 * np.pi)) / got < 0.1                                  # the analytic noise floor is the right yardstick


def test_penman_monteith_reproduces_the_fao56_worked_example():
    # FAO-56 Example 18: Brussels, 6 July, 100 m, 50.8 N: ET0 = 3.88 mm/day
    ea = (T.saturation_vapour_pressure(12.3) * 84 / 100 + T.saturation_vapour_pressure(21.5) * 63 / 100) / 2
    assert abs(float(T.penman_monteith_et0(12.3, 21.5, 187, 50.8, 22.07, 2.078, ea_kpa=ea, elev_m=100.0)) - 3.88) < 0.02
    with pytest.raises(ValueError):
        T.penman_monteith_et0(12.3, 21.5, 187, 50.8, 22.07, 2.078)
    hot_dry = float(T.penman_monteith_et0(25, 40, 120, 22.57, 24.0, 3.0, rh_mean=25))
    humid = float(T.penman_monteith_et0(25, 40, 120, 22.57, 24.0, 3.0, rh_mean=90))
    assert hot_dry > humid > 0


def test_filter_accepts_a_water_input_series_and_default_is_unchanged():
    prm = T.TwinParams()
    et = np.full(200, 0.02)
    y = np.full(200, 12.0)
    base = T.run_filter(y, et, prm, 0.01, 0.01)
    same = T.run_filter(y, et, prm, 0.01, 0.01, input_mm=np.zeros(200))
    assert np.array_equal(base["theta"], same["theta"])
    inp = np.zeros(200)
    inp[100] = 6.0
    yy = y.copy()
    yy[100:] += 6.0 * 100 / prm.zr_mm
    with_input = T.run_filter(yy, et, prm, 0.01, 0.01, input_mm=inp)
    without = T.run_filter(yy, et, prm, 0.01, 0.01)
    assert without["event"][100] and not with_input["event"][100]                              # a recorded input is no longer an unexplained jump


def _toy(n_days=95, seed=0):
    rng = np.random.default_rng(seed)
    ts = pd.date_range("2025-01-05", periods=96 * n_days, freq="15min")
    hr = np.asarray(ts.hour) + np.asarray(ts.minute) / 60
    rows = []
    for farm in ("f1", "f2"):
        th = 12 + np.cumsum(rng.normal(0, 0.02, len(ts))) - 0.0002 * np.arange(len(ts)) + 0.2 * np.sin(2 * np.pi * (hr - 9) / 24)
        th[96 * 40 :] += 2.0
        rows.append(pd.DataFrame({"Timestamp": ts, "Farm_ID": farm, "Volumetric_Moisture_Pct": np.clip(th, 9, 20), "Atm_Temperature_C": 24 + 6 * np.sin(2 * np.pi * (hr - 9) / 24),
                                  "Sensor_Board_Temperature_C": 25 + 5 * np.sin(2 * np.pi * (hr - 10) / 24), "Soil_Temperature_C": 22.0 + 0 * hr, "Atm_Pressure_inHg": 30.0 + rng.normal(0, 0.02, len(ts))}))
    return pd.concat(rows, ignore_index=True)


def test_end_to_end_record_on_a_toy_series_with_and_without_weather_files(tmp_path):
    csv = tmp_path / "toy.csv"
    _toy().to_csv(csv, index=False)
    kw = dict(train_end="2025-02-15", cal_end="2025-03-10", horizons_h=(6, 24), n_boot=60, dense_conformal=False, sensitivity=False, paper3_record=None)
    r = R.run(csv, **kw)
    cell = r["baselines"]["f1/24h"]
    assert set(R.BASELINES) <= set(cell["methods"])
    for m, d in cell["methods"].items():
        assert d["mae"]["lo"] <= d["mae"]["mean"] <= d["mae"]["hi"]
        if m != "persistence":
            assert d["vs_persistence"]["ratio_lo"] <= d["vs_persistence"]["ratio"] <= d["vs_persistence"]["ratio_hi"] and 0 <= d["dm_vs_persistence"]["p"] <= 1
    assert abs(cell["methods"]["clim_hourly_shift"]["vs_persistence"]["ratio"] - 1.0) < 1e-9                     # a whole-day horizon: the diurnal shift cancels
    c = r["conformal"]["f1/24h"]["paper_stream"]["twin"]
    assert {"static", "aci_max_g0.02", "aci_none_g0.02", "aci_2x_g0.02", "tracker_0.2", "oracle_width_for_90pct", "test_error_above_max_cal"} <= set(c)
    assert 0 <= c["aci_max_g0.02"]["share_beyond_calibration"] <= 1
    a = r["artefacts"]["f1"]
    assert a["noise_only_expectation_pp_per_day"] > 0 and a["rises"]["n"] >= 1 and a["diurnal_peak_to_peak_pp"] > 0
    assert r["ablations"]["f1"]["penman_monteith"]["status"] == "not run" and r["ablations"]["f1"]["recorded_inputs"]["status"] == "not run"
    assert r["paper3_reconciliation"]["status"] == "not requested"
    # weather + input-log ablations
    days = pd.date_range("2025-01-01", "2025-04-30", freq="D")
    wx = pd.DataFrame({"date": days, "tmin": 18.0, "tmax": 33.0, "rh_mean": 60.0, "wind_ms": 1.5, "rs_mj": 20.0, "precip_mm": 0.0})
    wx.to_csv(tmp_path / "wx.csv", index=False)
    pd.DataFrame({"timestamp": ["2025-02-01 06:00:00", "2025-03-20 06:00:00"], "mm": [5.0, 8.0], "farm_id": ["f1", "f1"]}).to_csv(tmp_path / "log.csv", index=False)
    r2 = R.run(csv, weather_csv=str(tmp_path / "wx.csv"), input_log_csv=str(tmp_path / "log.csv"), **kw)
    ab = r2["ablations"]["f1"]
    assert ab["penman_monteith"]["forecast"]["24h"]["ratio"] > 0 and ab["penman_monteith"]["mean_et0_pm_mm_day"] > 0
    assert ab["recorded_inputs"]["total_mm"] == 13.0 and "forecast_with_future_inputs_oracle" in ab["recorded_inputs"]
    assert r2["ablations"]["f2"]["recorded_inputs"]["status"] == "not run"                                          # f2 has no rows in the log


def test_power_download_parser_handles_missing_values_and_units(tmp_path):
    import importlib.util
    import pathlib

    spec = importlib.util.spec_from_file_location("dl", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "download_nasa_power_kolkata.py")
    dl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dl)
    text = "-BEGIN HEADER-\nNASA/POWER\nALLSKY_SFC_SW_DWN  MJ/m^2/day\n-END HEADER-\nYEAR,DOY,T2M_MAX,T2M_MIN,RH2M,WS2M,ALLSKY_SFC_SW_DWN,PRECTOTCORR\n2025,1,25.0,12.0,70.0,1.5,15.0,0.0\n2025,2,26.0,13.0,-999,1.6,16.0,2.0\n"
    df = dl.parse(text)
    assert list(df.columns) == ["date", "tmax", "tmin", "rh_mean", "wind_ms", "rs_mj", "precip_mm"] and len(df) == 2
    assert df["rh_mean"].isna().tolist() == [False, True] and df["rs_mj"].tolist() == [15.0, 16.0]
    with pytest.raises(ValueError):
        dl.parse("<html>error</html>")
