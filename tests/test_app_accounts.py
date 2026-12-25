"""Farmer accounts and fields: register, sign in, lockout, field CRUD, deletion, privacy of what is stored."""
from __future__ import annotations

import os
import sqlite3

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from app.server import accounts  # noqa: E402
from app.server.main import create_app  # noqa: E402
from cropdss.knowledge import Envelope, KnowledgeBase  # noqa: E402

PHONE, PIN = "+91 98765 43210", "4826"
SECRET = "ab" * 32


@pytest.fixture(autouse=True)
def secret(monkeypatch):
    monkeypatch.setenv("ACCOUNTS_SECRET", SECRET)


@pytest.fixture()
def db(tmp_path):
    return str(tmp_path / "accounts.sqlite")


@pytest.fixture()
def client(db):
    kb = KnowledgeBase([Envelope("rice", "temperature", 10, 20, 30, 40, "test")], ["rice"], ["temperature"])
    return TestClient(create_app(kb, {"seasons": {}, "family": {}, "legumes": []}, serve_web=False, accounts_db=db))


def register(client, phone=PHONE, pin=PIN, **kw):
    return client.post("/api/v1/auth/register", json={"phone": phone, "pin": pin, "name": "Lakshmi", "consent": True, **kw})


def auth(token):
    return {"authorization": f"Bearer {token}"}


def test_accounts_are_off_unless_a_database_is_given(tmp_path, monkeypatch):
    monkeypatch.delenv("ACCOUNTS_DB", raising=False)
    kb = KnowledgeBase([Envelope("rice", "temperature", 10, 20, 30, 40, "test")], ["rice"], ["temperature"])
    c = TestClient(create_app(kb, {"seasons": {}, "family": {}, "legumes": []}, serve_web=False))
    assert c.get("/api/v1/health").json()["accounts"] is False
    assert c.post("/api/v1/auth/login", json={"phone": PHONE, "pin": PIN}).status_code == 404


def test_register_needs_consent_and_a_valid_phone_and_pin(client):
    assert client.get("/api/v1/health").json()["accounts"] is True
    assert client.post("/api/v1/auth/register", json={"phone": PHONE, "pin": PIN}).status_code == 422          # no consent
    assert register(client, consent=False).status_code == 422
    assert register(client, phone="12345").status_code == 422
    assert register(client, phone="5876543210").status_code == 422                                               # not a mobile prefix
    assert register(client, pin="12").status_code == 422
    assert register(client, pin="12ab").status_code == 422
    r = register(client)
    assert r.status_code == 201 and r.json()["token"]
    assert register(client, phone="09876543210").status_code == 409                                              # same number, other spelling


def test_login_logout_and_session(client):
    register(client)
    assert client.get("/api/v1/me").status_code == 401
    r = client.post("/api/v1/auth/login", json={"phone": "9876543210", "pin": PIN})
    assert r.status_code == 200
    tok = r.json()["token"]
    assert client.get("/api/v1/me", headers=auth(tok)).json() == {"name": "Lakshmi", "fields": 0}
    assert client.post("/api/v1/auth/logout", headers=auth(tok)).status_code == 204
    assert client.get("/api/v1/me", headers=auth(tok)).status_code == 401
    assert client.post("/api/v1/auth/login", json={"phone": "9000000000", "pin": PIN}).status_code == 401      # unknown number, same answer


def test_five_wrong_pins_lock_the_account(client):
    register(client)
    for _ in range(accounts.MAX_FAILS):
        assert client.post("/api/v1/auth/login", json={"phone": PHONE, "pin": "0000"}).status_code == 401
    assert client.post("/api/v1/auth/login", json={"phone": PHONE, "pin": PIN}).status_code == 429             # right PIN, still locked


