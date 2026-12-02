"""Paper 1 evidence: what can (and cannot) the simulated AgriField-Manipur file be used for?

Questions answered from the data, not assumed:
  S  structure     one crop per field? balanced across districts? what is crop_suitable?
  A  crop-ID task  how well can the crop be recovered from the Kaggle-7 features under
                   random-row, leave-district(=leave-field) and temporal splits?
  B  label deps    which features does ``crop_suitable`` actually depend on?

Notes
* In this file every district holds exactly one field per crop, so "leave-district-out" is
  also "leave-field-out with every crop represented"; it is NOT a geographic shift in the
  crop-feature relationship (the same rules are used in every district).
* ``stride`` thins consecutive days per field (rows are strongly autocorrelated) for speed.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from . import stats
from .models import random_forest_100
from .splits import assert_disjoint_groups, assert_disjoint_rows

KAGGLE7 = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
CLIMATE_SOIL = ["temperature", "humidity", "ph", "soil_moisture"]
NPK_RAIN = ["N", "P", "K", "rainfall"]


def load(csv_path, stride: int = 1) -> pd.DataFrame:
    df = pd.read_csv(csv_path, parse_dates=["date"])
    if stride > 1:
        df = df[df.groupby("field_id").cumcount() % stride == 0].reset_index(drop=True)
    df["crop_code"] = pd.factorize(df["crop"], sort=True)[0]
    return df


def structure_audit(df: pd.DataFrame) -> dict:
    per_field = df.groupby("field_id")
    fields = df.drop_duplicates("field_id")
    per_crop_district = fields.groupby(["crop", "district"]).size()
    score_rule = (df["suitability_score"] >= 82.0)
    yes = df["crop_suitable"] == "Yes"
    return {
        "rows": int(len(df)), "fields": int(df.field_id.nunique()), "crops": int(df.crop.nunique()),
        "districts": int(df.district.nunique()),
        "crops_per_field_max": int(per_field["crop"].nunique().max()),
        "fields_per_crop_min_max": [int(fields.groupby("crop").size().min()), int(fields.groupby("crop").size().max())],
        "fields_per_crop_per_district_min_max": [int(per_crop_district.min()), int(per_crop_district.max())],
        "soil_type_constant_within_field": bool((per_field["soil_type"].nunique() == 1).all()),
        "suitable_yes_share": float(yes.mean()),
        "crop_suitable_equals_score_ge_82": bool((score_rule == yes).all()),
        "crop_suitable_vs_score_ge_82_mismatches": int((score_rule != yes).sum()),
    }


def _rf(seed: int):
    return random_forest_100(seed)


def crop_id_cv(df: pd.DataFrame, features: list[str], seed: int) -> dict:
    """Crop recovery accuracy under three splits (5 folds each except temporal)."""
    X, y = df[features].to_numpy(float), df["crop_code"].to_numpy()
    out: dict = {"features": features, "chance": float(1.0 / df.crop.nunique())}

    # (i) random rows: the same field appears in train and test (leaky by construction)
    accs = []
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y):
        assert_disjoint_rows(tr, te)
        accs.append(float((_rf(seed).fit(X[tr], y[tr]).predict(X[te]) == y[te]).mean()))
    out["random_rows"] = {"folds": accs, **stats.mean_ci(accs)}

    # (ii) leave-district-out == leave-field-out with all crops represented (see module note)
    accs, fids = [], []
    groups = df["district"].to_numpy()
    for d in sorted(df.district.unique()):
        te, tr = np.flatnonzero(groups == d), np.flatnonzero(groups != d)
        assert_disjoint_groups(df["field_id"].to_numpy(), tr, te)       # no field in both
        accs.append(float((_rf(seed).fit(X[tr], y[tr]).predict(X[te]) == y[te]).mean()))
        fids.append(d)
    out["leave_district_out"] = {"held_out": fids, "folds": accs, **stats.mean_ci(accs)}

    # (iii) temporal: train on days before 2025-09-01, test on the last three months (seasonal shift)
    cut = pd.Timestamp("2025-09-01")
    tr, te = np.flatnonzero(df["date"] < cut), np.flatnonzero(df["date"] >= cut)
    acc = float((_rf(seed).fit(X[tr], y[tr]).predict(X[te]) == y[te]).mean())
    out["temporal_last_3_months"] = {"accuracy": acc, "n_train": int(len(tr)), "n_test": int(len(te))}
    return out


def suitability_dependence(df: pd.DataFrame, seed: int) -> dict:
    """Which inputs does ``crop_suitable`` depend on? Grouped by district (5 folds)."""
    y = (df["crop_suitable"] == "Yes").to_numpy().astype(int)
    majority = float(max(y.mean(), 1 - y.mean()))
    sets = {
        "crop+climate_soil+npk_rain": ["crop_code"] + CLIMATE_SOIL + NPK_RAIN,
        "crop+climate_soil (no NPK/rain)": ["crop_code"] + CLIMATE_SOIL,
        "crop+npk_rain (no climate/soil)": ["crop_code"] + NPK_RAIN,
        "climate_soil+npk_rain (no crop)": CLIMATE_SOIL + NPK_RAIN,
        "crop only": ["crop_code"],
    }
    groups = df["district"].to_numpy()
    res = {}
    for name, feats in sets.items():
        X = df[feats].to_numpy(float)
        accs = []
        for d in sorted(df.district.unique()):
            te, tr = np.flatnonzero(groups == d), np.flatnonzero(groups != d)
            m = random_forest_100(seed).fit(X[tr], y[tr])
            accs.append(float((m.predict(X[te]) == y[te]).mean()))
        res[name] = {"features": feats, "raw": accs, **stats.mean_ci(accs)}
    return {"majority_baseline": majority, "leave_district_out_accuracy": res}


def rule_oracle(df: pd.DataFrame, rules: dict) -> np.ndarray:
    """Re-apply the v2025.1 generator's suitability rule (>= 3 of 4 range checks) to each row."""
    t0 = df["crop"].map(lambda c: rules[c]["temp_range"][0]).to_numpy(float)
    t1 = df["crop"].map(lambda c: rules[c]["temp_range"][1]).to_numpy(float)
    h0 = df["crop"].map(lambda c: rules[c]["humidity_range"][0]).to_numpy(float)
    h1 = df["crop"].map(lambda c: rules[c]["humidity_range"][1]).to_numpy(float)
    p0 = df["crop"].map(lambda c: rules[c]["pH_range"][0]).to_numpy(float)
    p1 = df["crop"].map(lambda c: rules[c]["pH_range"][1]).to_numpy(float)
    sm = df["crop"].map(lambda c: rules[c]["soil_moisture_min"]).to_numpy(float)
    checks = ((t0 <= df["temperature"]) & (df["temperature"] <= t1)).astype(int) \
        + ((h0 <= df["humidity"]) & (df["humidity"] <= h1)).astype(int) \
        + ((p0 <= df["ph"]) & (df["ph"] <= p1)).astype(int) \
        + (df["soil_moisture"].to_numpy(float) >= sm).astype(int)
    return (checks / 4.0 >= 0.75).to_numpy()


