"""Mechanics of the drift-aware conformal methods: weighted quantile, recency weighting, delay, tracker."""
import numpy as np

from cropdss import exp_sensor_drift as d


def test_weighted_quantile_equal_weights_matches_split_conformal():
    s = np.arange(1.0, 101.0)
    v, capped = d.weighted_quantile(s, np.ones(100), 0.1)
    assert v == 91.0 and not capped            # ceil(101 * 0.9) = 91st smallest


def test_weighted_quantile_caps_when_level_beyond_pool():
    v, capped = d.weighted_quantile(np.array([1.0, 2.0, 3.0]), np.ones(3), 0.1)
    assert capped and v == 3.0


def test_recency_weighting_follows_a_level_shift_but_static_does_not():
    rng = np.random.default_rng(0)
    cal = np.abs(rng.normal(0, 1, 800))
    stream = np.abs(rng.normal(0, 3, 1500))                      # errors triple at stream start
    b0, bs = np.zeros(800, int), np.zeros(1500, int)
    out = d.decay_halfwidths(cal, np.arange(800, 0, -1).astype(float), b0, stream, bs, 0.1, 3.0, False)
    static = np.quantile(cal, 0.9)
    late = slice(800, 1500)
    assert (stream[late] <= out["q"][late]).mean() > 0.85
    assert (stream[late] <= static).mean() < 0.6
    assert out["q"][late].mean() > static


def test_stream_scores_are_used_only_after_the_label_delay():
    cal = np.ones(200)
    stream = np.full(100, 100.0)                                 # huge errors from step 0
    out = d.decay_halfwidths(cal, np.arange(200, 0, -1).astype(float), np.zeros(200, int), stream, np.zeros(100, int), 0.1, 7.0, False, delay=24)
    assert (out["q"][:24] <= 1.0 + 1e-9).all()                   # nothing observed yet
    assert out["q"][60] > 1.0                                    # labels arrived


def test_tracker_widens_after_misses_and_stays_nonnegative():
    sc = np.full(300, 5.0)
    q = d.tracker_halfwidths(1.0, sc, np.zeros(300, int), 0.1, step=0.2)
    assert q[-1] > q[0] and (q >= 0).all()
    q2 = d.tracker_halfwidths(10.0, np.zeros(300), np.zeros(300, int), 0.1, step=0.5)
    assert (q2 >= 0).all() and q2[-1] < q2[0]


def test_select_half_life_returns_a_grid_value():
    rng = np.random.default_rng(1)
    s = np.abs(rng.normal(size=1000))
    assert d.select_half_life(s, np.zeros(1000, int), 0.1) in d.HALF_LIVES_DAYS
