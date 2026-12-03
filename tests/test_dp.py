"""Client-level DP-FedAvg, the RDP accountant and the membership audit."""
import math

import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from cropdss import dp
from cropdss import exp_privacy as ep
from cropdss import federated as fl
from tests.test_real_apy import make_csv


def test_clip_update_bounds_the_norm_and_keeps_the_direction():
    v = np.array([3.0, 4.0])
    c = dp.clip_update(v, 1.0)
    assert np.linalg.norm(c) == pytest.approx(1.0) and np.allclose(c / np.linalg.norm(c), v / 5.0)
    assert np.array_equal(dp.clip_update(v, 10.0), v)


def test_epsilon_matches_the_closed_form_and_is_monotone():
    sigma, rounds, delta = 2.0, 30, 1e-5
    closed = rounds / (2 * sigma ** 2) + math.sqrt(2 * rounds * math.log(1 / delta)) / sigma
    assert dp.epsilon(sigma, rounds, delta) == pytest.approx(closed, rel=0.01)
    assert dp.epsilon(4.0, rounds, delta) < dp.epsilon(2.0, rounds, delta) < dp.epsilon(1.0, rounds, delta)
    assert dp.epsilon(2.0, 10, delta) < dp.epsilon(2.0, 100, delta)
    assert dp.epsilon(2.0, 30, 1e-3) < dp.epsilon(2.0, 30, 1e-8)
    assert dp.epsilon(0.0, 30, delta) == float("inf")


def test_sigma_for_epsilon_inverts_the_accountant():
    for e in (1.0, 4.0, 16.0):
        s = dp.sigma_for_epsilon(e, 30, 1e-5)
        assert dp.epsilon(s, 30, 1e-5) <= e * 1.0001 and dp.epsilon(s * 0.98, 30, 1e-5) > e


def test_dp_fedavg_without_noise_or_clipping_equals_equal_weight_fedavg():
    g = np.random.default_rng(0)
    cl = []
    for _ in range(4):
        X = fl.add_intercept(g.normal(size=(50, 3)))
        cl.append((X, X @ np.array([1.0, -1.0, 0.5, 0.2]) + g.normal(0, 0.1, 50)))
    a = dp.dp_fedavg(cl, rounds=10, epochs=1, lr=0.1, lam=0.0, batch=16, clip=1e9, sigma=0.0, seed=3)
    b = fl.fedavg(cl, rounds=10, epochs=1, lr=0.1, lam=0.0, batch=16, seed=3)                       # equal client sizes -> equal weights
    assert np.allclose(a, b)


def test_aggregate_noise_has_standard_deviation_sigma_c_over_k():
    cl = [(np.zeros((5, 3)), np.zeros(5)) for _ in range(4)]                                        # every local update is exactly 0
    sigma, clip = 2.0, 0.5
    ws = np.array([dp.dp_fedavg(cl, rounds=1, epochs=1, lr=0.1, lam=0.0, batch=5, clip=clip, sigma=sigma, seed=s) for s in range(4000)])
    assert ws.std() == pytest.approx(sigma * clip / 4, rel=0.05) and abs(ws.mean()) < 0.01


def test_auc_matches_sklearn_and_handles_ties_and_extremes():
    g = np.random.default_rng(1)
    a, b = g.normal(0.3, 1, 300), g.normal(0, 1, 400)
    assert dp.auc_from_scores(a, b) == pytest.approx(roc_auc_score(np.r_[np.ones(300), np.zeros(400)], np.r_[a, b]), abs=1e-12)
    assert dp.auc_from_scores(np.ones(10), np.ones(12)) == pytest.approx(0.5)
    assert dp.auc_from_scores(np.array([5.0, 6.0]), np.array([1.0, 2.0])) == 1.0
    same = dp.membership_auc(g.normal(1, 1, 2000), g.normal(1, 1, 2000))
    assert 0.47 < same["auc"] < 0.53 and same["lo"] < same["auc"] < same["hi"]
    sep = dp.membership_auc(np.array([0.0, 0.1, 0.2]), np.array([1.0, 2.0, 3.0]))                   # members have low loss
    assert sep["auc"] == 1.0 and sep["advantage"] == 1.0


def test_audit_finds_leakage_in_the_positive_control_and_none_in_a_constant_predictor(tmp_path):
    p = make_csv(tmp_path, seed=2)
    m = ep.run(p, era=(2005, 2018), train_end=2013, test_years=(2016, 2017), n_repeats=3, rounds=8, epsilons=(8.0,))
    r = m["results"]
    assert r["positive_control_tree"]["auc"]["mean"] > 0.8                                          # the audit can detect memorisation
    assert 0.35 < r["persistence"]["auc"]["mean"] < 0.65                                             # exchangeable split: null AUC ~ 0.5
    assert r["dp_fedavg_eps8"]["epsilon"] <= 8.0 + 1e-6 and {"fedavg", "central", "dp_fedavg_eps8"} <= set(r)
