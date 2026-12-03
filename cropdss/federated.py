"""Federated learning of a linear yield-change model with NATURAL clients (districts), in plain numpy.

Why plain numpy: Flower needs Python >= 3.11 and a ray pin that excludes native Windows; the algorithms compared here (local, central, FedAvg,
FedProx, personalised fine-tuning) are small and exactly specified, and a numpy reference is also what a framework run should be checked against.
Everything is a SIMULATION on one machine: no secure aggregation, no differential privacy, no communication. Standardisation uses statistics
pooled over the training clients, which a real deployment would have to compute securely.

Model: w in R^p (last coordinate is the intercept), squared loss + (lam/2)||w||^2 (intercept unpenalised).
"""

from __future__ import annotations

import numpy as np


def add_intercept(X: np.ndarray) -> np.ndarray:
    return np.hstack([np.asarray(X, dtype=float), np.ones((len(X), 1))])


def ridge_fit(X: np.ndarray, y: np.ndarray, lam: float) -> np.ndarray:
    """Closed-form ridge on intercept-augmented X (the intercept is not penalised): the CENTRAL (pooled-data) solution."""
    A = X.T @ X / len(X)
    reg = lam * np.eye(X.shape[1])
    reg[-1, -1] = 0.0
    return np.linalg.solve(A + reg + 1e-12 * np.eye(X.shape[1]), X.T @ y / len(X))


def predict(X: np.ndarray, w: np.ndarray) -> np.ndarray:
    return X @ w


def local_sgd(w0, X, y, epochs: int, lr: float, lam: float, batch: int, rng, prox_center=None, mu: float = 0.0) -> np.ndarray:
    """One client's local update: minibatch SGD on its own rows, optionally with the FedProx term (mu/2)||w - w_global||^2."""
    w = w0.copy()
    n = len(y)
    for _ in range(epochs):
        order = rng.permutation(n)
        for s in range(0, n, batch):
            idx = order[s: s + batch]
            g = X[idx].T @ (X[idx] @ w - y[idx]) / len(idx)
            reg = lam * w
            reg[-1] = 0.0
            g = g + reg
            if prox_center is not None and mu > 0:
                g = g + mu * (w - prox_center)
            w = w - lr * g
    return w


def fedavg(clients: list[tuple[np.ndarray, np.ndarray]], rounds: int, epochs: int, lr: float, lam: float, batch: int = 32, mu: float = 0.0,
           seed: int = 0, track=None) -> np.ndarray:
    """FedAvg (mu = 0) / FedProx (mu > 0). ``clients`` = [(X_k, y_k)] intercept-augmented; the aggregate is weighted by n_k. ``track`` (optional
    callable w -> value) is evaluated after every round and the list of values is returned as the second result."""
    rng = np.random.default_rng(seed)
    p = clients[0][0].shape[1]
    w = np.zeros(p)
    sizes = np.array([len(y) for _, y in clients], dtype=float)
    hist = []
    for _ in range(rounds):
        locals_ = [local_sgd(w, X, y, epochs, lr, lam, batch, rng, prox_center=w if mu > 0 else None, mu=mu) for X, y in clients]
        w = np.sum([wk * sk for wk, sk in zip(locals_, sizes, strict=True)], axis=0) / sizes.sum()
        if track is not None:
            hist.append(track(w))
    return (w, hist) if track is not None else w


def personalise(w_global, X, y, steps_epochs: int, lr: float, lam: float, batch: int, seed: int) -> np.ndarray:
    """Local fine-tuning of the global model on one client's own training rows (only possible for clients that took part)."""
    return local_sgd(w_global, X, y, steps_epochs, lr, lam, batch, np.random.default_rng(seed))


def communication_cost(rounds: int, n_clients: int, n_params: int, bytes_per_param: int = 8) -> int:
    """Bytes exchanged by FedAvg: every round each client downloads and uploads the full parameter vector."""
    return int(rounds * n_clients * n_params * bytes_per_param * 2)
