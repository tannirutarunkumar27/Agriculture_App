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


# ----------------------------------------------------------------------------- nonempty + randomised APS
def test_ensure_nonempty_never_returns_empty_and_only_adds_the_argmax():
    pc, yc, pt, yt = draw_probs(3)
    plain = cf.SplitConformal("lac").calibrate(pc, yc)
    fixed = cf.SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc)
    for alpha in (0.01, 0.05, 0.2):
        a, b = plain.predict_sets(pt, alpha), fixed.predict_sets(pt, alpha)
        assert b.any(axis=1).all()                                  # no empty answers
        assert (b >= a).all()                                       # superset: coverage can only rise
        added = b & ~a
        assert (added.sum(axis=1) <= 1).all()                       # at most one class added ...
        assert (pt.argmax(1)[added.any(axis=1)] == added[added.any(axis=1)].argmax(1)).all()   # ... the argmax
        assert cf.evaluate(b, yt)["coverage"] >= cf.evaluate(a, yt)["coverage"]


def test_empty_sets_occur_with_saturated_probabilities_without_the_fix():
    """Mechanism seen with random forests: >90 % of calibration samples have p_y == 1.0 exactly, so the
    LAC threshold is 0 and any test sample whose top probability is < 1.0 receives an EMPTY set."""
    rng = np.random.default_rng(0)
    n, k = 4000, 6
    y = rng.integers(0, k, n)
    probs = np.full((n, k), 0.0); probs[np.arange(n), y] = 1.0              # saturated and right
    unsure = rng.random(n) < 0.06                                          # 6 % less confident (still right)
    probs[unsure] = 0.06; probs[np.flatnonzero(unsure), y[unsure]] = 0.70
    probs /= probs.sum(1, keepdims=True)
    half = n // 2
    cp = cf.SplitConformal("lac").calibrate(probs[:half], y[:half])
    assert cp.threshold(0.10) == 0.0                                       # threshold collapses to 0
    plain = cp.predict_sets(probs[half:], 0.10)
    fixed = cf.SplitConformal("lac", ensure_nonempty=True).calibrate(probs[:half], y[:half]).predict_sets(probs[half:], 0.10)
    assert (~plain.any(axis=1)).mean() > 0.03                              # empty answers exist
    assert fixed.any(axis=1).all()                                         # and the fix removes them
    assert cf.evaluate(fixed, y[half:])["coverage"] > cf.evaluate(plain, y[half:])["coverage"]


def test_nonrandomised_aps_is_degenerate_on_saturated_probabilities():
    """Documents why plain APS is not used in the experiments: every score ties at 1.0."""
    y = np.repeat(np.arange(5), 40)
    probs = np.eye(5)[y]
    sets = cf.SplitConformal("aps").calibrate(probs, y).predict_sets(probs, 0.1)
    assert sets.all()                                                     # the full set for everyone


@pytest.mark.parametrize("alpha", [0.05, 0.1, 0.2])
def test_randomised_aps_has_near_exact_marginal_coverage(alpha):
    covs = []
    for seed in range(40):
        pc, yc, pt, yt = draw_probs(seed)
        cp = cf.SplitConformal("aps_rand", seed=seed).calibrate(pc, yc)
        covs.append(cf.evaluate(cp.predict_sets(pt, alpha), yt)["coverage"])
    mean = float(np.mean(covs))
    assert 1 - alpha - 0.012 <= mean <= 1 - alpha + 1 / 301 + 0.03        # exact, unlike non-randomised APS


def test_randomised_aps_on_saturated_probs_is_not_degenerate_with_nonempty():
    y = np.repeat(np.arange(5), 60)
    probs = np.eye(5)[y]
    cp = cf.SplitConformal("aps_rand", ensure_nonempty=True, seed=0).calibrate(probs, y)
    m = cf.evaluate(cp.predict_sets(probs, 0.1), y)
    assert m["coverage"] == 1.0 and m["mean_set_size"] == pytest.approx(1.0)


def test_randomised_scores_are_reproducible_by_seed():
    pc, yc, pt, _ = draw_probs(1)
    a = cf.SplitConformal("aps_rand", seed=7).calibrate(pc, yc).predict_sets(pt, 0.1)
    b = cf.SplitConformal("aps_rand", seed=7).calibrate(pc, yc).predict_sets(pt, 0.1)
    assert (a == b).all()


# ----------------------------------------------------------------------------- class-conditional (Mondrian)
def hetero_probs(seed, n_cal=1200, n_test=5000, alpha_noise=(0.8, 0.8, 0.8, 3.0)):
    """4 classes; class 3 is much noisier (hard). Returns probs/labels for calibration and test."""
    k, d = 4, 4
    centers = np.random.default_rng(7).normal(0, 2.0, size=(k, d))
    def draw(n, s):
        rng = np.random.default_rng(s)
        y = rng.integers(0, k, n)
        X = centers[y] + rng.normal(0, 1, (n, d)) * np.array(alpha_noise)[y][:, None]
        return X, y
    Xtr, ytr = draw(3000, seed * 11 + 1)
    model = LogisticRegression(max_iter=3000).fit(Xtr, ytr)
    Xc, yc = draw(n_cal, seed * 11 + 2); Xt, yt = draw(n_test, seed * 11 + 3)
    return model.predict_proba(Xc), yc, model.predict_proba(Xt), yt


def per_class_cov(sets, y, k=4):
    return np.array([sets[y == c, c].mean() for c in range(k)])


def test_class_conditional_controls_every_class_while_marginal_leaves_the_hard_class_exposed():
    alpha = 0.1
    marg, cc = [], []
    for seed in range(25):
        pc, yc, pt, yt = hetero_probs(seed)
        marg.append(per_class_cov(cf.SplitConformal("lac").calibrate(pc, yc).predict_sets(pt, alpha), yt))
        cc.append(per_class_cov(cf.ClassConditionalConformal("lac").calibrate(pc, yc).predict_sets(pt, alpha), yt))
    marg, cc = np.mean(marg, axis=0), np.mean(cc, axis=0)
    assert (cc >= 1 - alpha - 0.02).all()                 # guarantee holds for EVERY class (up to Monte-Carlo error)
    assert marg.min() < 1 - alpha - 0.10                  # marginal conformal under-covers the hard class badly
    assert cc.min() > marg.min() + 0.10                   # and class-conditional repairs it


def test_class_conditional_threshold_is_inf_when_a_class_has_too_few_calibration_samples():
    pc, yc, pt, yt = hetero_probs(0, n_cal=400)
    keep = yc != 3                                         # class 3 absent from calibration
    cp = cf.ClassConditionalConformal("lac").calibrate(pc[keep], yc[keep])
    th = cp.thresholds(0.1)
    assert th[3] == float("inf") and np.isfinite(th[:3]).all()
    assert cp.predict_sets(pt, 0.1)[:, 3].all()            # class 3 always included (conservative, valid)


def test_class_conditional_nonempty_randomised_and_validation():
    pc, yc, pt, yt = hetero_probs(1)
    s = cf.ClassConditionalConformal("aps_rand", ensure_nonempty=True, seed=0).calibrate(pc, yc).predict_sets(pt, 0.1)
    assert s.any(axis=1).all() and per_class_cov(s, yt).min() > 0.8
    with pytest.raises(ValueError):
        cf.ClassConditionalConformal("aps")
    with pytest.raises(RuntimeError):
        cf.ClassConditionalConformal().thresholds(0.1)
