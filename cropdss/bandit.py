"""Contextual bandits for continual learning from farmer feedback (Paper 4b / 'RL' direction).

Why a bandit and not full RL: a recommendation for a field-season does not change the next field's state, and feedback
arrives once per season, so the problem is a delayed-feedback *contextual bandit*. Safe exploration is obtained by letting
the learner choose only among the crops in the conformal set (``allowed``), which has coverage >= 1 - alpha of
containing the agronomically right crop. Everything here is tested on synthetic data; real deployment needs ethics approval,
off-policy evaluation first, and attention to non-stationarity (see docs).
"""

from __future__ import annotations

import numpy as np


class ArmwiseRidge:
    """K independent ridge regressions r ~ theta_k . phi_k(x); statistics refreshed only when ``flush`` is called
    (batch / season updates: feedback is delayed)."""

    def __init__(self, n_arms: int, dim: int, ridge: float = 1.0, discount: float = 1.0):
        self.K, self.d = n_arms, dim
        self.ridge, self.discount = ridge, discount                    # discount < 1: old seasons are forgotten at every flush (non-stationary prices)
        self.A = np.tile(ridge * np.eye(dim), (n_arms, 1, 1))          # committed statistics
        self.b = np.zeros((n_arms, dim))
        self._pend: list = []                                         # (arm, phi, reward) not yet committed
        self.n_seen = np.zeros(n_arms, dtype=int)

    def observe(self, arm: int, phi: np.ndarray, reward: float) -> None:
        self._pend.append((int(arm), np.asarray(phi, dtype=float), float(reward)))

    def flush(self) -> None:
        if self.discount < 1.0:                                       # exponential forgetting of the data part; the ridge prior is kept
            eye = self.ridge * np.eye(self.d)
            self.A = eye + self.discount * (self.A - eye)
            self.b = self.discount * self.b
        for arm, phi, r in self._pend:
            self.A[arm] += np.outer(phi, phi)
            self.b[arm] += r * phi
            self.n_seen[arm] += 1
        self._pend = []

    def theta(self) -> np.ndarray:
        return np.stack([np.linalg.solve(self.A[k], self.b[k]) for k in range(self.K)])

    def mean_and_var(self, phi: np.ndarray):
        """phi: (K, d) per-arm features of ONE context -> (mean (K,), quad (K,) = phi' A^-1 phi)."""
        th = self.theta()
        mean = np.einsum("kd,kd->k", th, phi)
        quad = np.array([phi[k] @ np.linalg.solve(self.A[k], phi[k]) for k in range(self.K)])
        return mean, quad


class SlidingWindowRidge(ArmwiseRidge):
    """Sliding-window variant (SW-LinUCB style, Cheung et al. 2019 / Russac et al. 2019 in spirit): only the last ``window`` flushed seasons count; older seasons are
    dropped exactly, instead of being down-weighted geometrically as with ``discount``. ``window=None`` keeps everything (identical to ``discount=1``)."""

    def __init__(self, n_arms: int, dim: int, ridge: float = 1.0, window: int | None = None):
        super().__init__(n_arms, dim, ridge, 1.0)
        self.window = window
        self._seasons: list = []                                       # per flushed season: (dA (K,d,d), db (K,d), dn (K,))

    def flush(self) -> None:
        dA, db, dn = np.zeros((self.K, self.d, self.d)), np.zeros((self.K, self.d)), np.zeros(self.K, dtype=int)
        for arm, phi, r in self._pend:
            dA[arm] += np.outer(phi, phi)
            db[arm] += r * phi
            dn[arm] += 1
        self._pend = []
        self._seasons.append((dA, db, dn))
        if self.window is not None:
            self._seasons = self._seasons[-self.window:]
        eye = self.ridge * np.eye(self.d)
        self.A = eye[None] + sum(x[0] for x in self._seasons)
        self.b = sum(x[1] for x in self._seasons)
        self.n_seen = sum(x[2] for x in self._seasons)


def _pick(score: np.ndarray, allowed: np.ndarray | None) -> int:
    if allowed is None:
        return int(np.argmax(score))
    s = np.where(allowed, score, -np.inf)
    return int(np.argmax(s)) if np.isfinite(s).any() else int(np.argmax(score))


class LinUCB:
    def __init__(self, n_arms: int, dim: int, beta: float = 1.0, ridge: float = 1.0):
        self.model, self.beta = ArmwiseRidge(n_arms, dim, ridge), beta

    def choose(self, phi: np.ndarray, allowed: np.ndarray | None = None, rng=None) -> int:
        mean, quad = self.model.mean_and_var(phi)
        return _pick(mean + self.beta * np.sqrt(quad), allowed)


class LinTS:
    """Linear Thompson sampling (Gaussian posterior with scale ``v``)."""

    def __init__(self, n_arms: int, dim: int, v: float = 0.3, ridge: float = 1.0):
        self.model, self.v = ArmwiseRidge(n_arms, dim, ridge), v

    def choose(self, phi: np.ndarray, allowed: np.ndarray | None = None, rng=None) -> int:
        g = rng if rng is not None else np.random.default_rng(0)
        m = self.model
        th = m.theta()
        draw = np.empty(m.K)
        for k in range(m.K):
            cov = self.v ** 2 * np.linalg.inv(m.A[k])
            draw[k] = g.multivariate_normal(th[k], cov) @ phi[k]
        return _pick(draw, allowed)
