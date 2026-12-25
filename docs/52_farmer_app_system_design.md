# 52. Crop Advisor farmer app: system design

Status: describes the code at the commit that added this file (`app/web`, `app/server`). Numbers below are either measured in this repo
(file sizes, counts) or stated assumptions; nothing here is a field-tested load figure.

## 1. Requirements

**Functional**

| # | Requirement | Where |
|---|-------------|-------|
| F1 | Farmer picks one of 12 languages; every screen and the read-aloud follow it | `i18n.js`, `speech.js`, `locales/*.json` |
| F2 | Farmer describes each field once: name, land type (wet / dry / garden / hill), area, location, irrigation, soil (pH, texture, drainage, salinity, optional N-P-K) | `app.js` field flow |
| F3 | Temperature, rainfall and humidity are **not asked**: they come from the field's location | `place.js`, `places.json` |
| F4 | Several fields per farmer, kept on the phone; optionally kept on a server after sign-in (phone number + PIN) | `fields.js`, `app/server/accounts.py` |
| F5 | Advice per field asks only season and previous crop, and returns crops in three tiers with reasons, factors used / missing, and a "not validated" notice | `engine.js` (phone), `cropdss/advisor.py` (server) |
| F6 | Works offline after first load, including new advice | `sw.js`, `engine.js`, `engine-data.json` |
| F7 | Farmer can delete their account and all fields | `DELETE /api/v1/me` |

**Non-functional**

- Low-end Android phones, slow or intermittent 2G/3G. First load budget: the code and style shell is about 77 kB (JS, CSS, HTML, manifest), plus one
  language file (about 11 kB), one Baloo script subset and the icons; `places.json` is 142 kB (735 districts x 36 monthly values) and is cached once.
