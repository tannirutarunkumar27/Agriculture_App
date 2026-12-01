"""Smoke/behaviour tests for the model-side x conformal experiment (tiny synthetic table, bundled sklearn data)."""
import numpy as np
import pandas as pd

from cropdss import exp_missing as em
from cropdss.constants import FEATURES


def tiny_csv(tmp_path, n_per=70, k=4, seed=0):
    rng = np.random.default_rng(seed)
    centers = np.random.default_rng(5).normal(0, 3, size=(k, 7))
    rows = [pd.DataFrame(centers[c] + rng.normal(0, 1.2, (n_per, 7)), columns=FEATURES).assign(label=f"c{c}") for c in range(k)]
    p = tmp_path / "t.csv"; pd.concat(rows).to_csv(p, index=False); return p


def test_structure_methods_and_buckets(tmp_path):
    m = em.run(tiny_csv(tmp_path), seed=0, n_repeats=2, scenarios=(("mcar", 0.4), ("block", 0.4)),
               strategies=("impute_mean", "native_aug"), bases=("rf",), exact_scenarios=(("mcar", 0.4),),
               exact_strategies=("native_aug",))
    r = m["results"]["rf"]
    assert set(r) == {"impute_mean", "native_aug"}
    assert set(r["native_aug"]["mcar_0.4"]) == {"clean_cal", "marginal_matched", "marginal_matched_apsrand", "bucket_matched",
                                                   "cp_mda_exact", "cp_mda_nested", "cp_mda_exact_ref", "cp_mda_nested_ref"}
    assert set(r["native_aug"]["block_0.4"]) == {"clean_cal", "marginal_matched", "marginal_matched_apsrand", "bucket_matched"}   # exact/nested only where requested
    assert "cp_mda_exact" not in r["impute_mean"]["mcar_0.4"]
    one = r["native_aug"]["mcar_0.4"]["bucket_matched"]
    assert set(one["bucket_n_mean"]) == {"0", "1", "2", "3", "4"} and one["coverage"]["mean"] > 0.7
    assert "native_aug" in m["paired_vs_impute_mean"]["rf"] and "marginal_matched" in m["paired_vs_impute_mean"]["rf"]["native_aug"]["mcar_0.4"]
    assert "reconstructions" in m["protocol"]["note"]


def test_masked_training_shrinks_sets_and_clean_calibration_undercovers(tmp_path):
    m = em.run(tiny_csv(tmp_path, n_per=120), seed=1, n_repeats=4, scenarios=(("mcar", 0.4),),
               strategies=("impute_mean", "native_aug"), bases=("rf",), exact_scenarios=(), exact_strategies=())
    r = m["results"]["rf"]
    assert r["native_aug"]["mcar_0.4"]["marginal_matched"]["accuracy"]["mean"] > r["impute_mean"]["mcar_0.4"]["marginal_matched"]["accuracy"]["mean"]
    d = m["paired_vs_impute_mean"]["rf"]["native_aug"]["mcar_0.4"]["marginal_matched"]
    assert d["d_set_size"]["mean"] < 0 and d["d_accuracy"]["mean"] > 0                    # better model => smaller sets at the same coverage
    assert r["impute_mean"]["mcar_0.4"]["clean_cal"]["coverage"]["mean"] < 0.9 - 0.03    # first-pass failure mode reproduced


def test_runs_on_a_bundled_non_agricultural_dataset():
    m = em.run(None, dataset="wine", seed=0, n_repeats=2, scenarios=(("mcar", 0.3),), strategies=("native_aug",),
               bases=("rf",), exact_scenarios=(), exact_strategies=())
    assert m["protocol"]["dataset"] == "wine" and m["protocol"]["n_classes"] == 3


def test_fraction_buckets_mode_and_validation():
    import pytest
    m = em.run(None, dataset="digits", seed=0, n_repeats=1, scenarios=(("mcar", 0.4),), strategies=("native_aug",),
               bases=("rf",), exact_scenarios=(), exact_strategies=(), bucket_mode="fraction")
    one = m["results"]["rf"]["native_aug"]["mcar_0.4"]["bucket_matched"]
    assert m["protocol"]["bucket_mode"] == "fraction"
    assert sum(one["bucket_n_mean"].values()) > 400                       # every test row is bucketed
    assert one["bucket_n_mean"]["4"] < 5 and one["bucket_n_mean"]["2"] > 100   # 40% MCAR on 64 features -> middle bins, not "4+"
    with pytest.raises(ValueError):
        em.run(None, dataset="wine", n_repeats=1, bucket_mode="nope")


def test_pattern_level_coverage_cal_size_and_nested(tmp_path, monkeypatch):
    monkeypatch.setattr(em, "MIN_PATTERN", 5)   # with 7 features at 40% MCAR the commonest pattern has p = 0.6**7 = 2.8%
    m = em.run(tiny_csv(tmp_path, n_per=200), seed=0, n_repeats=4, scenarios=(("mcar", 0.4),), strategies=("native_aug",),
               bases=("rf",), exact_scenarios=(("mcar", 0.4),), exact_strategies=("native_aug",), cal_size=120, nested_aug=10)
    assert m["protocol"]["cal_size"] == 120 and m["protocol"]["nested_aug"] == 10
    for method in ("marginal_matched", "bucket_matched", "cp_mda_exact", "cp_mda_nested"):
        pl = m["results"]["rf"]["native_aug"]["mcar_0.4"][method]["pattern_level"]
        assert pl is not None and pl["n_patterns_evaluated"] >= 2 and 0.0 <= pl["worst_pattern_coverage"] <= pl["mean_pattern_coverage"] <= 1.0
        assert set(pl["worst_pattern"]) <= {"0", "1"} and len(pl["worst_pattern"]) == 7
