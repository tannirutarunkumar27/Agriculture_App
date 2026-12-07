"""Schema, validation and coverage report for a multi-site FIELD-OBSERVATION table: the data our papers lack.

The seven factors the crop-recommendation literature (and the Kaggle table) uses are temperature, soil pH, nitrogen, phosphorus, potassium, rainfall and relative humidity.
In this repository only some of them exist as real measurements: pH and temperature as interval classes, yield for 34 states (no covariates), gridded rainfall/humidity/
temperature from NASA POWER (a reanalysis product, not a field measurement), and soil moisture from two farms in one city. Real N, P and K measured at the field, together with
the same field's rainfall and humidity, across several states, do not exist here. This module defines what such a table must contain and checks a delivered file before any
experiment trusts it. It never fabricates or imputes a value.

Plausibility ranges below only catch unit and typing errors (e.g. ppm entered as kg/ha, percent as fraction); they are deliberately wide and are NOT agronomic thresholds.
Units follow the Soil Health Card convention (available N, P, K in kg/ha); confirm the card or lab report's unit and method before filling a column.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

CORE_FACTORS = ("temp_c", "ph", "n_kg_ha", "p_kg_ha", "k_kg_ha", "rain_mm", "rh_pct")
IDENTITY = ("site_id", "state", "district", "latitude", "longitude", "date", "season", "source", "consent_or_licence_id")
OPTIONAL = ("oc_pct", "ec_dsm", "texture", "drainage", "salinity_class", "irrigation", "crop", "sowing_date", "harvest_date", "yield_kg_ha", "rain_annual_mm", "notes")
COLUMNS = (*IDENTITY, *CORE_FACTORS, *OPTIONAL)

RANGES = {                                         # (low, high) plausibility only
    "temp_c": (-10.0, 55.0), "ph": (3.0, 11.0), "n_kg_ha": (0.0, 2000.0), "p_kg_ha": (0.0, 500.0), "k_kg_ha": (0.0, 3000.0), "rain_mm": (0.0, 15000.0),
    "rain_annual_mm": (0.0, 15000.0), "rh_pct": (0.0, 100.0), "oc_pct": (0.0, 15.0), "ec_dsm": (0.0, 40.0), "yield_kg_ha": (0.0, 150000.0),
    "latitude": (6.0, 37.5), "longitude": (68.0, 98.0),                      # India's bounding box
}
CATEGORIES = {"season": {"kharif", "rabi", "summer", "annual"}, "texture": {"light", "medium", "heavy"}, "drainage": {"poor", "good", "excessive"},
              "salinity_class": {"low", "medium", "high"}, "irrigation": {"rainfed", "irrigated"}}


def validate(df: pd.DataFrame) -> list[dict]:
    """List of problems as dicts (``row`` is the 0-based row index or None for table-level problems, ``column``, ``problem``, ``severity`` = error | warning)."""
    issues: list[dict] = []

    def add(row, col, problem, sev="error"):
        issues.append({"row": row, "column": col, "problem": problem, "severity": sev})

    for c in IDENTITY:
        if c not in df.columns:
            add(None, c, "required column missing")
    unknown = sorted(set(df.columns) - set(COLUMNS))
    if unknown:
        add(None, ",".join(unknown), "unknown columns (typo?)", "warning")
    for c in CORE_FACTORS:
        if c not in df.columns:
            add(None, c, "core factor column missing (coverage will be zero)", "warning")
    if issues and any(i["severity"] == "error" for i in issues):
        return issues
    for col, (lo, hi) in RANGES.items():
        if col in df.columns:
            v = pd.to_numeric(df[col], errors="coerce")
            raw = df[col].notna() & v.isna()
            for r in df.index[raw]:
                add(int(r), col, f"not a number: {df.at[r, col]!r}")
            for r in df.index[(v < lo) | (v > hi)]:
                add(int(r), col, f"{v[r]} outside the plausible range [{lo}, {hi}] (unit or typing error?)")
    for col, allowed in CATEGORIES.items():
        if col in df.columns:
            s = df[col].dropna().astype(str).str.strip().str.lower()
            for r in s.index[~s.isin(allowed)]:
                add(int(r), col, f"{df.at[r, col]!r} not in {sorted(allowed)}")
    for col in ("date", "sowing_date", "harvest_date"):
        if col in df.columns:
            d = pd.to_datetime(df[col], errors="coerce")
            for r in df.index[df[col].notna() & d.isna()]:
                add(int(r), col, f"unparseable date {df.at[r, col]!r}")
    for col in ("site_id", "state", "district", "source", "consent_or_licence_id"):
        for r in df.index[df[col].isna() | (df[col].astype(str).str.strip() == "")]:
            add(int(r), col, "empty (provenance and consent must be recorded)")
    key = [c for c in ("site_id", "date", "crop") if c in df.columns]
    dup = df.duplicated(key, keep=False)
    for r in df.index[dup]:
        add(int(r), ",".join(key), "duplicate observation", "warning")
    if len(df) >= 20:                              # a column copied down or filled with one value is the fingerprint of a template, not of measurement
        for c in CORE_FACTORS:
            if c in df.columns and df[c].notna().sum() >= 20 and df[c].nunique() <= 2:
                add(None, c, f"only {df[c].nunique()} distinct value(s) over {int(df[c].notna().sum())} rows: copied or defaulted rather than measured?", "warning")
    return issues


def coverage(df: pd.DataFrame) -> dict:
    """What the table covers: states, districts, sites, seasons, per-state share of rows with each core factor, and the number of complete-case rows."""
    present = [c for c in CORE_FACTORS if c in df.columns]
    num = df[present].apply(pd.to_numeric, errors="coerce") if present else pd.DataFrame(index=df.index)
    complete = num.notna().all(axis=1) if len(present) == len(CORE_FACTORS) else pd.Series(False, index=df.index)
    per_state = {}
    for s, g in df.groupby("state"):
        per_state[str(s)] = {"rows": int(len(g)), "sites": int(g["site_id"].nunique()), "districts": int(g["district"].nunique()),
                             "seasons": sorted(g["season"].dropna().astype(str).str.lower().unique()),
                             "years": sorted(pd.to_datetime(g["date"], errors="coerce").dt.year.dropna().astype(int).unique().tolist()),
                             "share_with": {c: float(num.loc[g.index, c].notna().mean()) if c in num else 0.0 for c in CORE_FACTORS}}
    return {"rows": int(len(df)), "states": sorted(per_state), "n_states": len(per_state), "n_districts": int(df["district"].nunique()), "n_sites": int(df["site_id"].nunique()),
            "complete_case_rows": int(complete.sum()), "per_state": per_state}


def readiness(df: pd.DataFrame, min_states: int = 3, min_sites: int = 30, min_complete_rows: int = 200, min_seasons: int = 2) -> dict:
    """Checklist against minimum sizes. The default numbers are PLANNING ASSUMPTIONS of ours (enough to estimate a state effect and a season effect at all), not published
    standards; the owner or the target journal may require more. A table passes only if it has no validation errors and meets every minimum."""
    cov = coverage(df)
    errs = [i for i in validate(df) if i["severity"] == "error"]
    seasons = {s for v in cov["per_state"].values() for s in v["seasons"]}
    checks = {"no_validation_errors": not errs, f"states>={min_states}": cov["n_states"] >= min_states, f"sites>={min_sites}": cov["n_sites"] >= min_sites,
              f"complete_rows>={min_complete_rows}": cov["complete_case_rows"] >= min_complete_rows, f"seasons>={min_seasons}": len(seasons) >= min_seasons,
              "every_core_factor_measured": all(any(v["share_with"][c] > 0 for v in cov["per_state"].values()) for c in CORE_FACTORS) if cov["per_state"] else False}
    return {"ready": all(checks.values()), "checks": checks, "n_errors": len(errs), "coverage": cov}


def scenarios_from_field_data(df: pd.DataFrame) -> pd.DataFrame:
    """Turn observation rows into advisor scenarios for expert review: temperature = ``temp_c``, ph, annual rainfall = ``rain_annual_mm`` if present (seasonal ``rain_mm`` is NOT
    used because the advisor's rainfall rule is annual), season, texture, drainage, salinity, irrigation. Missing values stay missing."""
    out = pd.DataFrame({"scenario_id": [f"{s}|{d}" for s, d in zip(df["site_id"], df["date"], strict=True)]})
    for src, dst in (("temp_c", "temperature"), ("ph", "ph"), ("rain_annual_mm", "rainfall"), ("season", "season"), ("texture", "texture"), ("drainage", "drainage"),
                     ("salinity_class", "salinity"), ("irrigation", "irrigation")):
        if src in df.columns:
            out[dst] = df[src].to_numpy()
    for c in ("season", "texture", "drainage", "salinity", "irrigation"):
        if c in out.columns:
            out[c] = out[c].astype(object).where(out[c].isna(), out[c].astype(str).str.strip().str.lower())
    return out.drop_duplicates("scenario_id").reset_index(drop=True)


def template() -> pd.DataFrame:
    """Empty table with the right columns plus one clearly marked example row (delete it before use)."""
    ex = {c: np.nan for c in COLUMNS}
    ex.update({"site_id": "EXAMPLE-DELETE-ME", "state": "Kerala", "district": "Thrissur", "latitude": 10.53, "longitude": 76.21, "date": "2025-06-15", "season": "kharif",
               "source": "example only, not a measurement", "consent_or_licence_id": "n/a"})
    return pd.DataFrame([ex], columns=list(COLUMNS))
