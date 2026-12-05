import numpy as np

from cropdss import exp_paper4_more as m
from cropdss import ope
from cropdss.bandit import ArmwiseRidge, SlidingWindowRidge


def test_sliding_window_drops_old_seasons_exactly():
    mdl = SlidingWindowRidge(2, 2, window=2)
    for season in range(4):
        mdl.observe(0, np.array([1.0, 0.0]), float(season))
        mdl.flush()
    assert np.allclose(mdl.A[0], [[3.0, 0.0], [0.0, 1.0]])             # ridge 1 + last two seasons
    assert np.allclose(mdl.b[0], [2.0 + 3.0, 0.0])
    assert mdl.n_seen[0] == 2 and mdl.n_seen[1] == 0


def test_window_none_equals_no_forgetting():
    rng = np.random.default_rng(0)
    a, b = ArmwiseRidge(3, 2), SlidingWindowRidge(3, 2, window=None)
    for _ in range(5):
        for _ in range(4):
            arm, phi, r = int(rng.integers(3)), rng.normal(size=2), float(rng.normal())
            a.observe(arm, phi, r)
            b.observe(arm, phi, r)
        a.flush()
        b.flush()
    assert np.allclose(a.A, b.A) and np.allclose(a.b, b.b) and (a.n_seen == b.n_seen).all()


def test_weighted_cvar_matches_plain_lower_tail_and_respects_weights():
    v = np.arange(1, 11, dtype=float)
    assert np.isclose(ope.weighted_cvar(v, np.ones(10), 0.2), 1.5)
    w = np.ones(10)
    w[0] = 3.0                                                       # the smallest value now carries mass 3/12 > 0.2
    assert np.isclose(ope.weighted_cvar(v, w, 0.2), 1.0)


def test_switch_dr_and_dr_os_reduce_to_dr_when_weights_are_small():
    rng = np.random.default_rng(1)
    n, k = 50, 3
    pi = np.full((n, k), 1 / k)
    q = rng.normal(size=(n, k))
    a = rng.integers(k, size=n)
    r = rng.normal(size=n)
    w = np.full(n, 1.0)
    dr = ope.doubly_robust(pi, q, r, a, w)
    assert np.isclose(ope.switch_dr(pi, q, r, a, w, tau=10.0), dr)
    assert np.isclose(ope.dr_os(pi, q, r, a, w, lam=1e9), dr, atol=1e-6)
    assert np.isclose(ope.switch_dr(pi, q, r, a, np.full(n, 50.0), tau=10.0), ope.direct_method(pi, q))


def test_sample_actions_follows_distribution():
    pi = np.tile([0.2, 0.5, 0.3], (30_000, 1))
    a = m._sample_actions(pi, np.random.default_rng(0).random(30_000))
    assert np.allclose(np.bincount(a, minlength=3) / 30_000, [0.2, 0.5, 0.3], atol=0.01)


def test_tiny_run_has_all_parts():
    out = m.run(seed=0, n_repeats=2, horizon=400, season=50, discounts=(1.0, 0.8), windows=(3,), hid=(0.0, 1.0), compliances=(1.0, 0.5),
                log_sizes=(500,), switch_taus=(5.0,), os_lams=(5.0,), n_eval=2000)
    res = out["results"]
    assert "drift/drift/window3" in res and "drift/stationary/oracle_reset" in res and "drift/drift/static_top1" in res
    assert "confounded/hid1/c0.5/itt" in res and "confounded/hid0/c1/taken" in res
    assert "ope_more/temp0.05/n500/top1/switch_dr5/true" in res and "cvar_ope/temp0.05/n500/set_belief/cvar_snips/gbt" in res
    assert "cvar_ope/temp0.05/n500/uniform_set/cvar_logged_naive/none" in res


def test_tiny_run_detector_and_cvar_ci_parts():
    out = m.run(seed=0, n_repeats=2, parts=("detector", "cvar_ci"), horizon=1500, season=50, det_h=(4.0,), det_burn=3, det_calib=4, log_sizes=(500,), n_eval=2000, n_boot=20)
    r = out["results"]
    assert "detector/drift/detector_h4" in r and "n_alarms" in r["detector/stationary/detector_h4"] and "detection_delay_seasons" in r["detector/drift/detector_h4"]
    assert "detector/drift/oracle_reset" in r and "detector/stationary/no_forgetting" in r
    assert "cvar_ci/n500/top1/true" in r and set(r["cvar_ci/n500/top1/true"]) == {"covered", "width", "error"}
