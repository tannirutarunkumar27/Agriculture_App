"""Irrigation decision helper: the allowable-depletion rule, three-state uncertainty handling, rain credit, explicit assumptions, conformal half-width, and input validation."""
import numpy as np
import pytest

from cropdss import irrigation as I

FC, WP, ZR = 30.0, 10.0, 400.0          # trigger at p=0.5 is 20


def test_trigger_level_is_field_capacity_minus_p_of_available_water():
    assert I.trigger_level(30, 10, 0.5) == 20.0
    assert I.trigger_level(30, 10, 0.25) == 25.0
    assert I.trigger_level(35, 15, 0.4) == pytest.approx(27.0)


def test_states_follow_the_reading_and_its_uncertainty():
    d = lambda th, hw: I.decide(th, FC, WP, ZR, half_width_pp=hw).state  # noqa: E731
    assert d(15.0, 1.0) == "irrigate_now"        # 15 + 1 < 20
    assert d(19.5, 1.0) == "check_soon"          # could be above or below
    assert d(25.0, 1.0) == "ok"
    assert d(19.5, 0.0) == "irrigate_now"        # with no stated uncertainty, below the trigger is below
    # more uncertainty can only move a decision from irrigate_now toward check_soon, never toward ok
    order = {"irrigate_now": 0, "check_soon": 1, "ok": 2}
    states = [order[d(18.0, hw)] for hw in (0.0, 1.0, 3.0, 6.0)]
    assert states == sorted(states) and states[0] == 0 and states[-1] >= 1


def test_dose_restores_field_capacity_and_scales_with_depth_and_efficiency():
    r = I.decide(18.0, FC, WP, ZR, p=0.5, efficiency=0.8, half_width_pp=0.0)
    assert r.state == "irrigate_now" and r.deficit_pp == 12.0
    assert r.net_mm == pytest.approx(12.0 * ZR / 100.0) and r.gross_mm == pytest.approx(r.net_mm / 0.8)
    deeper = I.decide(18.0, FC, WP, 2 * ZR, p=0.5, efficiency=0.8)
    assert deeper.net_mm == pytest.approx(2 * r.net_mm)


def test_forecast_rain_is_credited_and_can_replace_irrigation():
    base = I.decide(18.0, FC, WP, ZR, p=0.5, efficiency=1.0)
    some = I.decide(18.0, FC, WP, ZR, p=0.5, efficiency=1.0, forecast_rain_mm=10.0, effective_rain_fraction=0.5)
    assert some.state == "irrigate_now" and some.net_mm == pytest.approx(base.net_mm - 5.0) and "rain_forecast_credited" in some.codes
    enough = I.decide(18.0, FC, WP, ZR, p=0.5, efficiency=1.0, forecast_rain_mm=200.0, effective_rain_fraction=1.0)
    assert enough.state == "wait_for_rain" and enough.net_mm == 0.0 and "rain_covers_deficit" in enough.codes


def test_placeholders_are_reported_and_validated_is_false():
    r = I.decide(25.0, FC, WP, ZR)
    assert {"p_default", "efficiency_default", "no_uncertainty_given"} <= set(r.assumptions) and r.validated is False
    given = I.decide(25.0, FC, WP, ZR, p=0.4, efficiency=0.9, half_width_pp=0.5)
    assert given.assumptions == []


def test_out_of_range_readings_are_flagged_not_hidden():
    assert "above_field_capacity" in I.decide(35.0, FC, WP, ZR).codes
    assert "below_wilting_point" in I.decide(5.0, FC, WP, ZR).codes
    assert I.decide(35.0, FC, WP, ZR).state == "ok"


@pytest.mark.parametrize("kw", [dict(theta=float("nan")), dict(theta=-1), dict(theta_wp=40), dict(theta_wp=-1), dict(zr_mm=0), dict(zr_mm=5000), dict(p=0), dict(p=1),
                                dict(efficiency=0), dict(efficiency=1.5), dict(half_width_pp=-1), dict(forecast_rain_mm=-5), dict(effective_rain_fraction=2)])
def test_bad_input_is_rejected(kw):
    args = dict(theta=20.0, theta_fc=FC, theta_wp=WP, zr_mm=ZR)
    args.update(kw)
    with pytest.raises(ValueError):
        I.decide(**args)


def test_halfwidth_from_history_is_the_conformal_quantile_of_persistence_errors():
    rng = np.random.default_rng(0)
    th = 20 + np.cumsum(rng.normal(0, 0.05, 2000))
    hw = I.halfwidth_from_history(th, 24, alpha=0.1)
    d = np.abs(th[24:] - th[:-24])
    assert (d <= hw).mean() >= 0.9 and hw <= d.max() + 1e-12
    assert I.halfwidth_from_history(th, 24, alpha=0.5) < hw                  # a looser coverage target needs a narrower interval
    with pytest.raises(ValueError):
        I.halfwidth_from_history(th[:40], 24)


def test_sensor_relative_limits_are_labelled_uncalibrated():
    th = np.linspace(10, 30, 500)
    lim = I.sensor_relative_limits(th)
    assert lim["calibrated"] is False and lim["theta_wp"] < lim["theta_fc"] and 10 <= lim["theta_wp"] and lim["theta_fc"] <= 30
    with pytest.raises(ValueError):
        I.sensor_relative_limits(th[:50])
