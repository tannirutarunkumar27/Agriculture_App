"""verify_record must catch additivity-preserving attribution edits once the recorded Shapley is recomputed, and conformal-set edits once a recomputation is supplied."""
import copy

import numpy as np
from sklearn.linear_model import LogisticRegression

from cropdss import explain as ex
from cropdss.constants import FEATURES

CROPS = ["a", "b", "c"]


def _setup():
    rng = np.random.default_rng(0)
    X = rng.uniform([0, 0, 0, 10, 20, 5, 20], [140, 140, 200, 40, 95, 8, 250], size=(300, 7))
    y = (X[:, 0] > 70).astype(int) + (X[:, 3] > 28).astype(int)
    m = LogisticRegression(max_iter=2000).fit((X - X.mean(0)) / X.std(0), y)
    mu, sd = X.mean(0), X.std(0)
    return X, (lambda Z: m.predict_proba((np.asarray(Z) - mu) / sd))


def test_swapped_attribution_passes_additivity_but_fails_recomputation():
    X, proba = _setup()
    rec = ex.explanation_record(proba, X[0], FEATURES, CROPS, X, np.array([True, True, False]), n_perm=20, seed=3)
    assert ex.verify_record(rec, proba, FEATURES, CROPS, X) == []
    bad = copy.deepcopy(rec)
    phi = bad["attribution"]["phi"]
    order = sorted(phi, key=lambda k: -abs(phi[k]))
    phi[order[0]], phi[order[1]] = phi[order[1]], phi[order[0]]
    assert ex.verify_record(bad, proba, FEATURES, CROPS, X, recompute_attribution=False) == []     # additivity alone does not notice
    assert any("recomputation" in f for f in ex.verify_record(bad, proba, FEATURES, CROPS, X))


def test_conformal_set_and_digest_checks():
    X, proba = _setup()
    cset = np.array([True, False, False])
    rec = ex.explanation_record(proba, X[1], FEATURES, CROPS, X, cset, n_perm=10, seed=1)
    digest = rec["digest"]
    bad = copy.deepcopy(rec)
    bad["conformal_set"] = ["a", "b"]
    fn = lambda x: cset  # noqa: E731
    assert ex.verify_record(rec, proba, FEATURES, CROPS, X, conformal_fn=fn, expected_digest=digest) == []
    assert any("conformal" in f for f in ex.verify_record(bad, proba, FEATURES, CROPS, X, conformal_fn=fn))
    assert any("digest" in f for f in ex.verify_record(bad, proba, FEATURES, CROPS, X, expected_digest=digest))
    assert ex.record_digest(rec) == digest and ex.record_digest(bad) != digest
