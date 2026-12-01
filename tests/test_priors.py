"""Soft priors: they never delete the true class, reduce to the base model at strength 0, and selection works."""
import numpy as np

from cropdss import priors as pr


def probs(n=200, k=5, seed=0):
    rng = np.random.default_rng(seed)
    p = rng.dirichlet(np.ones(k) * 0.5, size=n)
    return np.clip(p, 1e-6, 1)


def test_strength_zero_recovers_the_base_model():
    p = probs(); s = -np.abs(np.random.default_rng(1).normal(size=p.shape))
    p = p / p.sum(1, keepdims=True)
    np.testing.assert_allclose(pr.soft_margin(p, s, 0.0), p, atol=1e-9)
    np.testing.assert_allclose(pr.linear_pool(p, s, 0.0), p, atol=1e-12)
    np.testing.assert_allclose(pr.logit_adjust(p, np.full(5, 0.2), 0.0), p, atol=1e-9)


def test_outputs_are_probability_distributions():
    p = probs(); p = p / p.sum(1, keepdims=True); s = -np.abs(np.random.default_rng(2).normal(size=p.shape))
    for out in (pr.soft_margin(p, s, 1.0), pr.linear_pool(p, s, 0.3), pr.logit_adjust(p, np.array([.5, .2, .1, .1, .1]), 1.0)):
        assert np.allclose(out.sum(1), 1.0) and (out >= 0).all()


def test_prior_score_is_capped_neutral_for_missing_and_smoothed():
    m = np.array([[[1.0, np.nan], [0.0, 0.0], [0.5, 1.0]]])               # crops x features
    s = pr.prior_score(m, alpha=0.05, cap=3.0)
    assert s.shape == (1, 3) and s[0, 0] == 0.0                            # perfect + uncovered -> neutral (log 1 = 0)
    assert s[0, 1] == -3.0                                                 # two zero margins: 2*log(.05/1.05) = -6.1 -> capped
    assert -1.0 < s[0, 2] < 0                                              # one half margin: log(.55/1.05) = -.65
    assert (s <= 0).all()


def test_soft_prior_shifts_log_odds_by_at_most_lambda_times_cap_and_pooling_keeps_a_floor():
    """Bound: |change in log-odds between two classes| <= lambda * cap, so a base model whose gap exceeds
    lambda * cap always wins, however wrong the prior. (A hard mask has no such bound: it deletes the class.)"""
    cap, lam = 3.0, 1.0
    p = np.array([[0.98, 0.01, 0.01]]); s = np.array([[-cap, 0.0, 0.0]])        # prior wrongly punishes class 0 maximally
    soft = pr.soft_margin(p, s, lam)
    assert np.log(0.98 / 0.01) > lam * cap                                     # gap 4.58 nats > 3
    expected = 0.98 * np.exp(-cap) / (0.98 * np.exp(-cap) + 0.02)               # = 0.7093
    assert soft.argmax() == 0 and abs(soft[0, 0] - expected) < 1e-9
    shift = (np.log(soft[0, 0] / soft[0, 1])) - np.log(0.98 / 0.01)
    assert abs(shift + lam * cap) < 1e-9                                       # exactly the maximal penalty, no more
    rng = np.random.default_rng(0)
    for _ in range(50):                                                        # the bound holds for random priors in [-cap, 0]
        pp = rng.dirichlet(np.ones(4), size=1); ss = -rng.uniform(0, cap, size=(1, 4))
        out = pr.soft_margin(pp, ss, lam)
        d = np.log(out[0] / out[0][::-1]) - np.log(pp[0] / pp[0][::-1])
        assert np.abs(d).max() <= lam * cap + 1e-9
    pooled = pr.linear_pool(np.array([[0.90, 0.05, 0.05]]), np.array([[-cap, 0.0, 0.0]]), 0.3)
    assert pooled[0, 0] >= (1 - 0.3) * 0.90 - 1e-12                            # linear pooling floor: >= (1-w) p_true


def test_logit_adjust_boosts_rare_classes():
    p = np.array([[0.5, 0.5]]); freq = np.array([0.9, 0.1])
    assert pr.logit_adjust(p, freq, 1.0)[0, 1] > 0.8 and pr.logit_adjust(p, freq, 0.0)[0, 1] == 0.5


def test_balanced_logloss_weights_classes_equally():
    y = np.array([0] * 9 + [1]); p = np.tile([0.9, 0.1], (10, 1)); p[9] = [0.9, 0.1]     # the single class-1 row is badly predicted
    plain = float(-np.log(p[np.arange(10), y]).mean())
    assert pr.balanced_logloss(p, y) > plain                                # rare class counts as much as the 9 common rows


def test_choose_strength_picks_zero_for_a_useless_prior_and_positive_for_a_helpful_one():
    rng = np.random.default_rng(0); n, k = 600, 4
    y = rng.integers(0, k, n)
    base = np.full((n, k), 0.25); base[np.arange(n), y] += 0.05; base /= base.sum(1, keepdims=True)    # weak base model
    good = np.where(np.arange(k)[None, :] == y[:, None], 0.0, -2.0)        # prior that knows the truth
    junk = rng.normal(size=(n, k)); junk = -np.abs(junk)                   # prior independent of the label
    grid = [0.0, 0.25, 0.5, 1.0]
    assert pr.choose_strength(lambda p, g: pr.soft_margin(p, good, g), grid, base, y) > 0
    assert pr.choose_strength(lambda p, g: pr.soft_margin(p, junk, g), grid, base, y) == 0.0
