from pathlib import Path

import numpy as np
import pytest

from cropdss import exp_paper5_more as m
from cropdss import explain as ex

PANEL = Path(__file__).resolve().parents[1] / "data/external/crop-wise-area-production-yield.csv"


def test_exact_shapley_is_efficient_and_matches_linear_closed_form():
    rng = np.random.default_rng(0)
    w = np.array([1.0, -2.0, 0.5, 0.0])
    f = lambda Z: Z @ w + 3.0  # noqa: E731
    bg, x = rng.normal(size=(30, 4)), rng.normal(size=4)
    phi, v0 = ex.exact_shapley(f, x, bg)
    assert np.isclose(phi.sum() + v0, f(x[None])[0])
    assert np.allclose(phi, ex.exact_linear_shapley(w, x, bg.mean(axis=0)))


def test_exact_shapley_interaction_splits_credit_and_groups_merge_players():
    f = lambda Z: Z[:, 0] * Z[:, 1]  # noqa: E731
    bg = np.zeros((1, 3))
    x = np.array([2.0, 3.0, 5.0])
    phi, _ = ex.exact_shapley(f, x, bg)
    assert np.allclose(phi, [3.0, 3.0, 0.0])                      # product credited equally to its two factors, nothing to the irrelevant feature
    pg, _ = ex.exact_shapley(f, x, bg, groups=[[0, 1], [2]])
    assert np.allclose(pg, [6.0, 0.0])


def test_grouped_sampling_is_efficient_and_close_to_exact():
    rng = np.random.default_rng(1)
    f = lambda Z: Z[:, 0] * Z[:, 1] + Z[:, 2]  # noqa: E731
    bg, x = rng.normal(size=(20, 4)), rng.normal(size=4)
    groups = [[0, 1], [2], [3]]
    phi, base = ex.shapley_sampling(f, x, bg, 4000, 0, groups=groups)
    assert abs(phi.sum() + base - f(x[None])[0]) < 1e-9
    ref, _ = ex.exact_shapley(f, x, bg, groups)
    assert np.abs(phi - ref).max() < 0.15


def test_default_shapley_sampling_unchanged_for_single_columns():
    rng = np.random.default_rng(2)
    f = lambda Z: Z.sum(axis=1)  # noqa: E731
    bg, x = rng.normal(size=(10, 5)), rng.normal(size=5)
    a, _ = ex.shapley_sampling(f, x, bg, 30, 7)
    b, _ = ex.shapley_sampling(f, x, bg, 30, 7, groups=[[j] for j in range(5)])
    assert np.array_equal(a, b)


def test_categorical_baseline_uses_modal_code_not_the_mean():
    X = np.array([[1.0, 0], [2.0, 0], [3.0, 2], [4.0, 2], [5.0, 2]])
    b = ex.categorical_baseline(X, [1])
    assert b[0] == 3.0 and b[1] == 2.0


def test_nearest_example_and_growing_spheres_reach_the_target_class():
    rng = np.random.default_rng(3)
    X = rng.uniform(0, 10, size=(400, 2))
    pred = (X[:, 0] > 5).astype(int)

    def proba(Z):
        p1 = 1 / (1 + np.exp(-(Z[:, 0] - 5) * 4))
        return np.stack([1 - p1, p1], axis=1)
    x = np.array([2.0, 5.0])
    scales = np.array([3.0, 3.0])
    ne = ex.nearest_example(X, pred, x, 1, scales)
    assert ne["success"] and proba(ne["x_cf"][None]).argmax() == 1
    gs = ex.growing_spheres(proba, x, 1, [(0.0, 10.0), (0.0, 10.0)], scales, n_samples=300, seed=0)
    assert gs["success"] and proba(gs["x_cf"][None]).argmax() == 1
    assert gs["n_changed"] == 1 and gs["cost"] < ne["cost"] + 1e-9       # sparsification leaves only the relevant feature changed


def test_nearest_example_fails_cleanly_without_target_rows():
    r = ex.nearest_example(np.zeros((5, 2)), np.zeros(5, dtype=int), np.ones(2), 1, np.ones(2))
    assert r["success"] is False


def test_tiny_run_cf_and_synthetic_parts():
    out = m.run("KG-Hybrid/data/raw/Crop_recommendation.csv", "unused.csv", n_repeats=1, parts=("cf", "synthetic"), cf_rows=3, kinds=("interaction",),
                rhos=(0.0,), models=("hgb",), n_rows=2, n_background=20, n_perms=(10,))
    r = out["results"]
    assert "cf/growing_spheres:success_rate" in r and "cf/nearest_example:mean_changed_features" in r
    assert "synthetic/interaction/rho0/hgb/sampling10:rel_l1_vs_model_exact" in r and "synthetic/interaction/rho0/hgb/true_f_exact:irrelevant_mass" in r


@pytest.mark.skipif(not PANEL.exists(), reason="the DES panel is not committed to the repository")
def test_tiny_run_categorical_part():
    out = m.run("unused.csv", str(PANEL), n_repeats=1, parts=("categorical",), cat_rows=1, n_perm=20)
    assert "categorical/onehot_grouped_sampling_rel_l1_vs_grouped_exact" in out["results"]
