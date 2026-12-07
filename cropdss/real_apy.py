"""Real district x year x crop panel from the DES / UPAg "crop-wise area, production, yield" files (Manipur first).

Two public exports are understood (hectares, tonnes; yield in t/ha or kg/ha, auto-detected):
  * the long DES file 1997-98 .. 2022-23 (columns ``crop_type``, ``*_unit``), and
  * the UPAg portal export 2013-14 .. 2024-25 (columns ``crop_category``, ``crop_code``).
These are *observed practice* statistics (what was grown and harvested), not agronomic optima or recommendations, and they carry no
weather, soil or price columns. In the DES file the yield column is exactly production / area (checked in ``audit_panel``), so it is
derived, not an independent measurement.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

RENAME = {"state_name": "state", "district_name": "district", "crop_name": "crop"}


def load_panel(path, state: str | None = "Manipur") -> pd.DataFrame:
    """Normalised rows for one state: year0 (start year), district, crop, season, area_ha, production_t, yield_t_ha.
    ``state=None`` returns the whole country with an extra ``state`` column and district names made unique as ``State|District``."""
    raw = pd.read_csv(path, low_memory=False).rename(columns=RENAME)
    df = raw[raw["state"].str.casefold() == state.casefold()].copy() if state is not None else raw.copy()
    if state is None:
        df["district"] = df["state"].astype(str) + "|" + df["district"].astype(str)
    df["year0"] = df["year"].str.slice(0, 4).astype(int)
    df = df.rename(columns={"area": "area_ha", "production": "production_t", "yield": "yield_raw"})
    ok = df["yield_raw"].notna() & (df["yield_raw"] > 0)
    unit_kg = bool(ok.any() and df.loc[ok, "yield_raw"].median() > 50)               # UPAg exports kg/ha, DES exports t/ha
    df["yield_t_ha"] = df["yield_raw"] / 1000.0 if unit_kg else df["yield_raw"]
    cols = ["year0", "year", "district", "crop", "season", "area_ha", "production_t", "yield_t_ha"] + (["state"] if state is None else [])
    return df[cols].reset_index(drop=True)


def clean_panel(df: pd.DataFrame) -> pd.DataFrame:
    """Rows usable for yield modelling: season 'Total' removed (it duplicates other seasons), positive area/production/yield."""
    d = df[df["season"] != "Total"]
    d = d[(d["area_ha"] > 0) & d["production_t"].notna() & (d["production_t"] > 0) & (d["yield_t_ha"] > 0)]
    return d.reset_index(drop=True)


def screen_implausible(df: pd.DataFrame, lo: float = 0.02, hi: float = 50.0) -> pd.DataFrame:
    """Drop rows whose yield is below ``lo`` or above ``hi`` times the crop's median yield in the state panel (all years).

    The rule uses the LEVEL of the reported yield against its own crop only, never the next year's value, so it does not look at the forecast target's change. It removes
    reporting artefacts such as Tamil Nadu cotton (lint) in 2017, whose yields are about zero in 38 district rows (median 0.0 t/ha against 1.5-3 t/ha in every other year);
    left in, such rows dominate every error that is computed against last year's yield. Default thresholds (50x either way) are a plausibility screen, not an agronomic bound."""
    med = df.groupby("crop")["yield_t_ha"].transform("median")
    keep = (df["yield_t_ha"] >= lo * med) & (df["yield_t_ha"] <= hi * med)
    return df[keep].reset_index(drop=True)


def audit_panel(df: pd.DataFrame, era=(2008, 2018)) -> dict:
    """Facts about the raw (uncleaned) state panel that decide what can be claimed from it."""
    key = ["district", "crop", "season", "year0"]
    ok = df["production_t"].notna() & (df["area_ha"] > 0)
    rel = ((df.loc[ok, "yield_t_ha"] - df.loc[ok, "production_t"] / df.loc[ok, "area_ha"]).abs()
           / (df.loc[ok, "production_t"] / df.loc[ok, "area_ha"]))
    per_year = df.groupby("year0").agg(crops=("crop", "nunique"), rows=("crop", "size"))
    c = clean_panel(df)
    e = c[(c["year0"] >= era[0]) & (c["year0"] <= era[1])]
    keys = e.groupby(["district", "crop", "season"])["year0"].nunique()
    n_years = era[1] - era[0] + 1
    ce = clean_panel(df).sort_values(["district", "crop", "season", "year0"])
    gg = ce.groupby(["district", "crop", "season"])
    consecutive = ce["year0"] == gg["year0"].shift(1) + 1
    same_y = (ce["yield_t_ha"] == gg["yield_t_ha"].shift(1)) & consecutive
    same_a = (ce["area_ha"] == gg["area_ha"].shift(1)) & consecutive
    carry = {int(y): {"n_pairs": int(consecutive[ce["year0"] == y].sum()),
                      "identical_yield_share": float(same_y[(ce["year0"] == y) & consecutive].mean()),
                      "identical_area_share": float(same_a[(ce["year0"] == y) & consecutive].mean())}
             for y in sorted(ce.loc[consecutive, "year0"].unique())}
    jumps = []
    for _, g in e.sort_values("year0").groupby(["district", "crop", "season"]):
        y = g["yield_t_ha"].to_numpy()
        if len(y) > 1:
            jumps.extend((y[1:] / y[:-1]).tolist())
    jumps = np.array(jumps)
    return {
        "rows_raw": int(len(df)), "years_raw": [int(df["year0"].min()), int(df["year0"].max())], "districts": int(df["district"].nunique()),
        "crops_raw": int(df["crop"].nunique()), "seasons": sorted(df["season"].unique().tolist()),
        "duplicate_keys": int(df.duplicated(key).sum()), "total_season_rows": int((df["season"] == "Total").sum()),
        "yield_equals_production_over_area_rel_err": {"median": float(rel.median()), "p99": float(rel.quantile(0.99))},
        "zero_yield_rows": int((df["yield_t_ha"] == 0).sum()), "missing_production_rows": int(df["production_t"].isna().sum()),
        "rows_per_year": {int(y): int(r) for y, r in per_year["rows"].items()}, "crops_per_year": {int(y): int(r) for y, r in per_year["crops"].items()},
        "era": list(era), "era_rows_clean": int(len(e)), "era_keys": int(len(keys)), "era_keys_complete": int((keys == n_years).sum()),
        "yoy_ratio_quantiles": {q: float(np.quantile(jumps, q)) for q in (0.01, 0.05, 0.5, 0.95, 0.99)} if len(jumps) else {},
        "carry_forward_by_year": carry, "share_yoy_changes_over_2x": float(((jumps > 2) | (jumps < 0.5)).mean()) if len(jumps) else float("nan"),
    }


