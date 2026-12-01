"""Split conformal prediction for multi-class recommendation (ADR-002, Paper 3).

Returns a *set* of crops per input with a marginal coverage guarantee
P(y in set) >= 1 - alpha **if calibration and test data are exchangeable**.
That assumption is what breaks under shift/missingness, so ``evaluate`` reports coverage,
set size, singleton/empty share and worst-class coverage so the break is visible.

Scores
  lac : s = 1 - p_y                                   (smallest sets on average)
  aps      : s = sum of probabilities >= p_y (NON-randomised; conservative). DEGENERATE on saturated
             probabilities (e.g. forests): nearly every calibration score is exactly 1.0, so the
             threshold is 1.0 and the set is (almost) all classes. Kept for reference/tests only.
  aps_rand : randomised APS (Romano et al. 2020): s = mass strictly above p_y + u * p_y, u ~ U(0,1).
             Exact marginal coverage; may return empty sets unless ``ensure_nonempty`` is set.

``ensure_nonempty=True`` adds the arg-max class to any empty set. Coverage can only increase, so
the guarantee is kept (it becomes conservative), and a farmer never receives an empty answer.
"""

from __future__ import annotations

import math
from typing import Callable

import numpy as np


def _check(probs: np.ndarray) -> np.ndarray:
    p = np.asarray(probs, dtype=float)
    if p.ndim != 2:
        raise ValueError("probs must be (n_samples, n_classes)")
    if not np.all(np.isfinite(p)):
        raise ValueError("probs must be finite")
    return p


def lac_scores(probs: np.ndarray) -> np.ndarray:
    """(n, K) matrix of nonconformity scores for every candidate class."""
    return 1.0 - _check(probs)


def aps_scores(probs: np.ndarray) -> np.ndarray:
    """(n, K): for class k, total mass of classes at least as probable as k (ties counted)."""
    p = _check(probs)
    order = np.argsort(-p, axis=1, kind="stable")
    sorted_p = np.take_along_axis(p, order, axis=1)
    cum = np.cumsum(sorted_p, axis=1)
    out = np.empty_like(p)
    np.put_along_axis(out, order, cum, axis=1)
    return out


def _aps_parts(probs: np.ndarray):
    """(mass strictly above each class, p) in original class order. Ties broken by stable sort."""
    p = _check(probs)
    order = np.argsort(-p, axis=1, kind="stable")
    sorted_p = np.take_along_axis(p, order, axis=1)
    before_sorted = np.cumsum(sorted_p, axis=1) - sorted_p
    before = np.empty_like(p)
    np.put_along_axis(before, order, before_sorted, axis=1)
    return before, p


SCORERS: dict[str, Callable[[np.ndarray], np.ndarray]] = {"lac": lac_scores, "aps": aps_scores}


def conformal_quantile(cal_scores: np.ndarray, alpha: float) -> float:
    """Finite-sample-corrected (1-alpha) quantile; +inf if the calibration set is too small."""
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be in (0, 1)")
    s = np.sort(np.asarray(cal_scores, dtype=float))
    n = len(s)
    # k-th smallest score with k = ceil((n+1)(1-alpha)); the epsilon guards float error such as
    # 100 * (1 - 0.05) = 95.00000000000001 which would otherwise round up to 96.
    k = math.ceil((n + 1) * (1.0 - alpha) - 1e-9)
    if k > n:
        return float("inf")                      # n < 1/alpha - 1: only the full set is valid
    return float(s[max(k, 1) - 1])


class SplitConformal:
    """Calibrate on held-out (probs, labels); predict boolean set membership matrices."""

    SCORES = ("lac", "aps", "aps_rand")

    def __init__(self, score: str = "lac", ensure_nonempty: bool = False, seed: int = 0):
        if score not in self.SCORES:
            raise ValueError(f"score must be one of {sorted(self.SCORES)}")
        self.score = score
        self.ensure_nonempty = ensure_nonempty
        self._rng = np.random.default_rng(seed)
        self.cal_true_scores: np.ndarray | None = None

    def _scores_matrix(self, probs: np.ndarray, u: np.ndarray | None = None) -> np.ndarray:
        if self.score == "aps_rand":
            before, p = _aps_parts(probs)
            u = self._rng.random(len(p)) if u is None else u
            return before + u[:, None] * p
        return SCORERS[self.score](probs)

    def calibrate(self, cal_probs: np.ndarray, cal_labels: np.ndarray) -> "SplitConformal":
        s = self._scores_matrix(cal_probs)
        y = np.asarray(cal_labels)
        self.cal_true_scores = s[np.arange(len(y)), y]
        return self

    def threshold(self, alpha: float) -> float:
        if self.cal_true_scores is None:
            raise RuntimeError("call calibrate() first")
        return conformal_quantile(self.cal_true_scores, alpha)

    def predict_sets(self, probs: np.ndarray, alpha: float) -> np.ndarray:
        """Boolean (n, K): class k is in the set for sample i."""
        q = self.threshold(alpha)
        sets = self._scores_matrix(probs) <= q
        if self.ensure_nonempty:
            empty = ~sets.any(axis=1)
            if empty.any():
                sets[np.flatnonzero(empty), np.asarray(probs)[empty].argmax(axis=1)] = True
        return sets


