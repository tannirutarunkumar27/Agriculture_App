import numpy as np

from cropdss import exp_oneshot_dp as o


def test_client_vectors_sum_to_pooled_statistics():
    rng = np.random.default_rng(0)
    cl = [(rng.normal(size=(20, 3)), rng.normal(size=20)) for _ in range(4)]
    V = o._client_vectors(cl)
    X = np.vstack([c[0] for c in cl])
    y = np.concatenate([c[1] for c in cl])
    s = V.sum(axis=0)
    assert np.allclose(s[:9].reshape(3, 3), X.T @ X)
    assert np.allclose(s[9:], X.T @ y)


def test_noiseless_solve_matches_ridge():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(200, 4))
    y = X @ np.array([1.0, -2.0, 0.5, 0.0]) + 0.01 * rng.normal(size=200)
    v = np.concatenate([(X.T @ X).ravel(), X.T @ y])
    w = o._solve(v, 4, 200, lam=1e-9, repair=False)
    assert np.allclose(w, [1.0, -2.0, 0.5, 0.0], atol=0.01)


def test_repair_makes_noisy_matrix_psd_and_solvable():
    rng = np.random.default_rng(2)
    p = 5
    A = rng.normal(size=(p, p)) * 10                      # indefinite, asymmetric noise matrix
    v = np.concatenate([A.ravel(), rng.normal(size=p)])
    w = o._solve(v, p, 100, lam=0.01, tau=5.0)
    assert np.all(np.isfinite(w))


def test_extra_ridge_shrinks_solution():
    rng = np.random.default_rng(3)
    X = rng.normal(size=(100, 3))
    y = X @ np.array([2.0, 1.0, -1.0])
    v = np.concatenate([(X.T @ X).ravel(), X.T @ y])
    w0 = np.linalg.norm(o._solve(v, 3, 100, 1e-6))
    w1 = np.linalg.norm(o._solve(v, 3, 100, 1e-6, tau=500.0))
    assert w1 < w0
