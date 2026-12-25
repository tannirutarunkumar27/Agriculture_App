"""Farmer accounts and fields (phone number + PIN), stored in one SQLite file.

Privacy by design (India's DPDP Act 2023): the phone number is kept only as a keyed hash (HMAC-SHA256). The key is read from the
ACCOUNTS_SECRET environment variable and is never stored in the database, so the database alone does not reveal the number; the PIN only as a salted scrypt hash; session tokens only as SHA-256 hashes. A field's location is
rounded to 0.1 degree (about 11 km) before it is stored. The farmer can delete the account and every field in one call.
Sign-in and sign-up attempts are limited per network address, per account and overall. The counters are in memory, so they are per
process and reset on restart. Behind a reverse proxy, run uvicorn with --forwarded-allow-ips set to the proxy, or every farmer
appears to come from one address. Signing up with a used number still says so (hiding it needs SMS verification); it is rate limited.
Not included (needs a paid SMS gateway chosen by the owner): OTP verification of the phone number and PIN reset by SMS.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator

TOKEN_DAYS = 90
SHORT, HOUR = 15 * 60, 60 * 60
MAX_FAILS = 5            # wrong PINs for one number from one address, per 15 minutes
ACCOUNT_FAILS = 20       # wrong PINs for one number from all addresses, per hour
ADDRESS_FAILS = 30       # wrong PINs from one address, any numbers, per 15 minutes (mobile users can share an address)
ALL_FAILS = 1000         # wrong PINs overall, per 15 minutes
ADDRESS_SIGNUPS = 20     # sign-up attempts from one address, per hour
COMMON_PINS = {"2580", "1122", "1004", "2000", "112233"}
MAX_FIELDS = 50
PHONE = re.compile(r"^[6-9]\d{9}$")                      # Indian mobile number, 10 digits, after stripping +91 / 0 / spaces
LAND_TYPES = ("wet", "dry", "garden", "hill")           # wet land (paddy, can hold water), dry land (rain-fed upland), garden land (well/canal irrigated upland), hill or terrace


def normalise_phone(raw: str) -> str:
    d = re.sub(r"\D", "", raw or "")
    if d.startswith("91") and len(d) == 12:
        d = d[2:]
    elif d.startswith("0") and len(d) == 11:
        d = d[1:]
    if not PHONE.match(d):
        raise HTTPException(status_code=422, detail="phone must be a 10-digit Indian mobile number")
    return d


def weak_pin(pin: str) -> bool:
    """1111, 1234, 4321, 1212 and other PINs that are guessed first."""
    d = [int(x) for x in pin]
    steps = {(b - a) % 10 for a, b in zip(d, d[1:], strict=False)}
    repeated_pair = len(pin) % 2 == 0 and pin == pin[:2] * (len(pin) // 2)
    return steps in ({0}, {1}, {9}) or repeated_pair or pin in COMMON_PINS


class Limiter:
    """Sliding-window counter kept in memory."""

    def __init__(self):
        self.hits: dict[str, list[float]] = {}
        self.lock = threading.Lock()

    def count(self, key: str, window: int) -> int:
        with self.lock:
            kept = [t for t in self.hits.get(key, ()) if t > time.time() - window]
            if kept:
                self.hits[key] = kept
            else:
                self.hits.pop(key, None)
            return len(kept)

    def add(self, key: str) -> None:
        with self.lock:
            if len(self.hits) > 100_000:                     # drop stale keys so a flood cannot grow memory without bound
                self.hits = {k: v for k, v in self.hits.items() if v[-1] > time.time() - HOUR}
            self.hits.setdefault(key, []).append(time.time())

    def clear(self, key: str) -> None:
        with self.lock:
            self.hits.pop(key, None)


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    phone: str = Field(min_length=10, max_length=16)
    pin: str = Field(pattern=r"^\d{4,6}$")


class Registration(Credentials):
    name: str = Field(default="", max_length=40)
    consent: Literal[True]                               # the farmer ticked "store my fields on the server" (DPDP: specific, informed consent)


class FieldRecord(BaseModel):
    """One plot of land. Everything except the name is optional; numbers are validated, never clipped."""

    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=40)
    land_type: Literal["wet", "dry", "garden", "hill"] | None = None
    area_acres: float | None = Field(default=None, gt=0, le=1000)
    district: str | None = Field(default=None, max_length=80)          # "State|District" as in places.json
    lat: float | None = Field(default=None, ge=6, le=38)
    lon: float | None = Field(default=None, ge=68, le=98)
    irrigation: Literal["irrigated", "rainfed"] | None = None
    texture: Literal["light", "medium", "heavy"] | None = None
    drainage: Literal["poor", "good", "excessive"] | None = None
    salinity: Literal["low", "medium", "high"] | None = None
    ph_class: Literal["acidic", "neutral", "alkaline"] | None = None
    ph: float | None = Field(default=None, ge=3, le=11)
    n_kg_ha: float | None = Field(default=None, ge=0, le=2000)
    p_kg_ha: float | None = Field(default=None, ge=0, le=500)
    k_kg_ha: float | None = Field(default=None, ge=0, le=3000)
    rain_mm: float | None = Field(default=None, ge=0, le=12000)        # the farmer's own correction of the satellite value
    previous_crop: str | None = Field(default=None, max_length=40)

    @field_validator("lat", "lon")
    @classmethod
    def _coarse(cls, v):
        return None if v is None else round(v, 1)


class Store:
    def __init__(self, path: str | Path):
        self.path = str(path)
        self.lock = threading.Lock()
        self.secret = self._read_secret()                    # fail before creating anything
        with self._db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS farmers(id TEXT PRIMARY KEY, phone_key TEXT UNIQUE NOT NULL, pin_salt BLOB NOT NULL, pin_hash BLOB NOT NULL,
                name TEXT NOT NULL DEFAULT '', created REAL NOT NULL, fails INTEGER NOT NULL DEFAULT 0, locked_until REAL NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, farmer_id TEXT NOT NULL REFERENCES farmers(id) ON DELETE CASCADE, expires REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS fields(id TEXT NOT NULL, farmer_id TEXT NOT NULL REFERENCES farmers(id) ON DELETE CASCADE, data TEXT NOT NULL, updated REAL NOT NULL,
                PRIMARY KEY(farmer_id, id));
            """)
        self._drop_stored_secret()

    @staticmethod
    def _read_secret() -> bytes:
        v = os.environ.get("ACCOUNTS_SECRET", "")
        if not re.fullmatch(r"(?:[0-9a-fA-F]{2}){16,}", v):
            raise RuntimeError("accounts need ACCOUNTS_SECRET (32 or more hex characters). Make one with "
                               "python -c \"import secrets; print(secrets.token_hex(32))\" and keep it outside the database")
        return bytes.fromhex(v)

    def _drop_stored_secret(self) -> None:
        """Older versions kept the key inside the database. Remove it once ACCOUNTS_SECRET matches."""
        with self._db() as c:
            row = c.execute("SELECT v FROM meta WHERE k='secret'").fetchone()
            if row is None:
                return
            if bytes.fromhex(row[0]) != self.secret and c.execute("SELECT 1 FROM farmers LIMIT 1").fetchone():
                raise RuntimeError("this database holds an older secret that differs from ACCOUNTS_SECRET. If you never set ACCOUNTS_SECRET, "
                                   "set it to that value (SELECT v FROM meta WHERE k='secret'). If you did, delete that row")
            c.execute("PRAGMA secure_delete=ON")
            c.execute("DELETE FROM meta WHERE k='secret'")
            c.execute("VACUUM")
            c.execute("PRAGMA wal_checkpoint(TRUNCATE)")

    @contextmanager
    def _db(self) -> Iterator[sqlite3.Connection]:
        c = sqlite3.connect(self.path, timeout=10, isolation_level=None)    # autocommit; each statement is its own transaction
        try:
            c.execute("PRAGMA foreign_keys=ON")
            c.execute("PRAGMA journal_mode=WAL")
            yield c
        finally:
            c.close()

    def phone_key(self, phone: str) -> str:
        return hmac.new(self.secret, phone.encode(), hashlib.sha256).hexdigest()

    @staticmethod
    def pin_hash(pin: str, salt: bytes) -> bytes:
        return hashlib.scrypt(pin.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)

    def new_session(self, c: sqlite3.Connection, farmer_id: str) -> str:
        token = secrets.token_urlsafe(32)
        c.execute("INSERT INTO sessions VALUES(?,?,?)", (hashlib.sha256(token.encode()).hexdigest(), farmer_id, time.time() + TOKEN_DAYS * 86400))
        return token


