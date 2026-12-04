"""Mask-shift weighted conformal prediction (a classification ANALOGUE of the weighted idea in Fan et al.; their paper and code were not read in full:
the reference repository is regression-only).

Problem: calibration masks come from one missingness process (e.g. MCAR at 20 %), deployment masks from another (e.g. 40 %). Coverage then fails because
the calibration scores are not exchangeable with the test score. Weighted conformal prediction (Tibshirani et al. 2019, covariate shift) restores
validity when the density ratio w(m) = p_test(m) / p_cal(m) of the shifting variable (here the mask) is known or estimated:
  q_i = smallest s with  sum_{j: s_j <= s} w_j / (sum_j w_j + w(m_i)) >= 1 - alpha        (the test point carries mass w(m_i) at +infinity)
  set_i = { k : 1 - p_ik <= q_i }.
Masks are observable at deployment (no labels needed), so the ratio is estimated by a logistic classifier of "test vs calibration" on the mask vector.
"""

from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression


def mask_density_ratio(mask_cal: np.ndarray, mask_test: np.ndarray, clip: float = 25.0, c: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Estimated w(m) = p_test(m)/p_cal(m) for every calibration and test row, from a logistic regression of origin on the mask features
    (mask vector + number missing). ``clip`` bounds extreme ratios (a bias/variance trade-off)."""
    def feats(m):
        m = np.asarray(m, dtype=float)
        return np.hstack([m, m.sum(axis=1, keepdims=True)])

    Xc, Xt = feats(mask_cal), feats(mask_test)
    clf = LogisticRegression(C=c, max_iter=2000).fit(np.vstack([Xc, Xt]), np.r_[np.zeros(len(Xc)), np.ones(len(Xt))])
    prior = len(Xc) / len(Xt)

    def ratio(X):
        p = clf.predict_proba(X)[:, 1]
        return np.clip(p / np.clip(1 - p, 1e-9, None) * prior, 0.0, clip)
    return ratio(Xc), ratio(Xt)


def weighted_quantile(scores: np.ndarray, weights: np.ndarray, w_test: float, alpha: float) -> float:
    """Smallest score s with normalised weighted mass of {s_j <= s} >= 1 - alpha, counting the test point's mass at +infinity (so +inf if never reached)."""
    s = np.asarray(scores, dtype=float)
    w = np.asarray(weights, dtype=float)
    order = np.argsort(s, kind="mergesort")
    cum = np.cumsum(w[order]) / (w.sum() + w_test)
    k = np.searchsorted(cum, 1.0 - alpha - 1e-12, side="left")
    return float(s[order][k]) if k < len(s) else float("inf")


def weighted_conformal_sets(cal_scores: np.ndarray, w_cal: np.ndarray, test_probs: np.ndarray, w_test: np.ndarray, alpha: float,
                            ensure_nonempty: bool = True) -> np.ndarray:
    """LAC sets with a per-test-row weighted threshold (test rows with the same weight share one threshold computation)."""
    P = np.asarray(test_probs, dtype=float)
    q = np.empty(len(P))
    cache: dict = {}
    for i, wt in enumerate(w_test):
        key = round(float(wt), 10)
        if key not in cache:
            cache[key] = weighted_quantile(cal_scores, w_cal, float(wt), alpha)
        q[i] = cache[key]
    sets = (1.0 - P) <= q[:, None]
    if ensure_nonempty:
        empty = ~sets.any(axis=1)
        if empty.any():
            sets[np.flatnonzero(empty), P[empty].argmax(axis=1)] = True
    return sets
