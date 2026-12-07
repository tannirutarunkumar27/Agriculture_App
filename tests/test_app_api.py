import os
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from app.server.main import create_app  # noqa: E402
from cropdss.knowledge import Envelope, KnowledgeBase  # noqa: E402

FEATURES = ["temperature", "ph", "rainfall"]
TABLES = {"seasons": {"rice": ["kharif"], "wheat": ["rabi"]}, "family": {"rice": "cereal", "wheat": "cereal"}, "legumes": []}


def client():
    s = "test"
    kb = KnowledgeBase([Envelope("rice", "temperature", 16, 25, 35, 38, s), Envelope("rice", "ph", 4, 5, 8, 9, s), Envelope("wheat", "temperature", 5, 15, 22, 30, s),
                        Envelope("wheat", "ph", 5, 6, 7.5, 8.5, s)], ["rice", "wheat"], FEATURES)
    return TestClient(create_app(kb, TABLES, serve_web=False))


def test_health_and_crops():
    c = client()
    assert c.get("/api/v1/health").json()["status"] == "ok"
    j = c.get("/api/v1/crops").json()
    assert j["crops"] == ["rice", "wheat"] and "soil_ph" in j["factors"] and j["seasons"] == ["kharif", "rabi", "zaid"]


def test_advice_shape_and_validated_false():
    r = client().post("/api/v1/advice", json={"temperature": {"lo": 26, "hi": 30}, "ph": 6.5, "season": "kharif"})
    assert r.status_code == 200
    j = r.json()
    assert j["validated"] is False and "not_validated" in j["notices"] and not j["abstained"]
    assert [a["crop"] for a in j["advice"]][0] == "rice" and j["advice"][0]["tier"] == "good"
    assert j["advice"][-1]["crop"] == "wheat" and j["advice"][-1]["reasons"][0]["code"].startswith("temperature_")


def test_abstains_with_one_input():
    j = client().post("/api/v1/advice", json={"ph": 6.5}).json()
    assert j["abstained"] and j["abstain_reason"] == "insufficient_info" and j["advice"] == []


@pytest.mark.parametrize("body", [{"ph": 15, "temperature": 20}, {"ph": 6, "temperature": -40}, {"ph": 6, "temperature": {"lo": 30, "hi": 10}}, {"ph": 6, "temperature": 20, "season": "monsoon"},
                                  {"ph": 6, "temperature": 20, "irrigation": "flood"}, {"ph": 6, "temperature": 20, "extra": 1}, {"ph": 6, "temperature": 20, "previous_crop": "unobtainium"},
                                  {"ph": "NaN", "temperature": 20}])
def test_bad_input_is_rejected(body):
    assert client().post("/api/v1/advice", json=body).status_code == 422


def test_nothing_is_persisted(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    before = set(os.listdir(tmp_path))
    c = client()
    c.post("/api/v1/advice", json={"ph": 6.5, "temperature": 24, "previous_crop": "rice"})
    assert set(os.listdir(tmp_path)) == before
    src = (Path(__file__).resolve().parent.parent / "app" / "server" / "main.py").read_text()
    assert "logging" not in src and "open(" not in src          # the service neither logs nor writes request data


IRR = {"theta": 15.0, "field_capacity": 30.0, "wilting_point": 10.0, "root_depth_mm": 400.0}


def test_irrigation_endpoint_decides_and_reports_assumptions():
    j = client().post("/api/v1/irrigation", json={**IRR, "half_width_pp": 1.0}).json()
    assert j["validated"] is False and j["state"] == "irrigate_now" and j["trigger"] == 20.0 and j["net_mm"] == 60.0 and "p_default" in j["assumptions"]
    ok = client().post("/api/v1/irrigation", json={**IRR, "theta": 26.0}).json()
    assert ok["state"] == "ok"
    rain = client().post("/api/v1/irrigation", json={**IRR, "forecast_rain_mm": 500.0, "allowable_depletion": 0.5, "efficiency": 1.0}).json()
    assert rain["state"] == "wait_for_rain" and rain["net_mm"] == 0.0


@pytest.mark.parametrize("patch", [{"theta": 120}, {"theta": -1}, {"wilting_point": 35}, {"root_depth_mm": 0}, {"allowable_depletion": 1.0}, {"efficiency": 0}, {"half_width_pp": -1},
                                   {"forecast_rain_mm": -3}, {"extra": 1}, {"theta": "NaN"}])
def test_irrigation_bad_input_is_rejected(patch):
    assert client().post("/api/v1/irrigation", json={**IRR, **patch}).status_code == 422


def test_nutrients_through_the_api_are_status_only():
    c = client()
    base = c.post("/api/v1/advice", json={"temperature": 20, "ph": 6.5}).json()
    j = c.post("/api/v1/advice", json={"temperature": 20, "ph": 6.5, "n_kg_ha": 120, "p_kg_ha": 30, "k_kg_ha": 90}).json()
    assert j["nutrients"] == {"n": {"value": 120.0, "class": "low"}, "p": {"value": 30.0, "class": "high"}, "k": {"value": 90.0, "class": "low"}}
    assert [(a["crop"], a["tier"]) for a in j["advice"]] == [(a["crop"], a["tier"]) for a in base["advice"]]
    assert base["nutrients"] == {} and j["validated"] is False
    for bad in ({"n_kg_ha": -5}, {"p_kg_ha": 9999}, {"k_kg_ha": "lots"}, {"nitrogen": 5}):
        assert c.post("/api/v1/advice", json={"temperature": 20, "ph": 6.5, **bad}).status_code == 422
