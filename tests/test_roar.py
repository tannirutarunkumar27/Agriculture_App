"""Mechanics of the ROAR/KAR masking and the TreeSHAP wrapper."""
import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from cropdss import exp_roar as e


def test_mask_top_replaces_the_right_features():
    X = np.arange(12, dtype=float).reshape(3, 4)
    ranks = np.array([[0, 1, 2, 3], [3, 2, 1, 0], [1, 0, 3, 2]])          # feature indices, most important first
    fill = np.full(4, -1.0)
    Z = e._mask_top(X, ranks, 2, fill, keep=False)                          # ROAR: remove the top-2 of each row
    assert (Z[0] == [-1, -1, 2, 3]).all() and (Z[1] == [4, 5, -1, -1]).all() and (Z[2] == [-1, -1, 10, 11]).all()
    K = e._mask_top(X, ranks, 1, fill, keep=True)                           # KAR: keep only the top-1
    assert (K[0] == [0, -1, -1, -1]).all() and (K[1] == [-1, -1, -1, 7]).all() and (K[2] == [-1, 9, -1, -1]).all()
    assert (X == np.arange(12).reshape(3, 4)).all()                         # input untouched


def test_shap_abs_shapes_and_signal_feature_dominates():
    pytest.importorskip("shap")
    rng = np.random.default_rng(0)
    X = rng.normal(size=(300, 4))
    yr = X[:, 0] * 3 + rng.normal(0, 0.1, 300)
    mr = RandomForestRegressor(30, random_state=0).fit(X, yr)
    phi = e._shap_abs(mr, X[:50], X[:20], False)
    assert phi.shape == (50, 4) and np.argmax(phi.mean(axis=0)) == 0
    yc = (X[:, 1] > 0).astype(int)
    mc = RandomForestClassifier(30, random_state=0).fit(X, yc)
    phic = e._shap_abs(mc, X[:50], X[:20], True, mc.predict(X[:50]))
    assert phic.shape == (50, 4) and np.argmax(phic.mean(axis=0)) == 1