def rules_vs_labels(df: pd.DataFrame, rules_path) -> dict:
    """Do the rules shipped with the v2025.1 generator reproduce this file's ``crop_suitable``?"""
    import yaml

    with open(rules_path) as fh:
        rules = yaml.safe_load(fh)
    missing = sorted(set(df["crop"]) - set(rules))
    if missing:
        return {"error": f"crops missing from rules: {missing[:5]}"}
    pred = rule_oracle(df, rules)
    truth = (df["crop_suitable"] == "Yes").to_numpy()
    return {"rows": int(len(df)), "agreement": float((pred == truth).mean()),
            "oracle_yes_share": float(pred.mean()), "csv_yes_share": float(truth.mean()),
            "false_yes": int((pred & ~truth).sum()), "false_no": int((~pred & truth).sum())}


def _pool_crop_id(runs: list[dict]) -> dict:
    """Aggregate ``crop_id_cv`` results over seeds. Intervals: random rows over per-seed means (n = #seeds);
    leave-district-out over the 5 districts (each averaged over seeds): the districts, not the seeds, are the sampling
    units there; temporal over seeds (only the forest's randomness varies)."""
    k = len(runs)
    out = {"features": runs[0]["features"], "chance": runs[0]["chance"], "n_seeds": k}
    seed_means = [float(np.mean(r["random_rows"]["folds"])) for r in runs]
    out["random_rows"] = {"folds": [a for r in runs for a in r["random_rows"]["folds"]], "seed_means": seed_means,
                          **stats.mean_ci(seed_means)}
    per_d = np.mean([r["leave_district_out"]["folds"] for r in runs], axis=0)
    out["leave_district_out"] = {"held_out": runs[0]["leave_district_out"]["held_out"], "folds": [float(a) for a in per_d],
                                 **stats.mean_ci(per_d)}
    t = [r["temporal_last_3_months"]["accuracy"] for r in runs]
    out["temporal_last_3_months"] = {**runs[0]["temporal_last_3_months"], "accuracy": float(np.mean(t)),
                                     "seed_accuracies": t, "ci": stats.mean_ci(t)}
    return out


def _pool_suitability(runs: list[dict]) -> dict:
    res = {}
    for name in runs[0]["leave_district_out_accuracy"]:
        per_d = np.mean([r["leave_district_out_accuracy"][name]["raw"] for r in runs], axis=0)
        res[name] = {"features": runs[0]["leave_district_out_accuracy"][name]["features"], **stats.mean_ci(per_d)}
    return {"majority_baseline": runs[0]["majority_baseline"], "leave_district_out_accuracy": res, "n_seeds": len(runs)}


def run_audit(csv_path, seed: int = 0, stride: int = 3, rules_path=None, n_seeds: int = 1) -> dict:
    warnings.filterwarnings("ignore")
    full = load(csv_path, stride=1)
    df = load(csv_path, stride=stride)
    seeds = [seed + i for i in range(n_seeds)]
    crop7 = [crop_id_cv(df, KAGGLE7, s) for s in seeds]
    crop8 = [crop_id_cv(df, KAGGLE7 + ["soil_moisture"], s) for s in seeds]
    suit = [suitability_dependence(df, s) for s in seeds]
    return {
        "rules_v2025_1_vs_labels_v2025_3": rules_vs_labels(df, rules_path) if rules_path else None,
        "structure": structure_audit(full),
        "stride": stride, "rows_used": int(len(df)), "n_seeds": n_seeds,
        "crop_id_kaggle7": crop7[0] if n_seeds == 1 else _pool_crop_id(crop7),
        "crop_id_kaggle7_plus_soil_moisture": crop8[0] if n_seeds == 1 else _pool_crop_id(crop8),
        "suitability_label": suit[0] if n_seeds == 1 else _pool_suitability(suit),
    }
