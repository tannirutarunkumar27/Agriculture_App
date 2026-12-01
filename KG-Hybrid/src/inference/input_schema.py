"""Input parsing and validation for the production recommender.

Deliberately free of torch/xgboost so it can be unit-tested anywhere.

Why this exists (see docs/03_code_review.md #1, #7):
  * every model in this repo is trained on z-scored features, so raw sensor values
    MUST be passed through the fitted StandardScaler before any model/imputer sees them;
  * ``np.isnan("")`` raises TypeError, and nothing rejected physically impossible values.
"""

from __future__ import annotations

import math
from typing import Mapping

import numpy as np

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

# Physically impossible outside these -> reject (raise InputError).
HARD_BOUNDS = {
    "N": (0.0, 1000.0),
    "P": (0.0, 1000.0),
    "K": (0.0, 1000.0),
    "temperature": (-20.0, 60.0),   # deg C
    "humidity": (0.0, 100.0),       # % relative humidity
    "ph": (0.0, 14.0),
    "rainfall": (0.0, 5000.0),      # mm
}

# Range observed in the Kaggle training data (data/interim/*_raw.csv). Outside it the
# models are extrapolating; accept the input but flag it and disable the early exit.
TRAIN_RANGE = {
    "N": (0.0, 140.0),
    "P": (5.0, 145.0),
    "K": (5.0, 205.0),
    "temperature": (8.8, 43.7),
    "humidity": (14.0, 100.0),
    "ph": (3.5, 9.94),
    "rainfall": (20.2, 298.6),
}


class InputError(ValueError):
    """The request is malformed or physically impossible."""


def _is_missing(val) -> bool:
    if val is None:
        return True
    if isinstance(val, str):
        return val.strip() == ""
    if isinstance(val, float) and math.isnan(val):
        return True
    return False


def parse_features(input_dict: Mapping[str, object]):
    """Return ``(raw, missing, warnings)``.

    raw      : float32 array (1, 7) in *physical units*, NaN where missing
    missing  : feature names that were absent/None/""/NaN
    warnings : features that are valid but outside the training range

    Raises InputError for non-numeric, non-finite, boolean or physically impossible values
    and for unknown keys (typos such as "Ph" must not silently become "missing").
    """
    unknown = sorted(set(input_dict) - set(FEATURES))
    if unknown:
        raise InputError(f"unknown feature(s): {', '.join(unknown)}")

    values, missing, warnings = [], [], []
    for feat in FEATURES:
        val = input_dict.get(feat)
        if _is_missing(val):
            values.append(np.nan)
            missing.append(feat)
            continue
        if isinstance(val, bool):
            raise InputError(f"{feat}: boolean is not a valid measurement")
        try:
            num = float(val)
        except (TypeError, ValueError):
            raise InputError(f"{feat}: not a number ({val!r})") from None
        if not math.isfinite(num):
            raise InputError(f"{feat}: must be finite ({val!r})")
        lo, hi = HARD_BOUNDS[feat]
        if not lo <= num <= hi:
            raise InputError(f"{feat}: {num} outside physical range [{lo}, {hi}]")
        tlo, thi = TRAIN_RANGE[feat]
        if not tlo <= num <= thi:
            warnings.append(feat)
        values.append(num)

    return np.array(values, dtype=np.float32).reshape(1, -1), missing, warnings


def to_model_space(raw: np.ndarray, scaler) -> np.ndarray:
    """Apply the fitted StandardScaler. NaNs are preserved so an imputer fit on
    z-scored training data can fill them afterwards."""
    return scaler.transform(raw).astype(np.float32)
