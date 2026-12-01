"""Soft ways to use crop-requirement knowledge (and class priors) at inference time (Paper 2 improvement).

Hard masks delete a class whenever its envelope is violated, so a wrong/conflicting prior removes the TRUE class
(measured: -5 pp for EcoCrop, -33 pp for the AgriField table). The alternatives below can never delete a class:

  logit_adjust   log p' = log p - tau * log pi_c                 class-prior correction (Menon et al., post-hoc)
  soft_margin    log p' = log p + lambda * s_c(x)                 s_c = capped sum of log smoothed margins
  linear_pool    p' = (1 - w) p + w q(x),  q_c ~ exp(s_c)         keeps >= (1-w) p_true: cannot delete the truth

Smoothed margin m~ = (m + alpha) / (1 + alpha) in [alpha/(1+alpha), 1]; uncovered cells are neutral (log 1 = 0);
s_c is clipped at -B nats. Strength (tau, lambda, w) is chosen on OUT-OF-FOLD base probabilities by class-balanced
log-loss, and the grids contain 0, i.e. "ignore the prior".
"""

from __future__ import annotations

import numpy as np

EPS = 1e-12


def prior_score(margins: np.ndarray, alpha: float = 0.05, cap: float = 3.0) -> np.ndarray:
    """margins: (n, n_crops, n_features) with NaN where no rule. Returns s (n, n_crops) <= 0."""
    m = np.where(np.isnan(margins), 1.0, margins)
    s = np.log((m + alpha) / (1.0 + alpha)).sum(axis=2)
    return np.maximum(s, -cap)


def logit_adjust(probs: np.ndarray, class_freq: np.ndarray, tau: float) -> np.ndarray:
    lp = np.log(np.clip(probs, EPS, 1.0)) - tau * np.log(np.clip(class_freq, EPS, 1.0))[None, :]
    return _softmax(lp)


def soft_margin(probs: np.ndarray, score: np.ndarray, lam: float) -> np.ndarray:
    return _softmax(np.log(np.clip(probs, EPS, 1.0)) + lam * score)


def linear_pool(probs: np.ndarray, score: np.ndarray, w: float) -> np.ndarray:
    q = _softmax(score)
    return (1.0 - w) * probs + w * q


def _softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def balanced_logloss(probs: np.ndarray, y: np.ndarray) -> float:
    """Class-balanced log-loss: every class gets equal total weight (rare classes are not drowned out)."""
    y = np.asarray(y)
    counts = np.bincount(y, minlength=probs.shape[1]).astype(float)
    w = 1.0 / np.maximum(counts[y], 1.0)
    nll = -np.log(np.clip(probs[np.arange(len(y)), y], EPS, 1.0))
    return float((w * nll).sum() / w.sum())


def choose_strength(apply_fn, grid, oof_probs: np.ndarray, y: np.ndarray) -> float:
    """Return the grid value minimising class-balanced OOF log-loss; ties go to the SMALLEST value (grid[0] = 0)."""
    losses = [balanced_logloss(apply_fn(oof_probs, g), y) for g in grid]
    return float(grid[int(np.argmin(losses))])
