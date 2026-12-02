"""Tests for the AgriField audit helpers on a tiny synthetic frame (fast, no real data)."""
import numpy as np
import pandas as pd

from cropdss import audit_agrifield as aa

RULES = {
    "A": {"temp_range": [20, 30], "humidity_range": [60, 80], "pH_range": [5.5, 7.0], "soil_moisture_min": 40},
    "B": {"temp_range": [10, 20], "humidity_range": [50, 70], "pH_range": [6.0, 7.5], "soil_moisture_min": 30},
}


def make_df(n_days=40, seed=0):
    rng = np.random.default_rng(seed)
    rows, fid = [], 0
    for district in ["D1", "D2", "D3"]:           # one field per crop per district (like the real file)
        for crop in ["A", "B"]:
            fid += 1
            for d in range(n_days):
                rows.append(dict(date=pd.Timestamp("2025-01-01") + pd.Timedelta(days=d), field_id=f"F{fid}",
                                 district=district, crop=crop, soil_type="Clay", temperature=rng.normal(20, 6),
                                 humidity=rng.normal(65, 10), ph=rng.normal(6.5, 0.6), soil_moisture=rng.normal(45, 10),
                                 N=rng.integers(0, 100), P=rng.integers(0, 50), K=rng.integers(0, 50),
                                 rainfall=rng.gamma(2, 5)))
    df = pd.DataFrame(rows)
    df["suitability_score"] = 100.0
    df["crop_suitable"] = np.where(aa.rule_oracle(df, RULES), "Yes", "No")
    df["suitability_score"] = np.where(df.crop_suitable == "Yes", 95.0, 60.0)
    df["crop_code"] = pd.factorize(df["crop"], sort=True)[0]
    return df


def test_structure_audit_detects_design():
    s = aa.structure_audit(make_df())
    assert s["crops_per_field_max"] == 1 and s["fields"] == 6 and s["crops"] == 2
    assert s["fields_per_crop_per_district_min_max"] == [1, 1]
    assert s["soil_type_constant_within_field"] is True
    assert s["crop_suitable_equals_score_ge_82"] is True


def test_rule_oracle_matches_generator_labels_exactly():
    df = make_df()
    pred = aa.rule_oracle(df, RULES)
    assert (pred == (df.crop_suitable == "Yes")).all()


def test_rules_vs_labels_detects_disagreement(tmp_path):
    import yaml
    df = make_df()
    good = tmp_path / "good.yaml"; good.write_text(yaml.safe_dump(RULES))
    assert aa.rules_vs_labels(df, good)["agreement"] == 1.0
    shifted = {k: {**v, "temp_range": [v["temp_range"][0] + 15, v["temp_range"][1] + 15]} for k, v in RULES.items()}
    bad = tmp_path / "bad.yaml"; bad.write_text(yaml.safe_dump(shifted))
    assert aa.rules_vs_labels(df, bad)["agreement"] < 0.9


def test_rules_vs_labels_reports_missing_crops(tmp_path):
    import yaml
    p = tmp_path / "r.yaml"; p.write_text(yaml.safe_dump({"A": RULES["A"]}))
    assert "error" in aa.rules_vs_labels(make_df(), p)


def test_load_stride_thins_each_field_equally(tmp_path):
    p = tmp_path / "f.csv"; make_df(40).drop(columns="crop_code").to_csv(p, index=False)
    full, thin = aa.load(p, 1), aa.load(p, 4)
    assert len(thin) == len(full) // 4 and thin.groupby("field_id").size().nunique() == 1


def test_suitability_dependence_finds_the_driving_features():
    df = make_df(n_days=120)
    r = aa.suitability_dependence(df, seed=0)
    out, maj = r["leave_district_out_accuracy"], r["majority_baseline"]
    rule_inputs = out["crop+climate_soil (no NPK/rain)"]["mean"]
    irrelevant = out["crop+npk_rain (no climate/soil)"]["mean"]
    # relative, size-independent claims: the rule's inputs carry the label, the others do not
    assert rule_inputs > maj + 0.15
    assert rule_inputs > irrelevant + 0.15
    assert abs(out["crop+climate_soil+npk_rain"]["mean"] - rule_inputs) < 0.08   # adding irrelevant cols ~ no gain


def test_multi_seed_audit_pools_seeds_and_keeps_the_result_schema():
    df = make_df(n_days=30)
    df["date"] = df["date"] + pd.Timedelta(days=226)                                 # straddle the 2025-09-01 temporal cut
    feats = ["temperature", "humidity", "ph", "soil_moisture", "N", "P", "K", "rainfall"]
    runs = [aa.crop_id_cv(df, feats, s) for s in (0, 1, 2)]
    pooled = aa._pool_crop_id(runs)
    assert pooled["n_seeds"] == 3 and pooled["random_rows"]["n"] == 3 and len(pooled["random_rows"]["folds"]) == 15
    assert pooled["leave_district_out"]["n"] == 3                                  # the 3 districts are the sampling units
    assert abs(pooled["random_rows"]["mean"] - np.mean([np.mean(r["random_rows"]["folds"]) for r in runs])) < 1e-12
    assert set(pooled) >= {"random_rows", "leave_district_out", "temporal_last_3_months", "chance", "features"}
    suit = aa._pool_suitability([aa.suitability_dependence(df, s) for s in (0, 1)])
    assert suit["n_seeds"] == 2 and "crop only" in suit["leave_district_out_accuracy"]
    assert 0.0 <= suit["leave_district_out_accuracy"]["crop only"]["mean"] <= 1.0
