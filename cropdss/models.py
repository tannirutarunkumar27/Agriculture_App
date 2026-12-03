"""Base-model factories shared by all experiments (previously copy-pasted in four modules).

Hyper-parameters are frozen presets so results stay comparable across papers; change a preset only by
adding a NEW name, never by editing an existing one (it would silently change committed results).
"""

from __future__ import annotations

from typing import Callable

from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier


def random_forest_100(seed: int) -> RandomForestClassifier:
    return RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)


def random_forest_reg_100(seed: int) -> RandomForestRegressor:
    """Regression counterpart of ``random_forest_100`` (new name: yield forecasting on the real panel)."""
    return RandomForestRegressor(n_estimators=100, min_samples_leaf=2, random_state=seed, n_jobs=-1)


def xgboost_100(seed: int) -> XGBClassifier:
    return XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, subsample=0.8, colsample_bytree=0.8,
                         random_state=seed, n_jobs=-1, tree_method="hist", verbosity=0)


def xgboost_small(seed: int) -> XGBClassifier:
    """Faster preset used where many model fits are needed (Paper 2 arms)."""
    return XGBClassifier(n_estimators=60, max_depth=4, learning_rate=0.2, subsample=0.8, colsample_bytree=0.8,
                         random_state=seed, n_jobs=-1, tree_method="hist", verbosity=0)


def decision_tree_full(seed: int) -> DecisionTreeClassifier:
    return DecisionTreeClassifier(random_state=seed)


def logistic_regression(seed: int):
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))


PRESETS: dict[str, Callable[[int], object]] = {
    "decision_tree_full": decision_tree_full,
    "random_forest_100": random_forest_100,
    "random_forest_reg_100": random_forest_reg_100,
    "xgboost_100": xgboost_100,
    "xgboost_small": xgboost_small,
    "logistic_regression": logistic_regression,
}


def factories(seed: int, names: tuple[str, ...]) -> dict[str, Callable[[], object]]:
    """{name: zero-arg constructor} for the requested presets."""
    return {n: (lambda n=n: PRESETS[n](seed)) for n in names}
