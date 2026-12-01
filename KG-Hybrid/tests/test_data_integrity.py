"""Split integrity / leakage tests on the committed CSVs (no torch needed)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
F = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


@pytest.fixture(scope="module")
def raw():
    d = ROOT / "data"
    full = pd.read_csv(d / "raw/Crop_recommendation.csv")
    parts = {k: pd.read_csv(d / f"interim/{k}_raw.csv") for k in ("train", "validation", "test")}
    return full, parts


def _keys(df):
    return set(map(tuple, df[F].round(6).to_numpy()))


def test_split_sizes_and_coverage(raw):
    full, p = raw
    assert sum(len(v) for v in p.values()) == len(full) == 2200
    assert (len(p["train"]), len(p["validation"]), len(p["test"])) == (1540, 330, 330)


def test_splits_are_disjoint_no_row_leakage(raw):
    _, p = raw
    tr, va, te = (_keys(p[k]) for k in ("train", "validation", "test"))
    assert not tr & va and not tr & te and not va & te


def test_stratified_every_class_in_every_split(raw):
    _, p = raw
    for name, df in p.items():
        assert df.label.nunique() == 22, name
    counts = p["test"].label.value_counts()
    assert counts.min() >= 14 and counts.max() <= 16          # 15 per class expected


def test_no_duplicate_feature_rows_in_full_data(raw):
    full, _ = raw
    assert full.duplicated(subset=F).sum() == 0


def test_processed_rows_match_scaled_raw():
    """processed/*.csv must be a pure function of interim/*_raw.csv (catches stale artefacts)."""
    import joblib, warnings
    warnings.simplefilter("ignore")
    sc = joblib.load(ROOT / "data/processed/scaler.pkl")
    for k in ("train", "validation", "test"):
        r = pd.read_csv(ROOT / f"data/interim/{k}_raw.csv")[F].to_numpy(np.float64)
        z = pd.read_csv(ROOT / f"data/processed/{k}.csv")[F].to_numpy(np.float64)
        np.testing.assert_allclose(sc.transform(r), z, atol=1e-4, err_msg=k)


def test_scaler_fit_on_train_only():
    import joblib, warnings
    warnings.simplefilter("ignore")
    sc = joblib.load(ROOT / "data/processed/scaler.pkl")
    tr = pd.read_csv(ROOT / "data/interim/train_raw.csv")[F].to_numpy(np.float64)
    np.testing.assert_allclose(sc.mean_, tr.mean(axis=0), rtol=1e-4)
