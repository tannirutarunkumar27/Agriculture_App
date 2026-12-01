"""Paper 4 mechanics (synthetic economics): CVaR, mean-CVaR score, in-set choice, regret, experiment invariants."""
import numpy as np
import pytest

from cropdss import economics as ec
from cropdss import exp_economics as ee


def test_net_return_and_cvar_hand_computed():
    assert ec.net_return(2.0, 10.0, 5.0) == 15.0
    r = np.array([10.0, 1.0, 5.0, 3.0, 7.0, 9.0, 2.0, 8.0, 4.0, 6.0])           # worst 20 % = {1, 2} -> mean 1.5
    assert ec.cvar(r, 0.2) == pytest.approx(1.5)
    assert ec.cvar(r, 1.0) == pytest.approx(r.mean())
    assert ec.cvar(r, 0.01) == 1.0                                              # at least one scenario
    with pytest.raises(ValueError):
        ec.cvar(r, 0.0)


def test_cvar_never_exceeds_mean_and_works_along_an_axis():
    R = np.random.default_rng(0).normal(size=(200, 5, 3))
    c = ec.cvar(R, 0.1, axis=0)
    assert c.shape == (5, 3) and (c <= R.mean(axis=0) + 1e-12).all()


def test_mean_cvar_score_endpoints():
    R = np.random.default_rng(1).normal(size=(100, 4))
    assert np.allclose(ec.mean_cvar_score(R, 0.0), R.mean(axis=0))
    assert np.allclose(ec.mean_cvar_score(R, 1.0), ec.cvar(R, 0.1))
    with pytest.raises(ValueError):
        ec.mean_cvar_score(R, 1.5)


def test_risk_aversion_changes_the_ranking_of_a_risky_high_mean_crop():
    rng = np.random.default_rng(2)
    safe = 50 + rng.normal(0, 2, 2000)
    risky = 55 + rng.normal(0, 40, 2000)                                        # higher mean, big lower tail
    R = np.stack([safe, risky], axis=1)
    assert ec.mean_cvar_score(R, 0.0).argmax() == 1 and ec.mean_cvar_score(R, 1.0).argmax() == 0


def test_choose_in_set_respects_the_set_and_handles_empty_rows():
    scores = np.array([[5.0, 9.0, 7.0], [5.0, 9.0, 7.0], [1.0, 2.0, 3.0]])
    sets = np.array([[True, False, True], [False, True, False], [False, False, False]])
    assert ec.choose_in_set(scores, sets).tolist() == [2, 1, 2]                 # empty row -> global best


def test_regret_is_nonnegative_and_zero_for_the_best_choice():
    v = np.array([[1.0, 4.0, 2.0], [3.0, 3.0, 1.0]])
    assert ec.regret(v, np.array([1, 0])).tolist() == [0.0, 0.0]
    assert ec.regret(v, np.array([0, 2])).tolist() == [3.0, 2.0]


def test_world_is_deterministic_and_price_seasons_have_the_right_mean():
    w1, w2 = ee.make_world(seed=3), ee.make_world(seed=3)
    assert all(np.array_equal(w1[k], w2[k]) for k in ("W", "ymax", "pbar", "cost"))
    P = ee.price_seasons(w1, 200_000, np.random.default_rng(0))
    assert np.allclose(P.mean(axis=0), w1["pbar"], rtol=0.03)                    # mean-corrected lognormal
    assert (w1["cost"] > 0).all() and (w1["pbar"] > 0).all()


def test_experiment_invariants_coverage_and_oracle_and_determinism():
    kw = dict(n_repeats=4, history=(40,), cost_errors=(1.0,), n_scen=150, n_train=800, n_cal=400, n_test=300)
    a, b = ee.run(**kw), ee.run(**kw)
    assert a["results"] == b["results"]                                          # deterministic
    r = a["results"]["H40_cost1.0"]
    assert r["top1"]["coverage"]["mean"] >= 0.9 - 0.04                           # conformal sets keep their coverage
    assert r["oracle"]["regret_obj"]["mean"] == pytest.approx(0.0, abs=1e-9)    # oracle defines the objective
    for v in r.values():
        assert v["regret_mean"]["mean"] >= -1e-9 and v["regret_obj"]["mean"] >= -1e-9
    # the premise of the paper: an economics-aware choice inside the set beats advice that ignores economics
    assert r["set_mean"]["regret_mean"]["mean"] < r["top1"]["regret_mean"]["mean"]
