import numpy as np

from cropdss import exp_sensor_scores as e


def _stream(n=4000, shift_at=1500, seed=0):
    rng = np.random.default_rng(seed)
    scale = np.where(np.arange(n) < shift_at, 1.0, 3.0)
    return np.abs(rng.normal(size=n)) * scale


def test_track_recovers_coverage_after_scale_shift():
    sc = _stream()
    q0 = float(np.quantile(sc[:1500], 0.9))
    q = e.track(q0, sc, step=0.1 * q0, alpha=0.1)
    cov_late = float((sc[2500:] <= q[2500:]).mean())
    assert 0.84 <= cov_late <= 0.95
    assert (sc[2500:] <= q0).mean() < 0.7                                # the static quantile would have failed


def test_track_respects_bounds_and_delay():
    sc = np.full(200, 100.0)
    q = e.track(1.0, sc, step=5.0, alpha=0.1, delay=24, lo=0.0, hi=20.0)
    assert q.max() <= 20.0 and np.all(q[:24] == 1.0)                       # no update before the first label is due


def test_sf_ogd_steps_shrink_and_stay_finite():
    sc = _stream()
    q = e.sf_ogd(1.0, sc, d_scale=1.0, alpha=0.1)
    assert np.all(np.isfinite(q)) and np.all(q >= 0)
    early, late = np.abs(np.diff(q[24:200])).mean(), np.abs(np.diff(q[-176:])).mean()
    assert late < early                                                    # scale-free steps decay as 1 / sqrt(t)


def test_ewa_trackers_weights_and_range():
    sc = _stream()
    out = e.ewa_trackers(1.0, sc, (0.01, 0.03, 0.1, 0.3), 0.1, scale=1.0)
    assert np.isclose(sum(out["mean_weights"]), 1.0) and np.all(out["q"] >= 0)
    assert 0.8 < float((sc[2500:] <= out["q"][2500:]).mean()) < 0.97


def test_decision_metrics_hand_example():
    lower = np.array([0.0, 5.0, 5.0, 0.0])
    y = np.array([0.5, 0.5, 9.0, 9.0])
    m = e.decision_metrics(lower, y, theta=1.0, ratios=(5.0,))
    # irrigate = [T, F, F, T]; stress = [T, T, F, F]  -> miss 1/4, false alarm 1/4
    assert np.isclose(m["cost_r5"], 5 * 0.25 + 0.25) and np.isclose(m["sensitivity"], 0.5) and np.isclose(m["false_alarm_rate"], 0.5)


def test_interval_metrics_reports_coverage_and_width():
    y = np.array([0.0, 1.0, 2.0, 3.0])
    m = e.interval_metrics(y - 0.5, y + 0.5, y, np.zeros((4, 3), bool), oracle_width=2.0)
    assert m["coverage"] == 1.0 and np.isclose(m["width"], 1.0) and np.isclose(m["width_over_oracle"], 0.5)
