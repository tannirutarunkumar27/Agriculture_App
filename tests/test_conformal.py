"""Conformal core: coverage guarantee, monotonicity, edge cases, and the failure under shift."""
import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from cropdss import conformal as cf


def blobs(n, k=5, d=4, noise=1.0, seed=0, shift=0.0):
    rng = np.random.default_rng(seed)
    centers = np.random.default_rng(123).normal(0, 2.0, size=(k, d))        # fixed world
    y = rng.integers(0, k, size=n)
    X = centers[y] + rng.normal(0, noise, size=(n, d)) + shift
    return X, y


def draw_probs(seed, n_cal=300, n_test=3000, noise=1.5, test_shift=0.0, test_noise=None):
    Xtr, ytr = blobs(1500, noise=noise, seed=seed * 7 + 1)
    model = LogisticRegression(max_iter=2000).fit(Xtr, ytr)
    Xc, yc = blobs(n_cal, noise=noise, seed=seed * 7 + 2)
    Xt, yt = blobs(n_test, noise=test_noise or noise, seed=seed * 7 + 3, shift=test_shift)
    return model.predict_proba(Xc), yc, model.predict_proba(Xt), yt


@pytest.mark.parametrize("score", ["lac", "aps"])
@pytest.mark.parametrize("alpha", [0.05, 0.1, 0.2])
def test_marginal_coverage_guarantee_exchangeable(score, alpha):
    covs = []
    for seed in range(40):
        pc, yc, pt, yt = draw_probs(seed)
        sets = cf.SplitConformal(score).calibrate(pc, yc).predict_sets(pt, alpha)
        covs.append(cf.evaluate(sets, yt)["coverage"])
    mean = float(np.mean(covs))
    assert mean >= 1 - alpha - 0.01                       # guarantee (up to Monte-Carlo error)
    if score == "lac":
        assert mean <= 1 - alpha + 1 / 301 + 0.03         # LAC is not wildly conservative
    # APS (non-randomised) is conservative by design: only the lower bound is asserted


def test_smaller_alpha_gives_larger_nested_sets():
    pc, yc, pt, _ = draw_probs(0)
    cp = cf.SplitConformal("lac").calibrate(pc, yc)
    s05, s20 = cp.predict_sets(pt, 0.05), cp.predict_sets(pt, 0.20)
    assert (s05 >= s20).all() and s05.sum() > s20.sum()


def test_perfect_classifier_gives_singletons_with_full_coverage():
    y = np.repeat(np.arange(4), 50)
    probs = np.eye(4)[y]
    cp = cf.SplitConformal("lac").calibrate(probs, y)
    m = cf.evaluate(cp.predict_sets(probs, 0.1), y)
    assert m["coverage"] == 1.0 and m["mean_set_size"] == 1.0 and m["singleton_share"] == 1.0


def test_tiny_calibration_set_returns_full_sets():
    pc, yc, pt, yt = draw_probs(0, n_cal=5)
    cp = cf.SplitConformal("lac").calibrate(pc, yc)
    assert cp.threshold(0.05) == float("inf")             # (n+1)(1-a)/n > 1
    sets = cp.predict_sets(pt, 0.05)
    assert sets.all() and cf.evaluate(sets, yt)["coverage"] == 1.0


def test_quantile_level_matches_definition():
    scores = np.arange(1, 101) / 100.0                    # n = 100
    # level = ceil(101 * 0.9)/100 = 0.91 -> 91st smallest value
    assert cf.conformal_quantile(scores, 0.1) == pytest.approx(0.91)


def test_quantile_is_exact_order_statistic_and_float_safe():
    s = np.arange(1, 101) / 100.0
    assert cf.conformal_quantile(s, 0.05) == pytest.approx(0.96)    # ceil(101*0.95)=96 -> 96th value
    # n=99, alpha=0.01: (n+1)(1-a) = 99.0000000000000x must give k=99 (largest), not inf
    assert cf.conformal_quantile(np.arange(1, 100) / 99.0, 0.01) == pytest.approx(1.0)
    # n=98 would need k=99 > n -> only the full set is valid
    assert cf.conformal_quantile(np.arange(1, 99) / 98.0, 0.01) == float("inf")


def test_aps_scores_cumulative_and_tie_aware():
    p = np.array([[0.5, 0.3, 0.2], [0.4, 0.4, 0.2]])
    s = cf.aps_scores(p)
    assert s[0].tolist() == pytest.approx([0.5, 0.8, 1.0])
    assert s[1][2] == pytest.approx(1.0) and s[1][0] in (pytest.approx(0.4), pytest.approx(0.8))


def test_evaluate_hand_example_and_classwise_worst():
    sets = np.array([[1, 0, 0], [0, 1, 1], [0, 0, 1], [1, 1, 0]], dtype=bool)
    y = np.array([0, 0, 2, 1])
    m = cf.evaluate(sets, y)
    assert m["coverage"] == pytest.approx(3 / 4)          # sample 1 (label 0) not covered
    assert m["mean_set_size"] == pytest.approx(1.5)
    assert m["singleton_share"] == pytest.approx(0.5)
    assert m["worst_class_coverage"] == pytest.approx(0.5)   # class 0: 1 of 2 covered


def test_guarantee_breaks_under_covariate_shift_and_is_visible():
    """Documents the limit: calibrate clean, test shifted -> coverage falls below nominal."""
    alpha, drops = 0.1, []
    for seed in range(10):
        pc, yc, pt, yt = draw_probs(seed, test_shift=1.5, test_noise=2.5)
        sets = cf.SplitConformal("lac").calibrate(pc, yc).predict_sets(pt, alpha)
        drops.append(cf.evaluate(sets, yt)["coverage"])
    assert np.mean(drops) < 1 - alpha - 0.05


def test_recalibrating_on_shifted_data_restores_coverage():
    alpha, covs = 0.1, []
    for seed in range(20):
        Xtr, ytr = blobs(1500, noise=1.5, seed=seed * 5 + 1)
        model = LogisticRegression(max_iter=2000).fit(Xtr, ytr)
        Xc, yc = blobs(400, noise=2.5, seed=seed * 5 + 2, shift=1.5)     # calibrate in the shifted world
        Xt, yt = blobs(3000, noise=2.5, seed=seed * 5 + 3, shift=1.5)
        sets = cf.SplitConformal("lac").calibrate(model.predict_proba(Xc), yc).predict_sets(model.predict_proba(Xt), alpha)
        covs.append(cf.evaluate(sets, yt)["coverage"])
    assert np.mean(covs) >= 1 - alpha - 0.01


def test_input_validation():
    with pytest.raises(ValueError):
        cf.SplitConformal("nope")
    with pytest.raises(ValueError):
        cf.conformal_quantile(np.array([0.1, 0.2]), 1.5)
    with pytest.raises(ValueError):
        cf.lac_scores(np.array([0.1, 0.2]))
    with pytest.raises(ValueError):
        cf.lac_scores(np.array([[0.5, np.nan]]))
    with pytest.raises(RuntimeError):
        cf.SplitConformal().threshold(0.1)
