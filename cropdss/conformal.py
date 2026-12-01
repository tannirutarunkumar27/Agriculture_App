"""Split conformal prediction for multi-class recommendation (ADR-002, Paper 3).

Returns a *set* of crops per input with a marginal coverage guarantee
P(y in set) >= 1 - alpha **if calibration and test data are exchangeable**.
That assumption is what breaks under shift/missingness, so ``evaluate`` reports coverage,
set size, singleton/empty share and worst-class coverage so the break is visible.

Scores
  lac : s = 1 - p_y                                   (smallest sets on average)
  aps : s = sum of probabilities >= p_y (non-randomised, conservative; may give empty sets)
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

    def __init__(self, score: str = "lac"):
        if score not in SCORERS:
            raise ValueError(f"score must be one of {sorted(SCORERS)}")
        self.score = score
        self._scorer = SCORERS[score]
        self.cal_true_scores: np.ndarray | None = None

    def calibrate(self, cal_probs: np.ndarray, cal_labels: np.ndarray) -> "SplitConformal":
        s = self._scorer(cal_probs)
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
        return self._scorer(probs) <= q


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
