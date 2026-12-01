"""Missing-data simulators with explicit masks (replaces the "set to 0.0" test, review #13).

``mask[i, j] == True`` means cell (i, j) is missing. Models that can use the mask should
receive it; imputation baselines receive ``apply_mask(X, mask)`` (NaN-filled).

Achieved rates match the target for rate <= ~0.5; above that the MAR/MNAR weight clipping
lowers them slightly (documented, and asserted in tests).
"""

from __future__ import annotations

import numpy as np


def _rng(seed_or_rng):
    return seed_or_rng if isinstance(seed_or_rng, np.random.Generator) else np.random.default_rng(seed_or_rng)


def _weights_from_rank(v: np.ndarray) -> np.ndarray:
    """0.5 .. 1.5 by rank (mean 1.0), so mean(p) ~ rate."""
    ranks = v.argsort().argsort() / max(len(v) - 1, 1)
    return 0.5 + ranks


def mcar(X: np.ndarray, rate: float, rng=0) -> np.ndarray:
    """Missing completely at random: every cell independently with probability ``rate``."""
    return _rng(rng).random(X.shape) < rate


def mar(X: np.ndarray, rate: float, driver: int, rng=0) -> np.ndarray:
    """Missing at random: probability of missingness in every *other* column rises with the
    (always observed) driver column's value."""
    g = _rng(rng)
    n, d = X.shape
    p = np.clip(rate * _weights_from_rank(X[:, driver]), 0.0, 1.0)
    mask = g.random((n, d)) < p[:, None]
    mask[:, driver] = False
    return mask


def mnar(X: np.ndarray, rate: float, rng=0) -> np.ndarray:
    """Missing not at random: each cell's own value drives its probability of being missing
    (larger values more likely missing)."""
    g = _rng(rng)
    mask = np.zeros(X.shape, dtype=bool)
    for j in range(X.shape[1]):
        p = np.clip(rate * _weights_from_rank(X[:, j]), 0.0, 1.0)
        mask[:, j] = g.random(X.shape[0]) < p
    return mask


def block_missing(X: np.ndarray, groups: list[list[int]], rate: float, rng=0) -> np.ndarray:
    """Whole column groups vanish together, e.g. N,P,K when no lab soil test was done."""
    g = _rng(rng)
    mask = np.zeros(X.shape, dtype=bool)
    for cols in groups:
        drop = g.random(X.shape[0]) < rate
        mask[np.ix_(drop, cols)] = True
    return mask


def apply_mask(X: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Return a float copy of X with NaN at masked cells (X itself is not modified)."""
    out = np.array(X, dtype=float, copy=True)
    out[mask] = np.nan
    return out


def mcar_heterogeneous(X: np.ndarray, max_rate: float, rng=0) -> np.ndarray:
    """Per-ROW missing rate r_i ~ U(0, max_rate), cells then missing independently with prob r_i.
    Mimics deployment where some devices are nearly complete and others lose most sensors."""
    g = _rng(rng)
    r = g.uniform(0.0, max_rate, size=(X.shape[0], 1))
    return g.random(X.shape) < r
