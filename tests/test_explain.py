"""Verifiable explanations: Shapley efficiency/exactness, faithfulness metrics, counterfactual bounds/minimality, record verification."""
import numpy as np
import pytest

from cropdss import explain as ex
from cropdss.constants import FEATURES, HARD_BOUNDS
from cropdss.knowledge import KnowledgeBase


def linear(w, b=0.0):
    w = np.asarray(w, dtype=float)
    return lambda Z: np.asarray(Z) @ w + b


def test_sampled_shapley_is_exactly_additive_for_any_function_and_sample_size():
    rng = np.random.default_rng(0)
    f = lambda Z: np.sin(Z[:, 0]) * Z[:, 1] + Z[:, 2] ** 2 - 0.5 * Z[:, 0] * Z[:, 2]            # non-linear, interacting
    bg, x = rng.normal(size=(100, 3)), np.array([0.7, -1.2, 0.4])
    for n_perm in (1, 7, 50):
        phi, base = ex.shapley_sampling(f, x, bg, n_perm=n_perm, seed=n_perm)
        assert ex.additivity_gap(phi, base, f(x[None])[0]) < 1e-12


def test_sampled_shapley_converges_to_the_closed_form_for_a_linear_model_with_a_fixed_baseline():
    w = np.array([2.0, -1.0, 0.0, 0.5])
    x, b = np.array([1.0, 2.0, -1.0, 0.5]), np.array([[0.2, -0.3, 0.1, 0.0]])                    # one fixed baseline row
    phi, base = ex.shapley_sampling(linear(w, 3.0), x, b, n_perm=20, seed=0)
    assert np.allclose(phi, ex.exact_linear_shapley(w, x, b[0]), atol=1e-12)                      # linear + fixed baseline: exact for every permutation
    assert base == pytest.approx(float(linear(w, 3.0)(b)[0]))


def test_null_and_symmetry_properties():
    f = lambda Z: Z[:, 0] + Z[:, 1]                                                              # feature 2 irrelevant, features 0/1 symmetric
    bg = np.zeros((1, 3))
    phi, _ = ex.shapley_sampling(f, np.array([1.0, 1.0, 5.0]), bg, n_perm=30, seed=0)
    assert phi[2] == 0.0 and phi[0] == pytest.approx(phi[1])


def test_faithfulness_prefers_the_true_attribution_over_random_and_over_a_reversed_ranking():
    rng = np.random.default_rng(1)
    w = np.array([5.0, 1.0, 0.1, 0.0])
    f = lambda Z: 1 / (1 + np.exp(-(np.asarray(Z) @ w)))
    X = rng.normal(0.5, 1, size=(60, 4))
    base = np.zeros(4)
    good = np.array([ex.exact_linear_shapley(w, x, base) for x in X])
    f_good = ex.faithfulness(f, X, good, base, n_random=30, seed=0)
    f_bad = ex.faithfulness(f, X, -good + 1e-3 * rng.normal(size=good.shape) * 0 + np.abs(good).max() - np.abs(good), base, n_random=30, seed=0)   # reversed ranking
    assert f_good["gain_deletion"] > 0.02 and f_good["gain_insertion"] > 0.02
    assert f_bad["gain_deletion"] < 0 and f_bad["gain_insertion"] < 0


def test_spearman_known_values():
    assert ex.spearman(np.array([1.0, 2, 3, 4]), np.array([10.0, 20, 30, 40])) == pytest.approx(1.0)
    assert ex.spearman(np.array([1.0, 2, 3, 4]), np.array([4.0, 3, 2, 1])) == pytest.approx(-1.0)


def three_class_proba(Z):
    z = np.atleast_2d(Z)
    logits = np.stack([z[:, 0], z[:, 1], 0.5 * np.ones(len(z))], axis=1)
    e = np.exp(logits - logits.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def test_counterfactual_flips_the_recommendation_inside_bounds_and_is_close_to_minimal():
    x = np.array([2.0, 0.0])                                                                     # class 0 wins; ask for class 1
    cf = ex.counterfactual(three_class_proba, x, target=1, bounds=[(-10, 10), (-10, 10)], scales=np.array([1.0, 1.0]))
    assert cf["success"] and np.argmax(three_class_proba(cf["x_cf"][None])[0]) == 1
    assert cf["cost"] == pytest.approx(2.0, abs=0.15)                                           # minimal L1 change is 2 (lower z0 to 0 or raise z1 to 2)
    assert cf["n_changed"] <= 2


def test_counterfactual_respects_bounds_and_reports_infeasibility():
    x = np.array([2.0, 0.0])
    cf = ex.counterfactual(three_class_proba, x, target=1, bounds=[(1.9, 2.0), (-0.1, 0.1)], scales=np.array([1.0, 1.0]))
    assert not cf["success"] and 1.9 <= cf["x_cf"][0] <= 2.0 and -0.1 <= cf["x_cf"][1] <= 0.1


def test_record_is_verified_and_tampering_is_caught():
    rng = np.random.default_rng(2)
    crops = ["a", "b", "c"]
    feats = FEATURES[:2]
    bg = rng.uniform(0, 10, size=(200, 2))
    y = (bg[:, 0] > 5).astype(int)
    kb = KnowledgeBase.from_training_data(bg, y, crops, feats)
    proba = lambda Z: three_class_proba(np.atleast_2d(Z) - 5.0)
    x = np.array([7.0, 4.0])
    rec = ex.explanation_record(proba, x, feats, crops, bg, conformal_set=np.array([True, True, False]), kb=kb, n_perm=40, seed=3,
                                bounds=[HARD_BOUNDS[f] for f in feats])
    assert ex.verify_record(rec, proba, feats, crops, bg, kb=kb) == []
    assert rec["recommended"] == "a" and rec["conformal_set"] == ["a", "b"] and "rule_trace" in rec
    bad = {**rec, "attribution": {**rec["attribution"], "phi": {**rec["attribution"]["phi"], feats[0]: rec["attribution"]["phi"][feats[0]] + 0.3}}}
    assert "attributions are not additive" in " ".join(ex.verify_record(bad, proba, feats, crops, bg, kb=kb))
    bad2 = {**rec, "counterfactual": {**rec["counterfactual"], "success": not rec["counterfactual"]["success"]}}
    assert any("success flag" in m for m in ex.verify_record(bad2, proba, feats, crops, bg, kb=kb))
    bad3 = {**rec, "counterfactual": {**rec["counterfactual"], "changes": [{"feature": feats[0], "from": 7.0, "to": 5000.0}]}}
    assert any("hard bounds" in m for m in ex.verify_record(bad3, proba, feats, crops, bg, kb=kb))


def test_additivity_is_exact_for_float32_models_such_as_xgboost():
    rng = np.random.default_rng(5)
    f32 = lambda Z: (np.sin(Z[:, 0]) * Z[:, 1] + Z[:, 2] ** 2).astype(np.float32) * np.float32(1e-3)     # float32 output like XGBoost probabilities
    bg, x = rng.normal(size=(100, 3)), rng.normal(size=3)
    phi, base = ex.shapley_sampling(f32, x, bg, n_perm=40, seed=1)
    assert ex.additivity_gap(phi, base, float(f32(x[None])[0])) < 1e-12
