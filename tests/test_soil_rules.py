"""EcoCrop soil-class parsing (letter codes -> the classes a farmer can answer) and the soil fields of the API. Uses a synthetic EcoCrop-shaped table, not the licensed one."""
import pandas as pd
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from app.server import crops as C  # noqa: E402
from app.server.main import create_app  # noqa: E402
from cropdss.knowledge import Envelope, KnowledgeBase  # noqa: E402


def table(**kw):
    """One row per app crop (so build_soil_rules finds exactly one), all with the same codes unless overridden for rice."""
    rows = []
    for crop, (prefix, name) in C.APP_TAXA.items():
        base = {"SCIENTNAME": prefix + " x", "NAME": name or crop, "TEXT": "M", "TEXTR": "M H", "DRA": "W", "DRAR": "W E", "SAL": "L", "SALR": "M"}
        if crop == "rice":
            base.update(kw)
        rows.append(base)
    return pd.DataFrame(rows)


def test_letter_codes_map_to_farmer_classes_with_tolerated_containing_optimal():
    r = C.build_soil_rules(table())["rice"]
    assert r["texture"] == {"optimal": ["medium"], "tolerated": ["medium", "heavy"]}
    assert r["drainage"] == {"optimal": ["good"], "tolerated": ["good", "excessive"]}
    assert r["salinity"] == {"optimal": ["low"], "tolerated": ["low", "medium"]}


def test_wide_texture_means_all_classes_and_organic_is_ignored_and_case_is_normalised():
    r = C.build_soil_rules(table(TEXT="w", TEXTR="W", DRA="i w", DRAR="i w e", SAL="l", SALR="m h"))["rice"]
    assert r["texture"]["optimal"] == ["light", "medium", "heavy"]
    assert r["drainage"] == {"optimal": ["poor", "good"], "tolerated": ["poor", "good", "excessive"]}
    assert r["salinity"] == {"optimal": ["low"], "tolerated": ["low", "medium", "high"]}
    o = C.build_soil_rules(table(TEXT="O", TEXTR="M O"))["rice"]
    assert o["texture"] == {"optimal": ["medium"], "tolerated": ["medium"]}               # only the organic code in the optimum: falls back to the absolute range


def test_missing_columns_give_no_rule_never_a_guess_and_an_optimal_outside_tolerated_is_repaired():
    r = C.build_soil_rules(table(TEXT=None, TEXTR=None, SAL="M", SALR="L"))["rice"]
    assert "texture" not in r
    assert r["salinity"] == {"optimal": ["medium"], "tolerated": ["low", "medium"]}      # the tolerated set always contains the optimal one


def test_an_ambiguous_taxon_still_fails_loudly():
    df = table()
    with pytest.raises(ValueError):
        C.build_soil_rules(pd.concat([df, df.iloc[[0]]], ignore_index=True))


def _client():
    s = "test"
    kb = KnowledgeBase([Envelope("rice", "temperature", 16, 25, 35, 38, s), Envelope("rice", "ph", 4, 5, 8, 9, s), Envelope("wheat", "temperature", 5, 15, 22, 30, s),
                        Envelope("wheat", "ph", 5, 6, 7.5, 8.5, s)], ["rice", "wheat"], ["temperature", "ph", "rainfall"])
    soil = {"rice": {"drainage": {"optimal": ["poor"], "tolerated": ["poor"]}}, "wheat": {"drainage": {"optimal": ["good"], "tolerated": ["good"]}}}
    return TestClient(create_app(kb, {"seasons": {}, "family": {}, "legumes": []}, serve_web=False, soil=soil))


def test_api_uses_soil_answers_and_returns_value_and_classes():
    j = _client().post("/api/v1/advice", json={"temperature": 22, "ph": 6.5, "drainage": "poor"}).json()
    t = {a["crop"]: a for a in j["advice"]}
    assert t["rice"]["tier"] == "good" and t["wheat"]["tier"] == "unfit"
    r = t["wheat"]["reasons"][0]
    assert r["code"] == "drainage_off" and r["value"] == "poor" and r["classes"] == ["good"]
    assert "soil_texture_organic_carbon_salinity" in j["factors_used"]
    assert _client().get("/api/v1/crops").json()["soil_rules_loaded"] is True


@pytest.mark.parametrize("body", [{"ph": 6, "temperature": 20, "texture": "rocky"}, {"ph": 6, "temperature": 20, "drainage": "wet"}, {"ph": 6, "temperature": 20, "salinity": 5}])
def test_api_rejects_unknown_soil_classes(body):
    assert _client().post("/api/v1/advice", json=body).status_code == 422
