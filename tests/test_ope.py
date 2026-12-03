"""Off-policy evaluation: estimator properties on a toy bandit with known truth, diagnostics, and the synthetic study's claims."""
import numpy as np
import pytest

from cropdss import exp_ope as eo
from cropdss import ope


def _toy(n=200_000, seed=0, b=(0.5, 0.3, 0.2), pi=(0.1, 0.2, 0.7), mu=(1.0, 2.0, 3.0)):
    g = np.random.default_rng(seed)
    b, pi, mu = np.array(b), np.array(pi), np.array(mu)
    actions = g.choice(3, size=n, p=b)
    r = mu[actions] + g.normal(0, 1, n)
    return actions, r, np.tile(b, (n, 1)), np.tile(pi, (n, 1)), mu, float(pi @ mu)


def test_ips_snips_are_unbiased_with_known_propensities():
    a, r, B, PI, mu, truth = _toy()
    w = ope.importance_weights(PI, B[np.arange(len(a)), a], a)
    assert ope.ips(r, w) == pytest.approx(truth, abs=0.03)
    assert ope.snips(r, w) == pytest.approx(truth, abs=0.03)
    assert ope.ips_clipped(r, w, clip=1000.0) == pytest.approx(ope.ips(r, w))
    assert ope.ips_clipped(r, w, clip=1.0) < ope.ips(r, w)                           # clipping the large weights biases downwards here


def test_doubly_robust_is_right_if_either_the_reward_model_or_the_propensities_are_right():
    a, r, B, PI, mu, truth = _toy()
    n = len(a)
    bl = B[np.arange(n), a]
    q_bad = np.zeros((n, 3))                                                         # wrong reward model, right propensities
    w_right = ope.importance_weights(PI, bl, a)
    assert ope.direct_method(PI, q_bad) == 0.0                                       # DM with the wrong model is useless
    assert ope.doubly_robust(PI, q_bad, r, a, w_right) == pytest.approx(truth, abs=0.03)
    q_good = np.tile(mu, (n, 1))                                                     # right reward model, wrong propensities
    w_wrong = ope.importance_weights(PI, np.full(n, 1 / 3), a)
    assert ope.doubly_robust(PI, q_good, r, a, w_wrong) == pytest.approx(truth, abs=0.03)
    assert ope.ips(r, w_wrong) != pytest.approx(truth, abs=0.1)                      # IPS alone fails with wrong propensities


def test_support_gap_ess_and_the_evaluable_gate_by_hand():
    pi = np.array([[0.0, 1.0, 0.0], [0.5, 0.5, 0.0]])
    b = np.array([[0.5, 0.0, 0.5], [0.5, 0.5, 0.0]])
    assert ope.support_gap(pi, b) == pytest.approx((1.0 + 0.0) / 2)
    assert not ope.evaluable(pi, b) and ope.evaluable(pi[1:], b[1:])
    assert ope.effective_sample_size(np.ones(100)) == pytest.approx(100.0)
    assert ope.effective_sample_size(np.array([100.0] + [0.01] * 99)) < 1.1
    w = ope.importance_weights(np.array([[0.0, 1.0]]), np.array([1e-12]), np.array([0]))
    assert w.tolist() == [0.0]                                                       # zero target mass on the logged action


def test_clustered_interval_is_wider_when_decisions_share_a_season_effect():
    g = np.random.default_rng(1)
    n_cl, per = 20, 50
    clusters = np.repeat(np.arange(n_cl), per)
    v = g.normal(0, 1, n_cl)[clusters] + g.normal(0, 0.1, n_cl * per)
    lo1, hi1 = ope.interval(v)
    lo2, hi2 = ope.interval(v, clusters=clusters)
    assert (hi2 - lo2) > 3 * (hi1 - lo1)
    with pytest.raises(ValueError):
        ope.interval(v, level=0.9)


def test_study_is_deterministic_and_reproduces_the_main_claims():
    kw = dict(n_repeats=6, log_sizes=(4000,), temps=(0.05,))
    a, b = eo.run(**kw), eo.run(**kw)
    assert a["results"] == b["results"]
    res = a["results"]["temp_0.05"]["n_log_4000"]
    # (1) a misspecified reward model biases DM; DR repairs it (exact propensities)
    c = res["constant"]
    assert c["top1"]["dr"]["rmse"] < c["top1"]["dm"]["rmse"] and c["uniform_set"]["dr"]["rmse"] < c["uniform_set"]["dm"]["rmse"]
    # (2) policies that stay inside the logging support are estimated within the sampling noise
    r = res["ridge"]
    for t in ("top1", "set_belief", "uniform_set"):
        assert r[t]["support_gap"] == 0.0 and abs(r[t]["dr"]["bias"]["mean"]) < 0.05
    # (3) a policy that leaves the support is NOT estimable: large gap, large error for every estimator, and the gate refuses it
    p = r["price_only"]
    assert p["support_gap"] > 0.3
    assert all(abs(p[e]["bias"]["mean"]) > 0.1 for e in ("dm", "ips", "dr"))
