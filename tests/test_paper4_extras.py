import numpy as np

from cropdss import exp_paper4_extras as e
from cropdss import ope
from cropdss.bandit import ArmwiseRidge


def test_default_discount_is_unchanged_and_discount_forgets():
    phi = np.array([1.0, 0.5])
    plain, disc = ArmwiseRidge(2, 2, 1.0), ArmwiseRidge(2, 2, 1.0, discount=0.5)
    for m in (plain, disc):
        for _ in range(10):
            m.observe(0, phi, 1.0)
        m.flush()
        for _ in range(10):
            m.observe(0, phi, -1.0)
        m.flush()
    # same data, but the discounted model leans on the recent (negative) season
    assert disc.theta()[0] @ phi < plain.theta()[0] @ phi
    assert np.allclose(plain.A[0], np.eye(2) + 20 * np.outer(phi, phi))


def test_estimate_propensities_valid_distribution_and_support():
    rng = np.random.default_rng(0)
    n, k = 3000, 4
    belief = rng.normal(size=(n, k))
    z = np.exp(belief * 2.0)
    sets = np.ones((n, k), dtype=bool)
    sets[:, 3] = False
    z = z * sets
    b = z / z.sum(axis=1, keepdims=True)
    actions = np.array([rng.choice(k, p=b[i]) for i in range(n)])
    est = ope.estimate_propensities(belief[:2000], actions[:2000], belief[2000:], sets[2000:], k)
    assert np.allclose(est.sum(axis=1), 1) and (est[:, 3] == 0).all() and (est[sets[2000:]] >= 0.02 / 1.1).all()
    assert np.abs(est - b[2000:]).mean() < 0.06            # recovers the softmax logging policy


def test_extras_run_structure():
    m = e.run(n_repeats=2, horizon=600, log_sizes=(1000,), discounts=(1.0, 0.7), compliances=(1.0, 0.3), multipliers=(0.8, 1.0))
    r = m["results"]
    assert "propensity/temp0.05/n1000/top1/ips/estimated" in r and "drift/linucb_set_discount0.7" in r
    assert "compliance/c0.3/linucb_set_taken" in r and r["cost_rank/multiplier1.0"]["same_choice_as_multiplier1"]["mean"] == 1.0
    assert r["compliance/c0.3/linucb_set_taken"]["infeasible_choice_share"]["mean"] == 0.0     # recommendations stay in the set


def test_propensity_learners_and_calibrated_fallback():
    import numpy as np

    from cropdss import ope

    rng = np.random.default_rng(0)
    X = rng.normal(size=(600, 3))
    a = (X[:, 0] > 0).astype(int) + 2 * (X[:, 1] > 1.2)
    a[:2] = 3                                   # action 3 has < 3 rows: 3-fold calibration is impossible, must fall back instead of raising
    allowed = np.ones((50, 4), bool)
    for m in ("logit", "gbt", "gbt_reg", "gbt_cal"):
        P = ope.estimate_propensities(X, a, X[:50], allowed, 4, min_prob=0.05, model=m)
        assert P.shape == (50, 4) and np.allclose(P.sum(axis=1), 1) and (P >= 0.05 / 1.2 - 1e-9).all()
