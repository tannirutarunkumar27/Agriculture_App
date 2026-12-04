"""CP-MDA-Exact style mask-conditional conformal (Zaffran et al., ICML 2023; *my reconstruction*).

VERIFICATION STATUS (2026-12-01, reference code read at github.com/mzaffran/ConformalPredictionMissingValues; the
paper text itself was not readable): the reference Exact keeps calibration rows whose mask is INCLUDED in the test
mask (those rows may themselves be incomplete), re-masks them with the test pattern, imputes, and takes one threshold
per pattern with ``np.quantile(scores, (1-alpha)(1+1/n))``. The version below is the special case of COMPLETE
calibration rows, with the ceil order-statistic threshold (slightly more conservative). It is not a full reproduction.

For every distinct missingness pattern ``m`` among the test rows, the (COMPLETE) calibration rows are masked to
exactly ``m``, the model is run on them, and the conformal threshold for that pattern comes from those scores.
Test rows with pattern ``m`` are then thresholded with it. If the mask is independent of (X, Y) (MCAR) this gives
coverage >= 1 - alpha CONDITIONAL on the mask. It needs a complete calibration set (cheap to collect once, e.g.
in a lab) and one model pass over the calibration set per distinct pattern. Under MAR/MNAR the mask depends on X,
so the guarantee is not claimed -- coverage is evaluated empirically.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from .conformal import GroupConditionalConformal, conformal_quantile, lac_scores


def cp_mda_exact_sets(predict_proba: Callable[[np.ndarray, np.ndarray], np.ndarray], X_cal: np.ndarray,
                      y_cal: np.ndarray, X_test: np.ndarray, mask_test: np.ndarray, alpha: float,
                      ensure_nonempty: bool = True) -> np.ndarray:
    X_cal, y_cal = np.asarray(X_cal, dtype=float), np.asarray(y_cal)
    mask_test = np.asarray(mask_test, dtype=bool)
    sets = None
    patterns, inverse = np.unique(mask_test, axis=0, return_inverse=True)
    inverse = np.asarray(inverse).reshape(-1)
    for pi, pattern in enumerate(patterns):
        rows = np.flatnonzero(inverse == pi)
        cal_mask = np.tile(pattern, (len(X_cal), 1))
        cal_scores = lac_scores(predict_proba(X_cal, cal_mask))[np.arange(len(y_cal)), y_cal]
        q = conformal_quantile(cal_scores, alpha)
        probs = predict_proba(np.asarray(X_test)[rows], mask_test[rows])
        s = lac_scores(probs) <= q
        if ensure_nonempty:
            empty = ~s.any(axis=1)
            if empty.any():
                s[np.flatnonzero(empty), probs[empty].argmax(axis=1)] = True
        if sets is None:
            sets = np.zeros((len(mask_test), s.shape[1]), dtype=bool)
        sets[rows] = s
    return sets


def cp_mda_nested_sets(predict_proba: Callable[[np.ndarray, np.ndarray], np.ndarray], X_cal: np.ndarray,
                       y_cal: np.ndarray, X_test: np.ndarray, mask_test: np.ndarray, alpha: float,
                       mask_sampler: Callable[[np.ndarray, np.random.Generator], np.ndarray], n_aug: int = 20,
                       rng=0, ensure_nonempty: bool = True) -> np.ndarray:
    """Sampled-mask SUPERSET-selection variant. **This is NOT the reference CP-MDA-Nested.**

    The reference code (mzaffran/ConformalPredictionMissingValues, ``exact=False``) uses no row selection and no sampled
    augmentation: every calibration row is masked by the UNION of its own mask and the test pattern, and so is the test
    point. This function is my own earlier reconstruction (kept because committed results use it; the results key is
    ``cp_mda_nested``) and should be reported as "superset-augmentation baseline", never as CP-MDA-Nested.

    The complete calibration rows are augmented ``n_aug`` times with masks drawn from ``mask_sampler`` (an assumption
    about the deployment missingness process). Scores are computed once. For a test pattern ``m`` only augmented rows
    whose mask CONTAINS ``m`` (every feature missing in ``m`` is also missing there) are used: those scores are
    stochastically larger than the test score, so the set is conservative (over-covers) but needs far fewer model passes
    than CP-MDA-Exact. Too few matching rows (n < 1/alpha - 1) give an infinite threshold (full set).
    """
    g = rng if isinstance(rng, np.random.Generator) else np.random.default_rng(rng)
    X_cal, y_cal = np.asarray(X_cal, dtype=float), np.asarray(y_cal)
    masks = np.vstack([mask_sampler(X_cal, g) for _ in range(n_aug)])
    scores = lac_scores(predict_proba(np.vstack([X_cal] * n_aug), masks))[np.arange(len(masks)), np.tile(y_cal, n_aug)]
    mask_test = np.asarray(mask_test, dtype=bool)
    patterns, inverse = np.unique(mask_test, axis=0, return_inverse=True)
    inverse = np.asarray(inverse).reshape(-1)
    probs_all = predict_proba(np.asarray(X_test, dtype=float), mask_test)
    sets = lac_scores(probs_all) <= np.inf
    for pi, pattern in enumerate(patterns):
        rows = np.flatnonzero(inverse == pi)
        keep = masks[:, pattern].all(axis=1) if pattern.any() else np.ones(len(masks), dtype=bool)
        q = conformal_quantile(scores[keep], alpha) if keep.any() else float("inf")
        s = lac_scores(probs_all[rows]) <= q
        if ensure_nonempty:
            empty = ~s.any(axis=1)
            if empty.any():
                s[np.flatnonzero(empty), probs_all[rows][empty].argmax(axis=1)] = True
        sets[rows] = s
    return sets


# --------------------------------------------------------------------------------------------------------------------
# Reference-faithful ports (classification analogue).  Logic follows the authors' code for regression
# (github.com/mzaffran/ConformalPredictionMissingValues, ``calibrate_masking_predict_intervals``), read 2026-12-01;
# the papers themselves were not readable.  The LAC score replaces CQR (my choice: no reference for sets exists).
# Convention: mask True = missing.  ``mask_cal`` are the calibration rows' NATURAL masks (may be non-empty); the model
# sees a row only through ``predict_proba(X, mask)``, which must ignore X where mask is True.
# --------------------------------------------------------------------------------------------------------------------

def reference_quantile(scores: np.ndarray, alpha: float) -> float:
    """Reference rule: ``np.quantile(scores, (1-alpha)(1+1/n))`` (linear interpolation); +inf if that level exceeds 1."""
    s = np.asarray(scores, dtype=float)
    n = len(s)
    if n == 0:
        return float("inf")
    level = (1.0 - alpha) * (1.0 + 1.0 / n)
    return float("inf") if level > 1.0 else float(np.quantile(s, level))


def _threshold(scores: np.ndarray, alpha: float, quantile: str) -> float:
    if quantile == "linear":
        return reference_quantile(scores, alpha)
    if quantile == "ceil":
        return conformal_quantile(scores, alpha) if len(scores) else float("inf")
    raise ValueError("quantile must be 'linear' (reference) or 'ceil' (order statistic)")


def _sets_for_pattern(probs: np.ndarray, q: float, ensure_nonempty: bool) -> np.ndarray:
    s = lac_scores(probs) <= q
    if ensure_nonempty:
        empty = ~s.any(axis=1)
        if empty.any():
            s[np.flatnonzero(empty), probs[empty].argmax(axis=1)] = True
    return s


def cp_mda_exact_ref_sets(predict_proba: Callable[[np.ndarray, np.ndarray], np.ndarray], X_cal: np.ndarray,
                          mask_cal: np.ndarray, y_cal: np.ndarray, X_test: np.ndarray, mask_test: np.ndarray,
                          alpha: float, quantile: str = "linear", ensure_nonempty: bool = True) -> np.ndarray:
    """CP-MDA-Exact as in the reference code: per test pattern ``m`` keep calibration rows whose missing set is
    INCLUDED in ``m`` (they are observed on every feature the test point observes; they may themselves be incomplete),
    re-mask them with ``m``, score, and take one threshold per pattern (+inf, i.e. the full set, if none qualify)."""
    X_cal, y_cal = np.asarray(X_cal, dtype=float), np.asarray(y_cal)
    mask_cal, mask_test = np.asarray(mask_cal, dtype=bool), np.asarray(mask_test, dtype=bool)
    patterns, inverse = np.unique(mask_test, axis=0, return_inverse=True)
    inverse = np.asarray(inverse).reshape(-1)
    sets = None
    for pi, pattern in enumerate(patterns):
        rows = np.flatnonzero(inverse == pi)
        keep = ~(mask_cal & ~pattern).any(axis=1)             # missing(cal) subset of missing(test)
        if keep.any():
            cal_probs = predict_proba(X_cal[keep], np.tile(pattern, (int(keep.sum()), 1)))
            q = _threshold(lac_scores(cal_probs)[np.arange(int(keep.sum())), y_cal[keep]], alpha, quantile)
        else:
            q = float("inf")
        probs = predict_proba(np.asarray(X_test, dtype=float)[rows], mask_test[rows])
        s = _sets_for_pattern(probs, q, ensure_nonempty)
        if sets is None:
            sets = np.zeros((len(mask_test), s.shape[1]), dtype=bool)
        sets[rows] = s
    return sets


def cp_mda_nested_ref_sets(predict_proba: Callable[[np.ndarray, np.ndarray], np.ndarray], X_cal: np.ndarray,
                           mask_cal: np.ndarray, y_cal: np.ndarray, X_test: np.ndarray, mask_test: np.ndarray,
                           alpha: float, quantile: str = "linear", ensure_nonempty: bool = True) -> np.ndarray:
    """CP-MDA-Nested as in the reference code: NO row selection and NO sampled augmentation. Every calibration row is
    masked by the UNION of its own mask and the test pattern; one threshold per pattern over all rows. Union masking
    only adds missingness, so calibration scores are stochastically larger than the test score: conservative.
    With complete calibration rows it coincides with Exact."""
    X_cal, y_cal = np.asarray(X_cal, dtype=float), np.asarray(y_cal)
    mask_cal, mask_test = np.asarray(mask_cal, dtype=bool), np.asarray(mask_test, dtype=bool)
    patterns, inverse = np.unique(mask_test, axis=0, return_inverse=True)
    inverse = np.asarray(inverse).reshape(-1)
    sets = None
    for pi, pattern in enumerate(patterns):
        rows = np.flatnonzero(inverse == pi)
        cal_probs = predict_proba(X_cal, mask_cal | pattern)
        q = _threshold(lac_scores(cal_probs)[np.arange(len(y_cal)), y_cal], alpha, quantile)
        probs = predict_proba(np.asarray(X_test, dtype=float)[rows], mask_test[rows])
        s = _sets_for_pattern(probs, q, ensure_nonempty)
        if sets is None:
            sets = np.zeros((len(mask_test), s.shape[1]), dtype=bool)
        sets[rows] = s
    return sets


def pattern_ids(mask: np.ndarray) -> np.ndarray:
    """Integer id of the exact missingness pattern of each row (bit i = feature i missing)."""
    m = np.asarray(mask, dtype=np.int64)
    return (m << np.arange(m.shape[1])).sum(axis=1)


class PatternMondrianConformal:
    """Mondrian conformal by EXACT missingness pattern with a data-driven fallback: a pattern with at least ``n_min`` calibration rows gets its own LAC threshold;
    every other pattern falls back to its missing-count bucket (capped at ``cap``). Valid conditionally on the group actually used, under exchangeability within it.
    ``fallback_share_`` (set by ``predict_sets``) is the share of test rows served by the bucket fallback."""

    def __init__(self, n_min: int = 30, cap: int = 4, ensure_nonempty: bool = True):
        self.n_min, self.cap, self.ensure_nonempty = n_min, cap, ensure_nonempty

    def _groups(self, mask, seen=None):
        pid = pattern_ids(mask)
        bucket = np.minimum(np.asarray(mask, dtype=int).sum(axis=1), self.cap)
        if seen is None:
            vals, cnt = np.unique(pid, return_counts=True)
            seen = set(vals[cnt >= self.n_min].tolist())
        use = np.array([int(p) in seen for p in pid])
        return np.where(use, pid, -1000 - bucket), seen, use

    def calibrate(self, cal_probs, cal_labels, cal_mask):
        g, self._seen, _ = self._groups(cal_mask)
        self._gcc = GroupConditionalConformal(ensure_nonempty=self.ensure_nonempty).calibrate(cal_probs, cal_labels, g)
        return self

    def predict_sets(self, probs, mask, alpha):
        g, _, use = self._groups(mask, self._seen)
        self.fallback_share_ = float((~use).mean())
        return self._gcc.predict_sets(probs, g, alpha)
