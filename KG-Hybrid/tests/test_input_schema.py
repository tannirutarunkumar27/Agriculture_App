"""Regression tests for docs/03_code_review.md #1 (missing scaler) and #7 (input validation).

No torch / xgboost needed.
"""
import math
import warnings

import joblib
import numpy as np
import pandas as pd
import pytest

from src.inference.input_schema import (
    FEATURES, InputError, parse_features, to_model_space,
)

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]
GOOD = dict(N=90, P=42, K=43, temperature=20.9, humidity=82.0, ph=6.5, rainfall=203.0)


@pytest.fixture(scope="module")
def scaler():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # sklearn minor-version pickle warning
        return joblib.load(ROOT / "data/processed/scaler.pkl")


def test_scaler_reproduces_processed_training_rows(scaler):
    """Root cause check: raw units -> scaler -> must equal the z-scored rows the models saw."""
    raw = pd.read_csv(ROOT / "data/interim/train_raw.csv")[FEATURES].head(20).to_numpy(np.float32)
    z = pd.read_csv(ROOT / "data/processed/train.csv")[FEATURES].head(20).to_numpy(np.float32)
    np.testing.assert_allclose(to_model_space(raw, scaler), z, atol=1e-4)


def test_raw_units_are_not_model_space(scaler):
    raw, _, _ = parse_features(GOOD)
    assert np.abs(raw).max() > 50                      # physical units (rainfall=203)
    assert np.abs(to_model_space(raw, scaler)).max() < 5   # z-scores


def test_parse_complete_input():
    raw, missing, warn = parse_features(GOOD)
    assert raw.shape == (1, 7) and raw.dtype == np.float32
    assert missing == [] and warn == []


@pytest.mark.parametrize("empty", [None, "", "   ", float("nan")])
def test_missing_markers_are_treated_as_missing(empty):
    raw, missing, _ = parse_features({**GOOD, "ph": empty})   # "" used to raise TypeError
    assert missing == ["ph"] and math.isnan(raw[0, FEATURES.index("ph")])


def test_absent_key_is_missing():
    d = dict(GOOD); d.pop("K")
    assert parse_features(d)[1] == ["K"]


def test_nan_survives_scaling(scaler):
    raw, _, _ = parse_features({**GOOD, "N": None})
    z = to_model_space(raw, scaler)
    assert math.isnan(z[0, 0]) and not np.isnan(z[0, 1:]).any()


@pytest.mark.parametrize("bad", [
    {"ph": 20}, {"ph": -1}, {"humidity": 130}, {"rainfall": -5}, {"temperature": 200},
    {"N": "abc"}, {"N": float("inf")}, {"P": True},
])
def test_impossible_or_malformed_values_rejected(bad):
    with pytest.raises(InputError):
        parse_features({**GOOD, **bad})


def test_unknown_key_rejected_not_silently_missing():
    with pytest.raises(InputError, match="Ph"):
        parse_features({**{k: v for k, v in GOOD.items() if k != "ph"}, "Ph": 6.5})


def test_valid_but_outside_training_range_is_flagged():
    _, _, warn = parse_features({**GOOD, "rainfall": 900})
    assert warn == ["rainfall"]


def test_numeric_strings_accepted():
    raw, missing, _ = parse_features({**GOOD, "N": "90"})
    assert raw[0, 0] == 90 and missing == []
