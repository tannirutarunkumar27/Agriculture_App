"""Schema checks for multi-site field observations. All rows here are CONSTRUCTED to exercise the validator; none is a measurement."""
import numpy as np
import pandas as pd

from cropdss import field_data as fd


def _table(n=60, seed=0, states=("Kerala", "Tamil Nadu", "Manipur")):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        rows.append({"site_id": f"S{i % 40}", "state": states[i % len(states)], "district": f"D{i % 7}", "latitude": 10 + rng.random(), "longitude": 76 + rng.random(),
                     "date": f"2025-0{1 + i % 9}-1{i % 9}", "season": ["kharif", "rabi"][i % 2], "source": "test", "consent_or_licence_id": "T-1",
                     "temp_c": 20 + 10 * rng.random(), "ph": 5 + 3 * rng.random(), "n_kg_ha": 150 + 300 * rng.random(), "p_kg_ha": 5 + 30 * rng.random(),
                     "k_kg_ha": 80 + 250 * rng.random(), "rain_mm": 500 * rng.random(), "rh_pct": 40 + 50 * rng.random(), "crop": f"c{i % 5}"})
    return pd.DataFrame(rows)


def test_clean_table_has_no_errors_and_is_ready():
    df = _table(300)
    assert [i for i in fd.validate(df) if i["severity"] == "error"] == []
    rep = fd.readiness(df, min_states=3, min_sites=30, min_complete_rows=200, min_seasons=2)
    assert rep["coverage"]["n_states"] == 3 and rep["coverage"]["complete_case_rows"] == 300
    assert rep["ready"], rep["checks"]


def test_unit_errors_and_bad_values_are_flagged():
    df = _table(40)
    df.loc[3, "ph"] = 65.0                                       # a typed decimal point
    df["n_kg_ha"] = df["n_kg_ha"].astype(object)
    df.loc[4, "n_kg_ha"] = "high"                                # words in a numeric column
    df.loc[5, "rh_pct"] = 0.62                                   # fraction is plausible numerically; 120 is not
    df.loc[6, "rh_pct"] = 120
    df.loc[7, "latitude"] = 52.0                                 # outside India
    df.loc[8, "season"] = "monsoon"
    df.loc[9, "date"] = "31/31/2025"
    df.loc[10, "consent_or_licence_id"] = ""
    bad = {(i["row"], i["column"]) for i in fd.validate(df) if i["severity"] == "error"}
    assert {(3, "ph"), (4, "n_kg_ha"), (6, "rh_pct"), (7, "latitude"), (8, "season"), (9, "date"), (10, "consent_or_licence_id")} <= bad
    assert (5, "rh_pct") not in bad


def test_missing_required_column_stops_early():
    df = _table(10).drop(columns=["state"])
    issues = fd.validate(df)
    assert any(i["column"] == "state" and "required" in i["problem"] for i in issues)


def test_defaulted_column_is_a_warning():
    df = _table(50)
    df["ph"] = 7.0
    warn = [i for i in fd.validate(df) if i["severity"] == "warning" and i["column"] == "ph"]
    assert warn and "copied or defaulted" in warn[0]["problem"]


def test_not_ready_when_nutrients_missing_or_one_state():
    df = _table(300)
    assert not fd.readiness(df[df["state"] == "Kerala"].reset_index(drop=True))["ready"]
    no_npk = df.drop(columns=["n_kg_ha", "p_kg_ha", "k_kg_ha"])
    rep = fd.readiness(no_npk)
    assert not rep["ready"] and rep["checks"]["every_core_factor_measured"] is False
    assert rep["coverage"]["complete_case_rows"] == 0


def test_coverage_shares():
    df = _table(60)
    df.loc[df["state"] == "Manipur", "n_kg_ha"] = np.nan
    cov = fd.coverage(df)
    assert cov["per_state"]["Manipur"]["share_with"]["n_kg_ha"] == 0.0 and cov["per_state"]["Kerala"]["share_with"]["n_kg_ha"] == 1.0
    assert cov["complete_case_rows"] == int((df["state"] != "Manipur").sum())


def test_template_round_trip_and_scenarios():
    t = fd.template()
    assert list(t.columns) == list(fd.COLUMNS) and len(t) == 1
    assert not [i for i in fd.validate(t) if i["severity"] == "error"]
    df = _table(20)
    df["rain_annual_mm"] = 1500.0
    sc = fd.scenarios_from_field_data(df)
    assert {"scenario_id", "temperature", "ph", "rainfall", "season"} <= set(sc.columns)
    assert sc["season"].isin(["kharif", "rabi"]).all() and sc["scenario_id"].is_unique
