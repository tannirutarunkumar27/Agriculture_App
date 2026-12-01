"""Group-conditional (missing-count) and CP-MDA-Exact conformal."""
import numpy as np
import pytest

from cropdss import conformal as cf
from cropdss import mask_conformal as mc
from cropdss import missing_models as mm
from cropdss.missingness import mcar_heterogeneous
from tests.test_missing_models import blobs


def test_missing_count_bucket_caps():
    m = np.array([[0, 0, 0, 0, 0], [1, 0, 0, 0, 0], [1, 1, 1, 0, 0], [1, 1, 1, 1, 1]], dtype=bool)
    assert cf.missing_count_bucket(m, cap=3).tolist() == [0, 1, 3, 3]


def _two_group_probs(seed, n_cal=1500, n_test=6000):
    """Group 0 easy, group 1 hard (very noisy inputs) with probs from ONE model trained on mixed data."""
    from sklearn.linear_model import LogisticRegression
    centers = np.random.default_rng(5).normal(0, 2.5, (4, 4))
    def draw(n, s):
        rng = np.random.default_rng(s); y = rng.integers(0, 4, n); g = rng.integers(0, 2, n)
        X = centers[y] + rng.normal(0, 1, (n, 4)) * np.where(g == 1, 3.0, 0.7)[:, None]
        return X, y, g
    Xtr, ytr, _ = draw(4000, seed * 3 + 1)
    model = LogisticRegression(max_iter=3000).fit(Xtr, ytr)
    Xc, yc, gc = draw(n_cal, seed * 3 + 2); Xt, yt, gt = draw(n_test, seed * 3 + 3)
    return model.predict_proba(Xc), yc, gc, model.predict_proba(Xt), yt, gt


def test_group_conditional_covers_every_group_while_marginal_misses_the_hard_one():
    alpha, marg, grp = 0.1, [], []
    for seed in range(20):
        pc, yc, gc, pt, yt, gt = _two_group_probs(seed)
        sm = cf.SplitConformal("lac").calibrate(pc, yc).predict_sets(pt, alpha)
        sg = cf.GroupConditionalConformal().calibrate(pc, yc, gc).predict_sets(pt, gt, alpha)
        marg.append([sm[gt == g, :][np.arange((gt == g).sum()), yt[gt == g]].mean() for g in (0, 1)])
        grp.append([sg[gt == g, :][np.arange((gt == g).sum()), yt[gt == g]].mean() for g in (0, 1)])
    marg, grp = np.mean(marg, axis=0), np.mean(grp, axis=0)
    assert (grp >= 1 - alpha - 0.02).all()                       # conditional guarantee in BOTH groups
    assert marg.min() < 1 - alpha - 0.05                          # marginal calibration under-covers the hard group


def test_group_conditional_unseen_or_tiny_group_gets_full_set():
    pc, yc, gc, pt, yt, gt = _two_group_probs(0, n_cal=300)
    keep = (gc == 0) | (np.arange(len(gc)) < 4)                   # group 1 left with at most 4 calibration rows
    cp = cf.GroupConditionalConformal().calibrate(pc[keep], yc[keep], gc[keep])
    th = cp.thresholds(0.1)
    assert th[1] == float("inf") and np.isfinite(th[0])
    s = cp.predict_sets(pt[:50], np.full(50, 9), 0.1)             # a group never seen in calibration
    assert s.all()
    with pytest.raises(RuntimeError):
        cf.GroupConditionalConformal().thresholds(0.1)


def test_group_conditional_nonempty():
    pc, yc, gc, pt, yt, gt = _two_group_probs(1)
    s = cf.GroupConditionalConformal(ensure_nonempty=True).calibrate(pc, yc, gc).predict_sets(pt, gt, 0.1)
    assert s.any(axis=1).all()


