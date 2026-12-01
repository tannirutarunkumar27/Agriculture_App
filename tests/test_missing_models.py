"""Model-side missing-value handling: augmentation, pipelines, and the benefit of masked training."""
import numpy as np
import pytest

from cropdss import missing_models as mm
from cropdss.missingness import mcar, mcar_heterogeneous


def blobs(n, k=5, d=6, noise=1.0, seed=0):
    centers = np.random.default_rng(11).normal(0, 3.0, size=(k, d))
    rng = np.random.default_rng(seed)
    y = rng.integers(0, k, n)
    return centers[y] + rng.normal(0, noise, (n, d)), y


def test_augment_structure_and_rate_bounds():
    X, y = blobs(200)
    Xa, ma, ya = mm.augment(X, y, rng=0, copies=3, max_rate=0.5)
    assert Xa.shape == (800, 6) and ma.shape == (800, 6) and ya.shape == (800,)
    assert not ma[:200].any() and (Xa[:200] == X).all()                       # clean block first, untouched
    for c in range(1, 4):
        blk = ma[200 * c: 200 * (c + 1)]
        assert 0.15 < blk.mean() < 0.35                                       # mean rate ~ max_rate / 2
        assert (Xa[200 * c: 200 * (c + 1)] == X).all()                        # values kept; mask carries missingness
    assert (ya == np.tile(y, 4)).all()
    Xb, mb, _ = mm.augment(X, y, rng=0, copies=3, max_rate=0.5)
    assert (mb == ma).all()                                                    # reproducible


def test_mcar_heterogeneous_has_per_row_variation():
    X = np.zeros((4000, 7))
    h, u = mcar_heterogeneous(X, 0.6, rng=1), mcar(X, 0.3, rng=1)
    assert abs(h.mean() - 0.3) < 0.02                                          # mean of U(0, .6) = .3
    # row-fraction variance, d=7: MCAR(.3) = .3*.7/7 = .0300; U(0,.6): E[r(1-r)]/7 + Var(r) = .0257 + .0300 = .0557  (ratio ~1.86)
    assert h.mean(axis=1).var() > 1.5 * u.mean(axis=1).var()                   # clearly more per-row spread than plain MCAR


@pytest.mark.parametrize("strategy", mm.STRATEGIES)
@pytest.mark.parametrize("base", ["rf", "xgb"])
def test_every_pipeline_fits_and_predicts_probabilities(strategy, base):
    X, y = blobs(300)
    p = mm.MissingPipeline(strategy, base, seed=0).fit(X, y)
    mask = mcar(X[:50], 0.3, rng=2)
    pr = p.predict_proba(X[:50], mask)
    assert pr.shape == (50, 5) and np.allclose(pr.sum(axis=1), 1.0, atol=1e-6)
    assert p.predict_proba(X[:10]).shape == (10, 5)                            # mask optional (complete input)


def test_feature_construction_per_strategy():
    X, y = blobs(100)
    mask = np.zeros_like(X, dtype=bool); mask[:, 0] = True
    imp = mm.MissingPipeline("impute_aug", "rf").fit(X, y)
    ind = mm.MissingPipeline("indicator_aug", "rf").fit(X, y)
    nat = mm.MissingPipeline("native_aug", "rf").fit(X, y)
    fi, fd, fn = imp._features(X, mask), ind._features(X, mask), nat._features(X, mask)
    assert fi.shape == (100, 6) and (fi[:, 0] == imp.mean_[0]).all()           # mean-imputed
    assert fd.shape == (100, 12) and (fd[:, 6] == 1).all() and (fd[:, 7:] == 0).all()   # indicators
    assert fn.shape == (100, 6) and np.isnan(fn[:, 0]).all() and not np.isnan(fn[:, 1:]).any()   # NaN preserved


def test_masked_training_beats_complete_training_under_heavy_missingness():
    Xtr, ytr = blobs(1200, noise=1.3, seed=1)
    Xte, yte = blobs(2000, noise=1.3, seed=2)
    mask = mcar(Xte, 0.4, rng=3)
    acc = {}
    for s in ("impute_mean", "native_plain", "impute_aug", "native_aug"):
        acc[s] = (mm.MissingPipeline(s, "rf", seed=0).fit(Xtr, ytr).predict_proba(Xte, mask).argmax(1) == yte).mean()
    assert acc["native_aug"] > acc["impute_mean"] + 0.04
    assert acc["impute_aug"] > acc["impute_mean"] + 0.04
    assert acc["native_aug"] > acc["native_plain"] + 0.04


def test_validation():
    with pytest.raises(ValueError):
        mm.MissingPipeline("nope", "rf")
    with pytest.raises(ValueError):
        mm.MissingPipeline("native_aug", "svm")


def test_pipeline_uses_train_mean_only():
    Xtr, ytr = blobs(300, seed=1)
    p = mm.MissingPipeline("impute_mean", "rf").fit(Xtr, ytr)
    assert np.allclose(p.mean_, Xtr.mean(axis=0))
