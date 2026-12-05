import math

import numpy as np

from cropdss import exp_paper6_more as m


def test_exact_gaussian_epsilon_satisfies_its_delta_and_is_monotone():
    from scipy.stats import norm
    sg, delta = 1.0, 1e-5
    e = m.epsilon_gaussian_exact(sg, delta)
    d = norm.cdf(-e + 0.5) - math.exp(e) * norm.cdf(-e - 0.5)
    assert abs(d - delta) / delta < 1e-3
    assert m.epsilon_gaussian_exact(2.0, delta) < e < m.epsilon_gaussian_exact(0.5, delta)


def test_empirical_epsilon_lower_is_below_truth_and_zero_without_signal():
    g = np.random.default_rng(0)
    n, sigma = 60_000, 1.0
    s_out, s_in = g.normal(0, sigma, n), g.normal(1.0, sigma, n)
    lo = m.empirical_epsilon_lower(s_in, s_out, 1e-5)
    assert 0.3 < lo < m.epsilon_gaussian_exact(sigma, 1e-5)
    assert m.empirical_epsilon_lower(g.normal(size=n), g.normal(size=n), 1e-5) < 0.2
    assert m.empirical_epsilon_lower(g.normal(4.0, 1, n), s_out, 1e-5) > lo          # a stronger signal (the unclipped-canary bug) is detected as a larger epsilon


def test_private_quantile_is_close_to_the_true_quantile_when_noise_is_small():
    g = np.random.default_rng(1)
    norms = np.exp(g.normal(5.0, 1.0, 600))
    q = m.private_norm_quantile(norms, 0.9, 0.5, g)
    assert 0.8 * np.quantile(norms, 0.9) < q < 1.25 * np.quantile(norms, 0.9)


def test_clip_bounds_every_vector_and_release_adds_calibrated_noise():
    g = np.random.default_rng(2)
    V = g.normal(size=(50, 30)) * np.linspace(0.1, 10, 50)[:, None]
    Vc = m._clip(V, 5.0)
    assert np.linalg.norm(Vc, axis=1).max() <= 5.0 + 1e-9
    assert np.allclose(m._clip(V[:3] * 0 + 1e-3, 5.0), 1e-3)                       # short vectors are untouched
    assert np.array_equal(m._release(Vc.sum(0), 0.0, 5.0, g), Vc.sum(0))
    noise = np.array([m._release(np.zeros(2000), 2.0, 3.0, np.random.default_rng(i)).std() for i in range(5)])
    assert np.allclose(noise, 6.0, rtol=0.1)


def test_pooled_state_solution_limits():
    g = np.random.default_rng(3)
    X, y = g.normal(size=(80, 4)), g.normal(size=80)
    A, b = X.T @ X, X.T @ y
    wG = g.normal(size=4)
    assert np.allclose(m._pooled_state_solution(A, b, wG, 1e12), wG, atol=1e-6)                 # huge penalty: the pooled solution
    assert np.allclose(m._pooled_state_solution(A, b, wG, 1e-10), np.linalg.solve(A, b), atol=1e-5)   # no penalty: the state's own OLS


def test_public_vectors_never_exceed_their_worst_case_norm():
    g = np.random.default_rng(4)
    n_num, p = m.N_NUM, m.N_NUM + 1 + 4
    X = np.hstack([g.normal(size=(300, n_num)) * 20, np.zeros((300, 3)), np.ones((300, 1))])
    X[np.arange(300), n_num + g.integers(0, 2, 300)] = 1.0                                         # one crop indicator
    X[np.arange(300), n_num + 2] = 1.0                                                              # one season indicator (cols n_num..n_num+2: 2 crop, 1 season)
    X[:, n_num] = np.where(X[:, n_num + 1] == 1, 0.0, X[:, n_num])
    y = g.normal(size=300) * 10
    key = ["a|x"] * 150 + ["b|y"] * 150
    S = {"Xs": X, "y": y, "ids": ["a|x", "b|y"], "yr": np.arange(300) % 10, "train_idx": {"a|x": np.arange(150), "b|y": np.arange(150, 300)}}
    V, C = m._public_vectors(S, B=3.0, Yc=3.0, cap=100)
    assert key and np.linalg.norm(V, axis=1).max() <= C and p > 0


def test_fixed_size_dp_fedavg_is_deterministic_and_noise_free_matches_fedavg_direction():
    g = np.random.default_rng(5)
    w_true = np.array([1.0, -1.0, 0.0])
    cl = []
    for _ in range(12):
        X = np.hstack([g.normal(size=(40, 2)), np.ones((40, 1))])
        cl.append((X, X @ w_true + 0.05 * g.normal(size=40)))
    a = m.dp_fedavg_fixed(cl, 20, 1, 0.1, 0.0, 16, 100.0, 0.0, 6, seed=1)
    b = m.dp_fedavg_fixed(cl, 20, 1, 0.1, 0.0, 16, 100.0, 0.0, 6, seed=1)
    assert np.array_equal(a, b)
    assert np.linalg.norm(a - w_true) < 0.5 * np.linalg.norm(w_true)


def test_empirical_epsilon_lower_alpha_is_joint_and_monotone():
    """alpha is the JOINT miscoverage (each Clopper-Pearson limit at alpha/2): a smaller alpha can only lower the bound, and the bound at alpha=0.05 is below the one at 0.10."""
    g = np.random.default_rng(1)
    n = 20_000
    s_out, s_in = g.normal(0, 1.0, n), g.normal(1.5, 1.0, n)
    lo05, lo10, lo30 = (m.empirical_epsilon_lower(s_in, s_out, 1e-5, alpha=a) for a in (0.05, 0.10, 0.30))
    assert lo05 <= lo10 <= lo30
    assert lo05 > 0.2
    # under no signal the 95 %-joint bound exceeds a small epsilon in at most a few of many repeats
    hits = sum(m.empirical_epsilon_lower(g.normal(size=4000), g.normal(size=4000), 1e-5) > 0.3 for _ in range(60))
    assert hits <= 3