def test_fields_crud_land_types_and_rounding(client):
    tok = register(client).json()["token"]
    f = {"name": "Canal plot", "land_type": "wet", "area_acres": 2.5, "district": "Andhra Pradesh|Guntur", "lat": 16.30712, "lon": 80.43654,
         "irrigation": "irrigated", "texture": "heavy", "ph": 7.4}
    r = client.put("/api/v1/fields/f1", json=f, headers=auth(tok))
    assert r.status_code == 200 and (r.json()["lat"], r.json()["lon"]) == (16.3, 80.4)
    client.put("/api/v1/fields/f2", json={"name": "Hill terrace", "land_type": "hill"}, headers=auth(tok))
    assert client.put("/api/v1/fields/f3", json={"name": "x", "land_type": "swamp"}, headers=auth(tok)).status_code == 422
    assert client.put("/api/v1/fields/f3", json={"name": "x", "ph": 14}, headers=auth(tok)).status_code == 422
    assert client.put("/api/v1/fields/f3", json={"name": "x", "extra": 1}, headers=auth(tok)).status_code == 422
    assert client.put("/api/v1/fields/bad id!", json={"name": "x"}, headers=auth(tok)).status_code in (404, 422)
    got = client.get("/api/v1/fields", headers=auth(tok)).json()["fields"]
    assert {g["id"] for g in got} == {"f1", "f2"} and {g["land_type"] for g in got} == {"wet", "hill"}
    client.put("/api/v1/fields/f2", json={"name": "Hill terrace", "land_type": "hill", "area_acres": 0.5}, headers=auth(tok))
    assert len(client.get("/api/v1/fields", headers=auth(tok)).json()["fields"]) == 2                           # update, not a new row
    assert client.delete("/api/v1/fields/f2", headers=auth(tok)).status_code == 204
    assert [g["id"] for g in client.get("/api/v1/fields", headers=auth(tok)).json()["fields"]] == ["f1"]


def test_one_farmer_cannot_see_another_farmers_fields(client):
    a = register(client).json()["token"]
    b = register(client, phone="9123456780").json()["token"]
    client.put("/api/v1/fields/f1", json={"name": "A's field"}, headers=auth(a))
    assert client.get("/api/v1/fields", headers=auth(b)).json()["fields"] == []
    client.delete("/api/v1/fields/f1", headers=auth(b))
    assert len(client.get("/api/v1/fields", headers=auth(a)).json()["fields"]) == 1


def test_delete_account_removes_everything(client, db):
    tok = register(client).json()["token"]
    client.put("/api/v1/fields/f1", json={"name": "Home field"}, headers=auth(tok))
    assert client.delete("/api/v1/me", headers=auth(tok)).status_code == 204
    assert client.get("/api/v1/fields", headers=auth(tok)).status_code == 401
    with sqlite3.connect(db) as c:
        assert [c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("farmers", "sessions", "fields")] == [0, 0, 0]
    assert register(client).status_code == 201                                                                 # the number can sign up again


def test_phone_pin_and_token_are_never_stored_in_plain_text(client, db):
    tok = register(client).json()["token"]
    raw = b"".join(open(p, "rb").read() for p in (db, db + "-wal") if os.path.exists(p))
    for secret in (b"9876543210", PIN.encode(), tok.encode()):
        assert secret not in raw


def login(c, phone=PHONE, pin=PIN):
    return c.post("/api/v1/auth/login", json={"phone": phone, "pin": pin})


def from_address(client, ip):
    return TestClient(client.app, client=(ip, 5000))


def test_one_address_cannot_try_one_pin_on_many_numbers(client):
    codes = [login(client, f"90000000{i:02d}", "7391").status_code for i in range(accounts.ADDRESS_FAILS + 1)]
    assert codes[:-1] == [401] * accounts.ADDRESS_FAILS and codes[-1] == 429


def test_a_stranger_cannot_lock_out_the_owner(client):
    register(client)
    stranger = from_address(client, "10.0.0.9")
    assert [login(stranger, pin="7391").status_code for _ in range(accounts.MAX_FAILS + 1)][-1] == 429
    assert login(client).status_code == 200


def test_guessing_from_many_addresses_is_still_capped(client):
    register(client)
    for i in range(accounts.ACCOUNT_FAILS):
        assert login(from_address(client, f"10.1.0.{i}"), pin="7391").status_code == 401
    assert login(from_address(client, "10.2.0.1")).status_code == 429


def test_sign_ups_are_limited(client):
    codes = [register(client, phone=f"90000001{i:02d}").status_code for i in range(accounts.ADDRESS_SIGNUPS + 1)]
    assert codes[-1] == 429 and set(codes[:-1]) == {201}


@pytest.mark.parametrize("pin", ["0000", "1111", "1234", "4321", "1212", "123456", "987654", "2580"])
def test_easy_pins_are_refused(client, pin):
    assert register(client, pin=pin).status_code == 422


def test_accounts_need_a_secret_and_never_store_it(client, db, monkeypatch):
    register(client)
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT COUNT(*) FROM meta").fetchone()[0] == 0
    monkeypatch.delenv("ACCOUNTS_SECRET")
    with pytest.raises(RuntimeError):
        accounts.Store(db)


def test_a_secret_left_by_the_old_version_is_removed(db):
    accounts.Store(db)
    with sqlite3.connect(db) as c:
        c.execute("INSERT INTO meta VALUES('secret', ?)", (SECRET,))
    accounts.Store(db)
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT COUNT(*) FROM meta").fetchone()[0] == 0
