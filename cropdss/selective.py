"""Selective prediction (abstention) for crop advice: risk-coverage curves for uncertainty scores, conformal and non-conformal.

An uncertainty score u (higher = less confident) ranks inputs; the system answers the ``coverage`` fraction with the LOWEST u and abstains on the rest.
Selective risk = top-1 error among answered inputs. AURC = mean risk over a coverage grid (lower is better). Scores compared in ``exp_missing_extras``:
conformal set size, 1 - max probability, 1 - margin, entropy, ensemble epistemic uncertainty (mutual information across independently seeded models,
a deep-ensemble-style critique baseline for MC-dropout, which needs torch) and the number of missing sensors.
"""

from __future__ import annotations

import numpy as np


def risk_coverage(uncertainty: np.ndarray, error: np.ndarray, n_grid: int = 20, tie_break: np.ndarray | None = None) -> dict:
    """Selective risk on a grid of answered fractions. ``tie_break`` (second sort key) resolves ties of discrete scores such as set size."""
    u = np.asarray(uncertainty, dtype=float)
    e = np.asarray(error, dtype=float)
    order = np.lexsort((np.zeros(len(u)) if tie_break is None else np.asarray(tie_break, dtype=float), u))
    cum_err = np.cumsum(e[order]) / np.arange(1, len(e) + 1)
    grid = np.linspace(1.0 / n_grid, 1.0, n_grid)
    risk = np.array([cum_err[max(0, int(round(c * len(e))) - 1)] for c in grid])
    return {"coverage": grid.tolist(), "risk": risk.tolist(), "aurc": float(risk.mean()), "risk_at_50": float(risk[np.searchsorted(grid, 0.5)]),
            "risk_at_80": float(risk[np.searchsorted(grid, 0.8)]), "risk_full": float(e.mean())}


def entropy(p: np.ndarray) -> np.ndarray:
    q = np.clip(np.asarray(p, dtype=float), 1e-12, 1.0)
    return -(q * np.log(q)).sum(axis=1)


def ensemble_mutual_information(prob_list: list[np.ndarray]) -> np.ndarray:
    """Epistemic part of an ensemble's uncertainty: H(mean p) - mean H(p_m) (>= 0)."""
    P = np.stack(prob_list)
    return entropy(P.mean(axis=0)) - np.mean([entropy(p) for p in P], axis=0)


def margin(p: np.ndarray) -> np.ndarray:
    s = np.sort(np.asarray(p, dtype=float), axis=1)
    return s[:, -1] - s[:, -2]
