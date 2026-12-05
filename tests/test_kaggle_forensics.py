"""The forensic test must flag an independent-feature generator as such, and must NOT claim independence when a class has correlated features."""
import numpy as np
import pandas as pd

from cropdss import exp_kaggle_forensics as e
from cropdss.constants import FEATURES


def _table(tmp_path, correlated: bool, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for c in range(5):
        lo = rng.uniform(0, 50, len(FEATURES))
        base = rng.uniform(lo, lo + 10, size=(80, len(FEATURES)))
        if correlated:
            base[:, 1] = base[:, 0] * 1.0 + rng.normal(0, 0.2, 80)
        df = pd.DataFrame(base, columns=FEATURES)
        df["label"] = f"c{c}"
        rows.append(df)
    p = tmp_path / "t.csv"
    pd.concat(rows).to_csv(p, index=False)
    return p


def test_independent_generator_has_no_significant_within_class_correlation(tmp_path):
    r = e.run(_table(tmp_path, False), n_repeats=1, n_null=10)
    assert r["within_class_correlation"]["holm_significant"] == 0
    assert abs(r["within_class_correlation"]["mean_abs_r"] - r["within_class_correlation"]["mean_abs_r_under_independence"]["mean"]) < 0.03


def test_correlated_features_are_detected(tmp_path):
    r = e.run(_table(tmp_path, True), n_repeats=1, n_null=10)
    assert r["within_class_correlation"]["holm_significant"] >= 5
    assert r["within_class_correlation"]["mean_abs_r"] > r["within_class_correlation"]["mean_abs_r_under_independence"]["p95"]
