"""Reference-faithful CP-MDA ports (logic from the authors' regression code; classification analogue with LAC)."""
import numpy as np

from cropdss import conformal as cf
from cropdss import mask_conformal as mc
from cropdss import missing_models as mm
from cropdss.missingness import mcar
from tests.test_missing_models import blobs


def test_reference_quantile_matches_numpy_and_returns_inf_when_level_exceeds_one():
    s = np.arange(1.0, 21.0)
    n, alpha = 20, 0.1
    assert mc.reference_quantile(s, alpha) == np.quantile(s, (1 - alpha) * (1 + 1 / n))
    assert mc.reference_quantile(np.arange(5.0), 0.05) == float("inf")          # (0.95)(1.2) = 1.14 > 1
    assert mc.reference_quantile(np.array([]), 0.1) == float("inf")


class _Recorder:
    """Stub model: records which rows/masks it is asked to score; probability depends on the observed feature count."""
    def __init__(self, n_classes=3):
        self.calls, self.k = [], n_classes
    def __call__(self, X, mask):
        self.calls.append((np.asarray(X).copy(), np.asarray(mask).copy()))
        p = np.full((len(X), self.k), 0.1)
        p[:, 0] = 0.8
        return p


def test_exact_keeps_only_rows_whose_missing_set_is_included_in_the_test_pattern():
    X_cal = np.arange(40.0).reshape(10, 4)
    mask_cal = np.zeros((10, 4), dtype=bool)
    mask_cal[0, 0] = mask_cal[1, 1] = mask_cal[2, [0, 1]] = True                   # rows 0,1,2 incomplete
    y = np.zeros(10, dtype=int)
    test_mask = np.array([[True, False, False, False]])                            # test misses feature 0 only
    rec = _Recorder()
    mc.cp_mda_exact_ref_sets(rec, X_cal, mask_cal, y, np.zeros((1, 4)), test_mask, 0.2)
    Xk, mk = rec.calls[0]                                                           # calibration call comes first
    kept = set(Xk[:, 0].astype(int) // 4)                                           # row index = first value // 4
    assert kept == {0, 3, 4, 5, 6, 7, 8, 9}                                         # row 0 ({0}) and the 7 complete ones; NOT 1 ({1}) or 2 ({0,1})
    assert (mk == test_mask[0]).all()                                               # re-masked to the test pattern


def test_exact_without_qualifying_rows_returns_the_full_set():
    X = np.zeros((6, 3)); y = np.zeros(6, dtype=int)
    mask_cal = np.ones((6, 3), dtype=bool)                                          # every calibration row misses everything
    s = mc.cp_mda_exact_ref_sets(_Recorder(), X, mask_cal, y, np.zeros((2, 3)), np.zeros((2, 3), dtype=bool), 0.1)
    assert s.all()


def test_nested_masks_every_calibration_row_by_the_union_and_uses_all_rows():
    X_cal = np.arange(24.0).reshape(6, 4)
    mask_cal = np.zeros((6, 4), dtype=bool); mask_cal[1, 1] = True
    rec = _Recorder()
    mc.cp_mda_nested_ref_sets(rec, X_cal, mask_cal, np.zeros(6, dtype=int), np.zeros((1, 4)),
                              np.array([[False, False, True, False]]), 0.2)
    Xk, mk = rec.calls[0]
    assert len(Xk) == 6                                                             # no row selection
    assert (mk[:, 2]).all() and mk[1, 1] and not mk[0, 1] and not mk[1, 0]          # union = own mask | test pattern


def test_with_complete_calibration_rows_exact_nested_and_the_old_exact_coincide():
    alpha = 0.1
    Xtr, ytr = blobs(1200, noise=1.4, seed=1); Xc, yc = blobs(300, noise=1.4, seed=2); Xt, _ = blobs(400, noise=1.4, seed=3)
    pipe = mm.MissingPipeline("native_aug", "rf", seed=0).fit(Xtr, ytr)
    mask = mcar(Xt, 0.4, rng=4)
    none = np.zeros(Xc.shape, dtype=bool)
    a = mc.cp_mda_exact_ref_sets(pipe.predict_proba, Xc, none, yc, Xt, mask, alpha, quantile="ceil")
    b = mc.cp_mda_nested_ref_sets(pipe.predict_proba, Xc, none, yc, Xt, mask, alpha, quantile="ceil")
    c = mc.cp_mda_exact_sets(pipe.predict_proba, Xc, yc, Xt, mask, alpha)
    assert (a == b).all() and (a == c).all()


def test_both_are_valid_per_missing_count_bucket_with_naturally_incomplete_calibration_data():
    alpha = 0.1
    Xtr, ytr = blobs(1500, noise=1.4, seed=1); Xc, yc = blobs(900, noise=1.4, seed=2); Xt, yt = blobs(3000, noise=1.4, seed=3)
    pipe = mm.MissingPipeline("native_aug", "rf", seed=0).fit(Xtr, ytr)
    mcal, mte = mcar(Xc, 0.3, rng=5), mcar(Xt, 0.3, rng=6)                          # natural MCAR masks on BOTH sides
    bucket = cf.missing_count_bucket(mte, cap=5)
    big = [b for b in np.unique(bucket) if (bucket == b).sum() >= 150]
    cov = lambda S, b: S[bucket == b][np.arange((bucket == b).sum()), yt[bucket == b]].mean()
    ex = mc.cp_mda_exact_ref_sets(pipe.predict_proba, Xc, mcal, yc, Xt, mte, alpha)
    ne = mc.cp_mda_nested_ref_sets(pipe.predict_proba, Xc, mcal, yc, Xt, mte, alpha)
    assert len(big) >= 3
    assert all(cov(ex, b) >= 1 - alpha - 0.05 for b in big)
    assert all(cov(ne, b) >= 1 - alpha - 0.03 for b in big)
    assert ne.sum() >= ex.sum() * 0.97                                              # Nested (more masking) is not smaller than Exact
    assert ex.any(axis=1).all() and ne.any(axis=1).all()