def sum_by_year(df: pd.DataFrame, crops, year0: int, what: str = "area_ha") -> float:
    """Total over districts and (non-'Total') seasons of one measure for the named crops in one year (for cross-source checks)."""
    d = df[(df["year0"] == year0) & df["crop"].isin(crops) & (df["season"] != "Total")]
    return float(d[what].sum())


def add_lag_features(df: pd.DataFrame) -> pd.DataFrame:
    """Forecasting features from strictly EARLIER years of the same district-crop-season (never the target year):
    yield lags 1-2, mean of the available last three yields, last-year area, last-year yield of the same crop in the OTHER districts
    (peer signal), and the district-crop history length. Rows without last year's observation are dropped."""
    d = df.sort_values(["district", "crop", "season", "year0"]).copy()
    g = d.groupby(["district", "crop", "season"])
    d["log_y"] = np.log(d["yield_t_ha"])
    d["prev_year0"] = g["year0"].shift(1)
    d["carry"] = (d["yield_t_ha"] == g["yield_t_ha"].shift(1)) & (d["year0"] == d["prev_year0"] + 1)          # reported yield identical to last year's
    d["prev_carry"] = g["carry"].shift(1, fill_value=False).astype(bool)         # last year's reported yield was itself a copy of the year before: known at forecast time
    d["lag1"] = g["log_y"].shift(1)
    d["lag2"] = g["log_y"].shift(2)
    d["hist_mean"] = g["log_y"].transform(lambda s: s.shift(1).expanding().mean())
    d["last3_mean"] = g["log_y"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    d["area_lag1"] = np.log(g["area_ha"].shift(1))
    d["hist_n"] = g["log_y"].transform(lambda s: s.shift(1).expanding().count())
    # peer signal: mean log yield of the same crop+season in OTHER districts in the previous year
    cs = d.groupby(["crop", "season", "year0"])["log_y"].agg(["sum", "count"]).reset_index()
    d = d.merge(cs.rename(columns={"sum": "cs_sum", "count": "cs_n", "year0": "peer_year"}), left_on=["crop", "season", "prev_year0"],
                right_on=["crop", "season", "peer_year"], how="left")
    own_prev = d["lag1"]
    d["peer_lag1"] = (d["cs_sum"] - own_prev) / (d["cs_n"] - 1).replace(0, np.nan)
    d = d[(d["prev_year0"] == d["year0"] - 1) & d["lag1"].notna()].drop(columns=["cs_sum", "cs_n", "peer_year"])
    return d.reset_index(drop=True)


FEATURES = ["year0", "crop_code", "season_code", "district_code", "lag1", "lag2", "hist_mean", "last3_mean", "area_lag1", "peer_lag1", "hist_n"]


def encode(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    for col in ("crop", "season", "district"):
        d[col + "_code"] = pd.factorize(d[col], sort=True)[0]
    for col in ("lag2", "peer_lag1"):
        d[col] = d[col].fillna(d["lag1"])                                      # first-history rows: fall back to the last observation
    return d


def crosscheck(df: pd.DataFrame, items: list[dict]) -> list[dict]:
    """Compare panel totals with figures typed from an independent publication (here: the Manipur Agriculture Department tables).
    Each item: label, year0, crops (names as in the panel), area_kha / production_kt (thousand ha / thousand t as printed)."""
    out = []
    for it in items:
        a = sum_by_year(df, it["crops"], int(it["year0"]), "area_ha") / 1000.0
        p = sum_by_year(df, it["crops"], int(it["year0"]), "production_t") / 1000.0
        out.append({"label": it["label"], "year0": int(it["year0"]), "panel_area_kha": a, "published_area_kha": it["area_kha"],
                    "area_rel_diff": (a - it["area_kha"]) / it["area_kha"], "panel_production_kt": p, "published_production_kt": it["production_kt"],
                    "production_rel_diff": (p - it["production_kt"]) / it["production_kt"]})
    return out
