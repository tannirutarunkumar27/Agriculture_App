"""Mechanics of the yield-baseline ladder: standardisation uses training rows only, the year column can be dropped, client MAEs align with the index map."""
import numpy as np

from cropdss import exp_yield_baselines as e


def test_design_standardises_with_training_rows_and_drops_year():
    rng = np.random.default_rng(0)
    X = np.hstack([rng.normal(5, 2, size=(100, e.N_NUM)), rng.integers(0, 2, size=(100, 3)).astype(float)])
    train = np.arange(100) < 60
    Z = e._design(X, train, drop_year=False)
    assert np.allclose(Z[train, : e.N_NUM].mean(0), 0, atol=1e-9) and Z.shape == X.shape
    Zd = e._design(X, train, drop_year=True)
    assert Zd.shape[1] == X.shape[1] - 1 and np.allclose(Zd[:, e.YEAR_COL:], Z[:, e.YEAR_COL + 1:])


def test_client_mae_matches_manual_computation():
    y = np.array([0.0, 1.0, 2.0, 3.0])
    pred = np.array([0.5, 1.0, 1.0, 4.0])
    idx = {"a": np.array([0, 1]), "b": np.array([2, 3])}
    ante = np.array([True, True, False, True])
    a, x = e._client_mae(pred, y, None, idx, ante)
    assert np.allclose(a, [0.25, 1.0]) and np.allclose(x, [0.25, 1.0])