- Low literacy: one question per screen, picture tiles, read-aloud, large touch targets, no free-text required.
- Privacy by default (India's Digital Personal Data Protection Act 2023): no analytics, no tracking, location coarsened on the phone,
  server storage only after explicit consent, erasure on request.
- Honesty: the app says what it did not consider and that the advice is not validated.

**Constraints**: one maintainer, no build step (vanilla ES modules), no paid services, hosting not yet chosen.

## 2. High-level design

```
 Phone (PWA, works offline)                                         Optional server (FastAPI, one process)
 ┌──────────────────────────────────────────────┐                   ┌────────────────────────────────────┐
 │ app.js  screens: language, my fields,        │   HTTPS, JSON     │ /api/v1/advice   stateless         │
 │         field steps, advice steps, results   │ ────────────────► │ /api/v1/auth/*   accounts.py       │
 │ engine.js  same rules as cropdss/advisor.py  │                   │ /api/v1/fields*  accounts.py       │
 │ place.js   district climate + GPS + POWER    │                   │ static files (app/web)             │
 │ fields.js  fields on phone / server          │                   │ SQLite (WAL): farmers, sessions,   │
 │ offline.js the only storage (4 keys)         │                   │               fields               │
 │ sw.js      cache shell, icons, locales,      │                   └────────────────────────────────────┘
 │            places.json, engine-data.json     │
 └───────────────┬──────────────────────────────┘
                 │ only if the farmer taps "Use my location" and is online:
                 │ GET climatology point (lat, lon rounded to 0.1°)
                 ▼
        NASA POWER (power.larc.nasa.gov), CC BY 4.0, no key, CORS open
```

The phone is the primary compute node: it holds the crop envelopes (`engine-data.json`) and the district climate table, so the
server is needed only for accounts (and for advice on hosts that cannot ship the envelope file). That choice keeps the system usable
with no server at all (static hosting, or the claude.ai preview), and keeps server load near zero.

## 3. Data flow

**Describe a field** (`app.js` FIELD_STEPS): land type and name, then location. Location is resolved in one of two ways:

1. *GPS*: the browser asks permission; `place.locate()` rounds to 0.1° (about 11 km) at once; `place.nearest()` finds the nearest
   district centroid in `places.json`; if online, `place.power()` fetches the 2001-2025 monthly climatology for the rounded point
   (T2M, PRECTOTCORR, RH2M). Any failure falls back to the district normals.
2. *Picker*: state, then district (`<select>`), from `places.json`. Nothing leaves the phone.

The farmer may type their own annual rainfall (`rain_mm`) when they know better (reanalysis is smooth and under-reads hill rain:
Wayanad comes out at about 2,100 mm a year in our table). Soil steps are pre-filled from the land type (assumptions in
`fields.js` `LAND_DEFAULTS`, shown and changeable). Saving writes the field to the phone, and to the server when signed in.

**Ask for advice**: season, previous crop. `place.seasonClimate()` turns the 12 monthly values into the advisor's inputs:
temperature interval = min..max of monthly mean temperature over the season's months (kharif Jun-Oct, rabi Oct-Mar, zaid Mar-Jun);
rainfall = annual total (sum of mm/day x days per month), matching EcoCrop's annual-rainfall envelope; humidity is shown, not used.
The phone runs `engine.js` (parity-tested against `cropdss/advisor.py` by `tests/test_engine_js_parity.py`); without the envelope
file it POSTs to `/api/v1/advice`.

## 4. Data model

**Phone** (`offline.js`; tested to be the only storage): `cropadvisor.lang`, `cropadvisor.last` (last request + result, for offline
reopening), `cropadvisor.fields` (array of field records), `cropadvisor.account` (session token and display name, only after sign-in).
Sign-out clears fields and token, so a shared phone keeps nothing.

**Server** (SQLite, `accounts.py`):

| table | columns | notes |
|-------|---------|-------|
| `meta` | k, v | unused; a key left here by older versions is removed at start |
| `farmers` | id, phone_key, pin_salt, pin_hash, name, created, fails, locked_until | phone stored only as HMAC-SHA256 with the server secret; PIN as scrypt (n=2^14, r=8) |
| `sessions` | token_hash, farmer_id, expires | SHA-256 of a 256-bit random token; 90 days |
| `fields` | id, farmer_id, data (JSON), updated | `FieldRecord` validated by pydantic, `extra="forbid"`, lat/lon rounded to 0.1 |

Foreign keys cascade, so `DELETE /me` removes sessions and fields in one statement.

**Reference data** (read-only, shipped): `engine-data.json` (EcoCrop-derived envelopes; gitignored until the EcoCrop licence is
settled), `places.json` (geoBoundaries ADM2 2021, ODbL 1.0; states DataMeet CC BY 2.5 IN; climate NASA POWER CC BY 4.0; built by
`scripts/build_places.py`).

## 5. API

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/api/v1/health` | none | engine version, crop count, `accounts: true/false` (the phone uses this to decide whether to offer sign-in) |
| POST | `/api/v1/advice` | none | stateless advice; nothing stored or logged |
| POST | `/api/v1/auth/register` | none | phone, PIN, optional name, `consent: true` (required) → 201 + token; 409 if the number exists; 422 for an easy PIN; 429 after 20 sign-ups an hour from one address |
| POST | `/api/v1/auth/login` | none | → token; 401 wrong; 429 when over a limit (see §6); same for unknown numbers |
| POST | `/api/v1/auth/logout` | bearer | ends this session |
| GET / DELETE | `/api/v1/me` | bearer | name and field count / erase everything |
| GET | `/api/v1/fields` | bearer | the farmer's fields |
| PUT / DELETE | `/api/v1/fields/{id}` | bearer | upsert (client-chosen id, idempotent, at most 50 fields) / remove |

PUT with a client-generated id makes saving idempotent, so a retry after a dropped connection cannot create duplicates.

## 6. Privacy (DPDP Act 2023) and security

- **Purpose and consent**: server storage happens only after the farmer ticks a consent line that names what is kept; the API
  rejects registration without `consent: true`. Using the app without an account stores nothing off the phone.
- **Minimisation**: location is rounded on the phone before any use; the server re-rounds; phone numbers are keyed hashes; no
  IP logging in the app (addresses are held in memory only, to limit attempts); no analytics or third-party scripts (tests assert
  the only outside host in the JS is NASA POWER).
- **Sign-in limits** (in memory, per process, reset on restart): wrong PINs are capped at 5 per number and address and 30 per
  address in 15 minutes, 20 per number in an hour, and 1000 overall in 15 minutes. Behind a proxy, set uvicorn
  `--forwarded-allow-ips`. Easy PINs are refused at sign-up.
- **Secret**: `ACCOUNTS_SECRET` is required when accounts are on and is never stored in the database.
- **Erasure**: one call deletes the account; sign-out clears the phone.
- **Known gaps**: no OTP, so a number is not proven to belong to the person (needs an SMS gateway the owner chooses and pays for);
  no PIN reset; keep `ACCOUNTS_SECRET` backed up apart from the database (losing it makes every phone key unmatchable); sign-up
  still says when a number is taken (rate limited; hiding it needs SMS verification); a determined attacker using many addresses
  can still block one number for up to an hour.

## 7. Scale and reliability

Load estimate (assumption): a district pilot of 5,000 farmers, 3 fields each, 4 advice requests a season. Advice runs on the phone,
so the server sees mostly field syncs: tens of thousands of small writes a season, well inside one SQLite file in WAL mode on one
small VM. scrypt costs about 16 MB and tens of milliseconds per sign-in, which bounds sign-ins to roughly tens per second per core;
fine for a pilot.

What to revisit as it grows:

1. **More than one server process** → move accounts to PostgreSQL (the SQL is plain; the `Store` class is the only place to change).
2. **NASA POWER availability or rate limits** → cache point responses on the server by rounded cell (there are about 3,000 cells
   in India at 0.5° x 0.625°), or rely on `places.json` alone.
3. **Finer climate** (hill districts) → add IMD gridded rainfall (0.25°) to `build_places.py`; keep the same table shape.
4. **Sync conflicts** (two phones editing one field) → today last write wins; add `updated` checks if farmers start sharing accounts.

Failure modes and what the farmer sees:

| Failure | Behaviour |
|---------|-----------|
| No network | shell, fields, climate table and engine are cached; advice still works; sign-in and server save show "Could not reach the server" |
| GPS refused or unavailable | message, picker stays available |
| NASA POWER slow/down | 12 s timeout, then district normals (source line says which was used) |
| Session expired / revoked | 401 → token dropped, fields still readable from the phone copy |
| Server without `ACCOUNTS_DB` | `health.accounts=false`; sign-in button hidden; fields stay on the phone |

## 8. Trade-offs

| Decision | Chosen | Alternative | Why |
|----------|--------|-------------|-----|
| Where advice runs | phone (JS port, parity-tested) | server only | offline use, no server cost, privacy; cost is two implementations kept in step by a test |
| Climate source | bundled district normals + optional live point | ask the farmer; live only | farmers rarely know mm/year; live-only fails offline |
| Identity | phone + PIN | OTP; Aadhaar; email | no paid gateway, no sensitive ID, works on feature-phone numbers; weaker proof of ownership |
| Storage | SQLite | PostgreSQL | one file, zero ops for a pilot; migrate when more than one process is needed |
| Location precision | 0.1° | exact GPS | enough for climate (grid is 0.5°), far less identifying |
| Motion | one results reveal (Web Animations API) | an animation library | no dependency, no build step; skipped under reduced motion |

## 9. Hosting (owner's decision)

Static-only (any HTTPS static host, e.g. GitHub Pages): full app on the phone, no accounts. Server: the Dockerfile in `app/`
runs uvicorn with accounts on (`ACCOUNTS_DB=/data/accounts.sqlite`, declared as a volume: mount persistent storage there and
set `ACCOUNTS_SECRET`, without which it will not start, or set `ACCOUNTS_DB=""` for an advice-only server). The claude.ai preview link is a static build inside a sandbox: no GPS, no live NASA call, no accounts.