def evaluate(sets: np.ndarray, labels: np.ndarray, n_classes: int | None = None) -> dict:
    """Coverage and efficiency of boolean set matrix against true labels."""
    sets = np.asarray(sets, dtype=bool)
    y = np.asarray(labels)
    n, k = sets.shape
    covered = sets[np.arange(n), y]
    sizes = sets.sum(axis=1)
    classes = np.unique(y)
    per_class = {int(c): float(covered[y == c].mean()) for c in classes}
    return {
        "coverage": float(covered.mean()),
        "mean_set_size": float(sizes.mean()),
        "singleton_share": float((sizes == 1).mean()),
        "empty_share": float((sizes == 0).mean()),
        "full_set_share": float((sizes == (n_classes or k)).mean()),
        "worst_class_coverage": float(min(per_class.values())),
        "n": int(n),
    }


class ClassConditionalConformal:
    """Mondrian / class-conditional split conformal: one threshold per TRUE class.

    Guarantee (under exchangeability within each class): P(y in set | y = c) >= 1 - alpha for every c.
    Marginal conformal only controls the average over classes and can leave hard classes badly covered.
    Price: each threshold uses only that class's calibration scores, so with few calibration samples per
    class the threshold is +inf (class always included) -> larger sets.
    """

    SCORES = ("lac", "aps_rand")

    def __init__(self, score: str = "lac", ensure_nonempty: bool = False, seed: int = 0):
        if score not in self.SCORES:
            raise ValueError(f"score must be one of {sorted(self.SCORES)}")
        self.score, self.ensure_nonempty = score, ensure_nonempty
        self._rng = np.random.default_rng(seed)
        self._true_scores: dict[int, np.ndarray] = {}
        self.n_classes: int | None = None

    def _scores_matrix(self, probs: np.ndarray) -> np.ndarray:
        if self.score == "aps_rand":
            before, p = _aps_parts(probs)
            return before + self._rng.random(len(p))[:, None] * p
        return lac_scores(probs)

    def calibrate(self, cal_probs: np.ndarray, cal_labels: np.ndarray) -> "ClassConditionalConformal":
        s = self._scores_matrix(cal_probs)
        y = np.asarray(cal_labels)
        self.n_classes = s.shape[1]
        self._true_scores = {c: s[y == c, c] for c in range(self.n_classes)}
        return self

    def thresholds(self, alpha: float) -> np.ndarray:
        if self.n_classes is None:
            raise RuntimeError("call calibrate() first")
        return np.array([conformal_quantile(self._true_scores[c], alpha) if len(self._true_scores[c]) else float("inf")
                         for c in range(self.n_classes)])

    def predict_sets(self, probs: np.ndarray, alpha: float) -> np.ndarray:
        q = self.thresholds(alpha)
        sets = self._scores_matrix(probs) <= q[None, :]
        if self.ensure_nonempty:
            empty = ~sets.any(axis=1)
            if empty.any():
                sets[np.flatnonzero(empty), np.asarray(probs)[empty].argmax(axis=1)] = True
        return sets


def missing_count_bucket(mask: np.ndarray, cap: int = 4) -> np.ndarray:
    """Bucket id = number of missing features per row, capped (``cap`` means ``cap`` or more)."""
    return np.minimum(np.asarray(mask, dtype=bool).sum(axis=1), cap).astype(int)


def missing_fraction_bucket(mask: np.ndarray, n_bins: int = 4) -> np.ndarray:
    """Bucket by the FRACTION of missing features: 0 = complete row, then ``n_bins`` equal-width bins over (0, 1]
    (ids 1..n_bins). Use instead of count buckets when the feature count is large (count buckets saturate)."""
    frac = np.asarray(mask, dtype=bool).mean(axis=1)
    inner = np.minimum(np.ceil(frac * n_bins).astype(int), n_bins)
    return np.where(frac == 0, 0, inner).astype(int)


class GroupConditionalConformal:
    """Mondrian conformal over arbitrary groups (here: missing-count buckets).

    One LAC threshold per group, computed only from calibration rows of that group, so coverage holds
    *conditionally on the group* under exchangeability within each group. A group with too few calibration
    rows (n < 1/alpha - 1) or unseen at calibration gets threshold +inf (full set): valid but uninformative.
    """

    def __init__(self, ensure_nonempty: bool = False):
        self.ensure_nonempty = ensure_nonempty
        self._scores: dict[int, np.ndarray] = {}

    def calibrate(self, cal_probs: np.ndarray, cal_labels: np.ndarray, cal_groups: np.ndarray) -> "GroupConditionalConformal":
        s = lac_scores(cal_probs)
        y, g = np.asarray(cal_labels), np.asarray(cal_groups)
        true = s[np.arange(len(y)), y]
        self._scores = {int(k): true[g == k] for k in np.unique(g)}
        return self

    def thresholds(self, alpha: float) -> dict[int, float]:
        if not self._scores:
            raise RuntimeError("call calibrate() first")
        return {k: conformal_quantile(v, alpha) for k, v in self._scores.items()}

    def predict_sets(self, probs: np.ndarray, groups: np.ndarray, alpha: float) -> np.ndarray:
        th = self.thresholds(alpha)
        g = np.asarray(groups)
        q = np.array([th.get(int(k), float("inf")) for k in g])
        sets = lac_scores(probs) <= q[:, None]
        if self.ensure_nonempty:
            empty = ~sets.any(axis=1)
            if empty.any():
                sets[np.flatnonzero(empty), np.asarray(probs)[empty].argmax(axis=1)] = True
        return sets
