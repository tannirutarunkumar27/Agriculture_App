"""Smoke/behaviour test of the conformal experiment on a tiny synthetic crop table."""
import numpy as np
import pandas as pd

from cropdss import exp_conformal as ec


def tiny_csv(tmp_path, n_per=60, k=4, seed=0):
    rng = np.random.default_rng(seed)
    centers = np.random.default_rng(5).normal(0, 3, size=(k, 7))
    rows = []
    for c in range(k):
        Xc = centers[c] + rng.normal(0, 1.0, size=(n_per, 7))
        rows.append(pd.DataFrame(Xc, columns=ec.FEATURES).assign(label=f"crop{c}"))
    p = tmp_path / "tiny.csv"; pd.concat(rows).to_csv(p, index=False)
    return p


def test_experiment_runs_and_has_expected_structure(tmp_path):
    m = ec.run(tiny_csv(tmp_path), seed=0, n_repeats=3, alphas=(0.1,), miss_rates=(0.4,), scores=("lac",))
    assert m["protocol"]["repeats"] == 3
    for model in ("random_forest_100", "xgboost_100"):
        scen = m["conformal"][model]
        assert set(scen) == {"clean", "mismatched_mcar_0.4", "matched_mcar_0.4"}
        c = scen["clean"]["lac"]["alpha_0.1"]
        assert c["target_coverage"] == 0.9 and 0.0 <= c["coverage"]["mean"] <= 1.0


def test_matched_calibration_covers_at_least_as_well_as_mismatched(tmp_path):
    m = ec.run(tiny_csv(tmp_path, n_per=120), seed=1, n_repeats=6, alphas=(0.1,), miss_rates=(0.4,), scores=("lac",))
    rf = m["conformal"]["random_forest_100"]
    mis = rf["mismatched_mcar_0.4"]["lac"]["alpha_0.1"]["coverage"]["mean"]
    mat = rf["matched_mcar_0.4"]["lac"]["alpha_0.1"]["coverage"]["mean"]
    assert mat >= mis - 0.01                                   # matching restores (or keeps) coverage
    assert mat >= 0.9 - 0.06                                   # near nominal (small calibration sets, few repeats)


def test_missingness_hurts_point_accuracy(tmp_path):
    m = ec.run(tiny_csv(tmp_path), seed=2, n_repeats=3, alphas=(0.1,), miss_rates=(0.4,), scores=("lac",))
    acc = m["point_accuracy"]["random_forest_100"]
    assert acc["mcar_0.4"]["mean"] < acc["clean"]["mean"]
