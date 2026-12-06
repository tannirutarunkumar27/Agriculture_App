"""Digital-twin prototype: FAO-56 equations, mass balance, monotonicity, filter behaviour through outages, and the no-look-ahead ET0 modes."""
import numpy as np
import pandas as pd

from cropdss import twin as T


def test_extraterrestrial_radiation_matches_fao56_example():
    # FAO-56 Example 8: latitude 20 deg S, 3 September (day 246): Ra = 32.2 MJ m-2 day-1
    assert abs(float(T.extraterrestrial_radiation(246, -20.0)) - 32.2) < 0.1


def test_hargreaves_is_zero_without_temperature_range_and_increases_with_it():
    assert float(T.hargreaves_et0(20.0, 20.0, 100, 22.5)) == 0.0
    assert float(T.hargreaves_et0(15.0, 35.0, 100, 22.5)) > float(T.hargreaves_et0(20.0, 30.0, 100, 22.5)) > 0


def test_daily_et0_is_spread_without_loss_over_the_day():
    ts = pd.date_range("2025-03-01", periods=96 * 3, freq="15min")
    temp = 25 + 6 * np.sin(2 * np.pi * (np.asarray(ts.hour) + np.asarray(ts.minute) / 60 - 9) / 24)
    et = T.et0_steps(pd.Series(ts), temp, 22.57, 0.25, "observed")
    daily = pd.Series(et).groupby(ts.date).sum()
    ref = T.daily_et0(pd.Series(ts), temp, 22.57)
    assert np.allclose(daily.to_numpy(), ref.to_numpy(), rtol=1e-6)
    assert (et >= 0).all() and et[ts.hour == 2].max() == 0.0          # no evaporative demand at night


def test_yesterday_mode_has_no_look_ahead_within_a_day():
    ts = pd.date_range("2025-03-01", periods=96 * 3, freq="15min")
    hr = np.asarray(ts.hour)
    last = np.asarray(ts.date == ts.date[-1])
    temp = np.where(last, 40.0, 25.0) + 4 * np.sin(2 * np.pi * hr / 24)
    hot = T.et0_steps(pd.Series(ts), temp, 22.57, 0.25, "yesterday")
    temp2 = np.where(last, 10.0, 25.0) + 4 * np.sin(2 * np.pi * hr / 24)                            # change only the last day
    cool = T.et0_steps(pd.Series(ts), temp2, 22.57, 0.25, "yesterday")
    assert np.allclose(hot, cool)                                    # last-day temperature cannot affect that day's ET0 in yesterday mode


def test_mass_balance_without_drainage_or_stress():
    prm = T.TwinParams(zr_mm=300.0, kc=1.0, theta_wp=5.0, theta_fc=20.0, theta_sat=60.0, p=1.0, tau_drain_h=1e12)
    et = np.full((1, 50), 0.05)
    out = T.rollout(np.array([20.0]), et, prm)
    assert abs((20.0 - out[0, -1]) * 300.0 / 100.0 - 50 * 0.05) < 1e-9


def test_irrigation_raises_moisture_and_demand_lowers_it():
    prm = T.TwinParams()
    et = np.full((1, 96), 0.05)
    ends = [float(T.rollout(np.array([prm.theta_wp + 1]), et, prm, inputs=np.where(np.arange(96)[None, :] == 0, d, 0.0))[0, 0]) for d in (0, 5, 10, 20)]
    assert all(np.diff(ends) > 0)
    low = float(T.rollout(np.array([prm.theta_fc]), et * 0.5, prm)[0, -1])
    high = float(T.rollout(np.array([prm.theta_fc]), et * 2.0, prm)[0, -1])
    assert high < low


def test_stress_coefficient_is_one_when_wet_and_zero_at_wilting_point():
    prm = T.TwinParams(theta_wp=9.0, theta_fc=16.0)
    assert float(T.stress_coefficient(16.0, prm)) == 1.0
    assert float(T.stress_coefficient(9.0, prm)) == 0.0
    assert 0.0 < float(T.stress_coefficient(11.0, prm)) < 1.0


def test_filter_tracks_a_noisy_sensor_and_carries_the_state_through_an_outage():
    rng = np.random.default_rng(0)
    prm = T.TwinParams(kc=0.0)                                       # no evaporation: the true moisture is constant
    y = 12.0 + rng.normal(0, 0.05, 400)
    y[150:250] = np.nan
    fl = T.run_filter(y, np.zeros(400), prm, q=1e-5, r=0.0025)
    assert abs(fl["theta"][149] - 12.0) < 0.05 and abs(fl["theta"][249] - 12.0) < 0.05
    assert fl["var"][249] > fl["var"][149]                           # uncertainty grows while the sensor is out
    assert not fl["event"].any()


def test_filter_flags_a_water_input_event_and_resets_to_the_reading():
    prm = T.TwinParams(kc=0.0)
    y = np.full(200, 12.0)
    y[100:] = 15.0                                                   # a sudden wetting (irrigation or rain)
    fl = T.run_filter(y, np.zeros(200), prm, q=1e-5, r=0.0025)
    assert fl["event"][100] and fl["event"].sum() == 1 and abs(fl["theta"][100] - 15.0) < 1e-9


def test_adaptive_crop_coefficient_moves_toward_the_truth():
    prm = T.TwinParams(kc=1.5, theta_wp=0.0, theta_fc=100.0, theta_sat=100.0, p=1.0, tau_drain_h=1e12)
    et = np.full(400, 0.04)
    true = T.rollout(np.array([30.0]), et[None, :], T.TwinParams(**{**prm.__dict__, "kc": 0.5}))[0]
    fl = T.run_filter(true + np.random.default_rng(1).normal(0, 0.01, 400), et, prm, q=1e-6, r=1e-4, q_kc=1e-5, gate=50.0)
    assert fl["kc"][-1] < 1.5 and abs(fl["kc"][-1] - 0.5) < abs(1.5 - 0.5)


def test_schedule_irrigation_keeps_moisture_above_the_stress_threshold():
    prm = T.TwinParams()
    et = np.full(96 * 5, 0.06)
    plan = T.schedule_irrigation(prm.theta_fc, et, prm)
    assert len(plan) >= 1
    inp = np.zeros(len(et))
    for t, mm in plan:
        inp[t] += mm
    path = T.rollout(np.array([prm.theta_fc]), et[None, :], prm, inputs=inp[None, :])[0]
    assert path.min() > prm.theta_fc - prm.p * (prm.theta_fc - prm.theta_wp) - 0.5
