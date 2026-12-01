"""Paper 4 mechanics: net return, mean-CVaR ranking inside a conformal set, regret.

ALL economics here are SYNTHETIC (see ``exp_economics``): this module is tested for mechanics, not for any claim
about real Manipur prices or costs (no cost series was found; see docs/research/reports).

Conventions: returns are net return per hectare, ``R = yield * price - cost``; larger is better. ``cvar`` is the LOWER-tail
conditional value at risk: the mean of the worst ``tail`` share of scenarios (so a bigger CVaR is safer).
"""

from __future__ import annotations

import numpy as np


def net_return(yield_, price, cost):
    return np.asarray(yield_, dtype=float) * np.asarray(price, dtype=float) - np.asarray(cost, dtype=float)


def cvar(returns: np.ndarray, tail: float = 0.1, axis: int = 0) -> np.ndarray:
    """Lower-tail CVaR: mean of the worst ceil(tail * n) scenarios along ``axis``."""
    if not 0.0 < tail <= 1.0:
        raise ValueError("tail must be in (0, 1]")
    r = np.sort(np.asarray(returns, dtype=float), axis=axis)
    k = max(1, int(np.ceil(tail * r.shape[axis] - 1e-9)))
    return np.take(r, np.arange(k), axis=axis).mean(axis=axis)


def mean_cvar_score(returns: np.ndarray, lam: float, tail: float = 0.1, axis: int = 0) -> np.ndarray:
    """(1-lam) * mean + lam * CVaR_tail, along the scenario axis. lam = 0 is risk-neutral, lam = 1 is pure CVaR."""
    if not 0.0 <= lam <= 1.0:
        raise ValueError("lam must be in [0, 1]")
    r = np.asarray(returns, dtype=float)
    return (1.0 - lam) * r.mean(axis=axis) + lam * cvar(r, tail, axis)


def choose_in_set(scores: np.ndarray, sets: np.ndarray) -> np.ndarray:
    """Per row, the allowed crop (``sets`` True) with the highest score. Rows with an empty set pick the global best."""
    s = np.where(np.asarray(sets, dtype=bool), np.asarray(scores, dtype=float), -np.inf)
    empty = ~np.isfinite(s).any(axis=1)
    out = s.argmax(axis=1)
    if empty.any():
        out[empty] = np.asarray(scores)[empty].argmax(axis=1)
    return out


def regret(true_values: np.ndarray, choice: np.ndarray) -> np.ndarray:
    """Per row: best achievable value minus the value of the chosen crop (>= 0)."""
    v = np.asarray(true_values, dtype=float)
    return v.max(axis=1) - v[np.arange(len(v)), np.asarray(choice)]