def make_router(store: Store) -> APIRouter:
    r = APIRouter(prefix="/api/v1")
    limits = Limiter()

    def address(request: Request) -> str:
        return request.client.host if request.client else "unknown"

    def farmer(authorization: str = Header(default="")) -> str:
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="sign in first")
        h = hashlib.sha256(authorization[7:].encode()).hexdigest()
        with store._db() as c:
            row = c.execute("SELECT farmer_id, expires FROM sessions WHERE token_hash=?", (h,)).fetchone()
        if row is None or row[1] < time.time():
            raise HTTPException(status_code=401, detail="session expired; sign in again")
        return row[0]

    @r.post("/auth/register", status_code=201)
    def register(body: Registration, request: Request):
        ip = address(request)
        phone = normalise_phone(body.phone)
        if weak_pin(body.pin):
            raise HTTPException(status_code=422, detail="this PIN is too easy to guess")
        if limits.count("signup:" + ip, HOUR) >= ADDRESS_SIGNUPS:
            raise HTTPException(status_code=429, detail="too many sign-ups from here; try again later")
        limits.add("signup:" + ip)
        salt = secrets.token_bytes(16)
        fid = secrets.token_hex(8)
        with store.lock, store._db() as c:
            try:
                c.execute("INSERT INTO farmers(id, phone_key, pin_salt, pin_hash, name, created) VALUES(?,?,?,?,?,?)",
                          (fid, store.phone_key(phone), salt, store.pin_hash(body.pin, salt), body.name.strip(), time.time()))
            except sqlite3.IntegrityError:
                raise HTTPException(status_code=409, detail="this phone number already has an account; sign in") from None
            return {"token": store.new_session(c, fid), "name": body.name.strip()}

    @r.post("/auth/login")
    def login(body: Credentials, request: Request):
        ip = address(request)
        phone = normalise_phone(body.phone)
        key = store.phone_key(phone)
        pair, account, source = f"pair:{key}:{ip}", "account:" + key, "address:" + ip
        with store.lock, store._db() as c:
            # Checked before hashing, and the same for numbers with and without an account.
            if (limits.count(pair, SHORT) >= MAX_FAILS or limits.count(account, HOUR) >= ACCOUNT_FAILS
                    or limits.count(source, SHORT) >= ADDRESS_FAILS or limits.count("all", SHORT) >= ALL_FAILS):
                raise HTTPException(status_code=429, detail="too many wrong PINs; try again later")
            row = c.execute("SELECT id, pin_salt, pin_hash, name FROM farmers WHERE phone_key=?", (key,)).fetchone()
            fid, salt, ph, name = row if row else (None, b"0" * 16, b"", "")
            ok = hmac.compare_digest(store.pin_hash(body.pin, salt), ph)          # same work either way
            if not ok:
                for k in (pair, account, source, "all"):
                    limits.add(k)
                raise HTTPException(status_code=401, detail="wrong phone number or PIN")
            limits.clear(pair)
            limits.clear(account)
            c.execute("DELETE FROM sessions WHERE expires < ?", (time.time(),))
            return {"token": store.new_session(c, fid), "name": name}

    @r.post("/auth/logout", status_code=204)
    def logout(authorization: str = Header(default=""), fid: str = Depends(farmer)):
        with store._db() as c:
            c.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(authorization[7:].encode()).hexdigest(),))

    @r.get("/me")
    def me(fid: str = Depends(farmer)):
        with store._db() as c:
            name = c.execute("SELECT name FROM farmers WHERE id=?", (fid,)).fetchone()[0]
            n = c.execute("SELECT COUNT(*) FROM fields WHERE farmer_id=?", (fid,)).fetchone()[0]
        return {"name": name, "fields": n}

    @r.delete("/me", status_code=204)
    def delete_me(fid: str = Depends(farmer)):
        with store.lock, store._db() as c:
            c.execute("DELETE FROM farmers WHERE id=?", (fid,))      # sessions and fields go with it (ON DELETE CASCADE)

    @r.get("/fields")
    def list_fields(fid: str = Depends(farmer)):
        with store._db() as c:
            rows = c.execute("SELECT id, data, updated FROM fields WHERE farmer_id=? ORDER BY updated DESC", (fid,)).fetchall()
        return {"fields": [{"id": i, "updated": u, **json.loads(d)} for i, d, u in rows]}

    @r.put("/fields/{field_id}")
    def put_field(field_id: str, body: FieldRecord, fid: str = Depends(farmer)):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", field_id):
            raise HTTPException(status_code=422, detail="bad field id")
        with store.lock, store._db() as c:
            exists = c.execute("SELECT 1 FROM fields WHERE farmer_id=? AND id=?", (fid, field_id)).fetchone()
            if not exists and c.execute("SELECT COUNT(*) FROM fields WHERE farmer_id=?", (fid,)).fetchone()[0] >= MAX_FIELDS:
                raise HTTPException(status_code=422, detail=f"at most {MAX_FIELDS} fields")
            now = time.time()
            c.execute("INSERT OR REPLACE INTO fields VALUES(?,?,?,?)", (field_id, fid, body.model_dump_json(exclude_none=True), now))
        return {"id": field_id, "updated": now, **body.model_dump(exclude_none=True)}

    @r.delete("/fields/{field_id}", status_code=204)
    def delete_field(field_id: str, fid: str = Depends(farmer)):
        with store._db() as c:
            c.execute("DELETE FROM fields WHERE farmer_id=? AND id=?", (fid, field_id))

    return r
