"""CP-MDA-Exact style mask-conditional conformal (Zaffran et al., ICML 2023; *my reconstruction*, to be checked
against the algorithm box in arXiv 2306.02732).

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

from .conformal import conformal_quantile, lac_scores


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
