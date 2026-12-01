"""Split generators with leakage guards (ADR-005).

Random repeated stratified CV for sanity checks; group/leave-group-out for the shift-aware
protocol (leave-district, leave-year, leave-field). Every generator yields index arrays and
can be verified with ``assert_disjoint_*``.
"""

from __future__ import annotations

from typing import Iterator, Sequence

import numpy as np
from sklearn.model_selection import GroupKFold, RepeatedStratifiedKFold


def repeated_stratified_kfold(y: Sequence, n_splits: int = 5, n_repeats: int = 10, seed: int = 0
                              ) -> Iterator[tuple[int, int, np.ndarray, np.ndarray]]:
    """Yield (repeat, fold, train_idx, test_idx)."""
    rskf = RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=seed)
    for i, (tr, te) in enumerate(rskf.split(np.zeros(len(y)), y)):
        yield i // n_splits, i % n_splits, tr, te


def leave_group_out(groups: Sequence) -> Iterator[tuple[object, np.ndarray, np.ndarray]]:
    """Yield (held_out_group, train_idx, test_idx), one split per distinct group."""
    groups = np.asarray(groups)
    if len(np.unique(groups)) < 2:
        raise ValueError("need at least 2 distinct groups")
    for g in np.unique(groups):
        te = np.flatnonzero(groups == g)
        tr = np.flatnonzero(groups != g)
        yield g, tr, te


def group_kfold(groups: Sequence, n_splits: int = 5) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    groups = np.asarray(groups)
    if len(np.unique(groups)) < n_splits:
        raise ValueError("fewer groups than folds")
    yield from GroupKFold(n_splits=n_splits).split(np.zeros(len(groups)), groups=groups)


def assert_disjoint_rows(train_idx: np.ndarray, test_idx: np.ndarray) -> None:
    if np.intersect1d(train_idx, test_idx).size:
        raise AssertionError("row leakage: train and test share indices")


def assert_disjoint_groups(groups: Sequence, train_idx: np.ndarray, test_idx: np.ndarray) -> None:
    groups = np.asarray(groups)
    shared = np.intersect1d(groups[train_idx], groups[test_idx])
    if shared.size:
        raise AssertionError(f"group leakage: {shared[:5].tolist()} appear in both train and test")
