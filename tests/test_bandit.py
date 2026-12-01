"""Contextual bandits (delayed feedback, conformal-set restriction) on the synthetic world."""
import numpy as np

from cropdss import bandit as bd
from cropdss import exp_bandit as eb


def test_ridge_recovers_true_coefficients_and_ignores_pending_data_until_flush():
    rng = np.random.default_rng(0)
    m = bd.ArmwiseRidge(2, 3, ridge=1e-6)
    true = np.array([[1.0, -2.0, 0.5], [0.0, 3.0, -1.0]])
    for _ in range(300):
        arm = int(rng.integers(0, 2)); phi = rng.normal(size=3)
        m.observe(arm, phi, float(true[arm] @ phi))
    assert np.allclose(m.theta(), 0.0)                      # nothing committed yet: feedback is delayed
    m.flush()
    assert np.allclose(m.theta(), true, atol=1e-3)
    assert m.n_seen.sum() == 300 and m._pend == []


def test_choose_respects_the_allowed_mask_and_falls_back_when_it_is_empty():
    lrn = bd.LinUCB(4, 2, beta=0.0)
    lrn.model.b[:] = np.array([[0, 1.0], [0, 5.0], [0, 3.0], [0, 2.0]])      # arm 1 has the best mean
    phi = np.tile(np.array([1.0, 1.0]), (4, 1))
    assert lrn.choose(phi) == 1
    assert lrn.choose(phi, np.array([True, False, True, True])) == 2
    assert lrn.choose(phi, np.zeros(4, dtype=bool)) == 1


def test_ucb_bonus_prefers_an_unexplored_arm_when_beta_is_large():
    lrn = bd.LinUCB(2, 2, beta=5.0)
    for _ in range(200):                                    # arm 0 is well explored with reward ~0.6
        lrn.model.observe(0, np.array([1.0, 0.0]), 0.6)
    lrn.model.flush()
    phi = np.array([[1.0, 0.0], [1.0, 0.0]])
    assert lrn.choose(phi) == 1                             # arm 1 unseen: huge uncertainty
    assert bd.LinUCB(2, 2, beta=0.0).choose(phi) in (0, 1)


def test_thompson_sampling_is_deterministic_given_the_rng_and_explores():
    lrn = bd.LinTS(3, 2, v=1.0)
    phi = np.tile(np.array([1.0, 0.5]), (3, 1))
    picks = {lrn.choose(phi, rng=np.random.default_rng(s)) for s in range(40)}
    assert len(picks) >= 2                                  # sampling from the prior explores
    assert lrn.choose(phi, rng=np.random.default_rng(3)) == lrn.choose(phi, rng=np.random.default_rng(3))


def test_experiment_is_deterministic_and_conformal_restriction_makes_early_learning_safer():
    kw = dict(n_repeats=3, horizon=900, season=50)
    a, b = eb.run(**kw), eb.run(**kw)
    assert a["results"] == b["results"]
    r = a["results"]
    assert r["linucb_set"]["regret_first_quarter"]["mean"] < r["linucb_menu"]["regret_first_quarter"]["mean"]
    assert r["linucb_set"]["loss_share"]["mean"] < r["linucb_menu"]["loss_share"]["mean"]
    assert r["linucb_set"]["infeasible_share"]["mean"] < r["linucb_menu"]["infeasible_share"]["mean"]
    # after learning, the learners beat advice that never learns (it ignores economics)
    assert r["linucb_set"]["regret_last_quarter"]["mean"] < r["static_top1"]["regret_last_quarter"]["mean"]
    assert r["linucb_set"]["set_coverage_of_feasible_best"]["mean"] > 0.9