def test_cp_mda_exact_is_mask_conditionally_valid_while_clean_calibration_is_not():
    alpha = 0.1
    Xtr, ytr = blobs(1500, noise=1.4, seed=1)
    Xc, yc = blobs(700, noise=1.4, seed=2)
    Xt, yt = blobs(3500, noise=1.4, seed=3)
    pipe = mm.MissingPipeline("native_aug", "rf", seed=0).fit(Xtr, ytr)
    mask = mcar_heterogeneous(Xt, 0.7, rng=4)
    exact = mc.cp_mda_exact_sets(pipe.predict_proba, Xc, yc, Xt, mask, alpha)
    clean = cf.SplitConformal("lac", ensure_nonempty=True).calibrate(pipe.predict_proba(Xc), yc).predict_sets(
        pipe.predict_proba(Xt, mask), alpha)
    bucket = cf.missing_count_bucket(mask, cap=5)
    cov = lambda S, b: S[bucket == b][np.arange((bucket == b).sum()), yt[bucket == b]].mean()
    big = [b for b in np.unique(bucket) if (bucket == b).sum() >= 150]
    assert len(big) >= 4
    assert all(cov(exact, b) >= 1 - alpha - 0.05 for b in big)                    # valid for every missing-count bucket
    assert min(cov(clean, b) for b in big) < 1 - alpha - 0.06                    # clean calibration fails somewhere
    assert exact.any(axis=1).all()


def test_cp_mda_exact_returns_full_sets_when_calibration_is_tiny_and_covers_all_rows():
    Xtr, ytr = blobs(600, seed=1); Xc, yc = blobs(8, seed=2); Xt, yt = blobs(200, seed=3)
    pipe = mm.MissingPipeline("native_aug", "rf").fit(Xtr, ytr)
    mask = mcar_heterogeneous(Xt, 0.5, rng=0)
    s = mc.cp_mda_exact_sets(pipe.predict_proba, Xc, yc, Xt, mask, 0.05)
    assert s.shape == (200, 5) and s.all()                                         # n=8 < 1/alpha-1 -> inf threshold


def test_missing_fraction_bucket_bins():
    m = np.zeros((6, 8), dtype=bool)
    m[1, :1] = True      # 1/8  = .125 -> bin 1
    m[2, :2] = True      # 2/8  = .25  -> bin 1 (upper edge inclusive)
    m[3, :4] = True      # .5          -> bin 2
    m[4, :6] = True      # .75         -> bin 3
    m[5, :] = True       # 1.0         -> bin 4
    assert cf.missing_fraction_bucket(m, 4).tolist() == [0, 1, 1, 2, 3, 4]
    assert cf.missing_fraction_bucket(np.zeros((3, 64), dtype=bool)).tolist() == [0, 0, 0]


def test_cp_mda_nested_is_valid_and_conservative_relative_to_exact_when_the_sampler_matches():
    from cropdss.missingness import mcar
    alpha = 0.1
    Xtr, ytr = blobs(1500, noise=1.4, seed=1); Xc, yc = blobs(700, noise=1.4, seed=2); Xt, yt = blobs(3000, noise=1.4, seed=3)
    pipe = mm.MissingPipeline("native_aug", "rf", seed=0).fit(Xtr, ytr)
    mask = mcar(Xt, 0.4, rng=4)
    nested = mc.cp_mda_nested_sets(pipe.predict_proba, Xc, yc, Xt, mask, alpha, lambda X, g: mcar(X, 0.4, g), n_aug=15, rng=0)
    exact = mc.cp_mda_exact_sets(pipe.predict_proba, Xc, yc, Xt, mask, alpha)
    bucket = cf.missing_count_bucket(mask, cap=5)
    cov = lambda S, b: S[bucket == b][np.arange((bucket == b).sum()), yt[bucket == b]].mean()
    big = [b for b in np.unique(bucket) if (bucket == b).sum() >= 150]
    assert len(big) >= 3
    assert all(cov(nested, b) >= 1 - alpha - 0.04 for b in big)                 # valid in every missing-count bucket
    assert nested.sum() >= exact.sum() * 0.95                                    # conservative: not smaller than Exact (up to noise)
    assert nested.any(axis=1).all()


def test_cp_mda_nested_uses_only_superset_masks_and_falls_back_to_full_sets():
    Xtr, ytr = blobs(500, seed=1); Xc, yc = blobs(8, seed=2); Xt, yt = blobs(60, seed=3)
    pipe = mm.MissingPipeline("native_aug", "rf").fit(Xtr, ytr)
    mask = mcar_heterogeneous(Xt, 0.6, rng=0)
    s = mc.cp_mda_nested_sets(pipe.predict_proba, Xc, yc, Xt, mask, 0.05, lambda X, g: mcar_heterogeneous(X, 0.5, g), n_aug=2, rng=0)
    assert s.shape == (60, 5)
    # a pattern with MANY missing features has few superset masks among 16 augmented rows -> infinite threshold -> full set
    heavy = mask.sum(axis=1) >= 4
    assert heavy.any() and s[heavy].all()
