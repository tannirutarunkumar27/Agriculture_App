"""Model-side handling of missing inputs (ranked item 1 of the improvement report).

Strategies (all fit on training data only; ``mean_`` is the TRAIN mean):
  impute_mean    train on complete rows; at prediction mean-impute masked cells          (first-pass baseline)
  impute_aug     train on complete rows + randomly MASKED copies (mean-imputed)
  indicator_aug  as impute_aug plus the missing-indicator columns as extra features
  native_plain   train on complete rows; masked cells passed as NaN (GBDT/RF default directions)
  native_aug     train on complete rows + masked copies with NaN preserved (the model learns missing directions)

Augmentation draws a per-row rate r ~ U(0, max_rate) for each of ``copies`` masked copies; copies of one row
must never straddle a train/test boundary (callers split BEFORE augmenting).
"""

from __future__ import annotations

import numpy as np

from .models import PRESETS

STRATEGIES = ("impute_mean", "impute_aug", "indicator_aug", "native_plain", "native_aug")
BASES = {"xgb": "xgboost_100", "rf": "random_forest_100"}


def augment(X: np.ndarray, y: np.ndarray, rng, copies: int = 3, max_rate: float = 0.5):
    """Return (X_aug, mask_aug, y_aug): clean rows first, then ``copies`` masked copies. mask True = missing."""
    g = rng if isinstance(rng, np.random.Generator) else np.random.default_rng(rng)
    n, d = X.shape
    masks = [np.zeros((n, d), dtype=bool)]
    for _ in range(copies):
        r = g.uniform(0.0, max_rate, size=(n, 1))
        masks.append(g.random((n, d)) < r)
    return np.vstack([X] * (copies + 1)), np.vstack(masks), np.tile(y, copies + 1)


class MissingPipeline:
    def __init__(self, strategy: str, base: str, seed: int = 0, copies: int = 3, max_rate: float = 0.5):
        if strategy not in STRATEGIES:
            raise ValueError(f"strategy must be one of {STRATEGIES}")
        if base not in BASES:
            raise ValueError(f"base must be one of {sorted(BASES)}")
        self.strategy, self.base, self.seed, self.copies, self.max_rate = strategy, base, seed, copies, max_rate
        self.model = PRESETS[BASES[base]](seed)
        self.mean_: np.ndarray | None = None

    # ---- feature construction
    def _features(self, X: np.ndarray, mask: np.ndarray | None) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        m = np.zeros(X.shape, dtype=bool) if mask is None else np.asarray(mask, dtype=bool)
        Xm = np.where(m, np.nan, X)
        if self.strategy.startswith("native"):
            return Xm
        Xi = np.where(np.isnan(Xm), self.mean_, Xm)
        return np.hstack([Xi, m.astype(float)]) if self.strategy == "indicator_aug" else Xi

    def fit(self, X: np.ndarray, y: np.ndarray) -> "MissingPipeline":
        X = np.asarray(X, dtype=float)
        self.mean_ = X.mean(axis=0)
        if self.strategy in ("impute_mean", "native_plain"):
            Xa, ma, ya = X, np.zeros(X.shape, dtype=bool), np.asarray(y)
        else:
            Xa, ma, ya = augment(X, np.asarray(y), self.seed, self.copies, self.max_rate)
        self.model.fit(self._features(Xa, ma), ya)
        return self

    def predict_proba(self, X: np.ndarray, mask: np.ndarray | None = None) -> np.ndarray:
        return self.model.predict_proba(self._features(X, mask))
