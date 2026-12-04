"""Daily weather (NASA POWER point CSV) -> district x year x season features, joined to the APY panel.

Seasons follow the agricultural calendar used in the DES panel: Kharif of year Y = 1 Jun .. 31 Oct of Y; Rabi of year Y = 1 Nov Y .. 31 Mar Y+1;
every other season label ('Whole Year', 'Summer', 'Autumn', 'Winter') gets the agricultural-year aggregate Jun Y .. May Y+1.
Features: total rainfall, rainy days (>= 1 mm), longest dry spell (< 1 mm), mean/max/min temperature, mean relative humidity, number of days with a valid rainfall value (``n_days``).
POWER marks missing values as -999. The weather of the TARGET season is used (a "nowcast"); a planning-time recommender would need forecasts instead.
"""

from __future__ import annotations

import io

import numpy as np
import pandas as pd

COLS = {"PRECTOTCORR": "rain_mm", "T2M": "t_mean", "T2M_MAX": "t_max", "T2M_MIN": "t_min", "RH2M": "rh"}


def read_power_csv(source) -> pd.DataFrame:
    """Parse one NASA POWER daily point CSV (path or text): skips the header block, converts -999 to NaN, returns date + variables."""
    text = source if isinstance(source, str) and "\n" in source else open(source, encoding="utf-8").read()
    lines = text.splitlines()
    start = next((i + 1 for i, ln in enumerate(lines) if ln.strip() == "-END HEADER-"), None)
    if start is None:
        start = next((i for i, ln in enumerate(lines) if ln.startswith("YEAR")), None)
        if start is None:
            raise ValueError("not a POWER CSV: no '-END HEADER-' line and no YEAR header (error page or truncated download?)")
    df = pd.read_csv(io.StringIO("\n".join(lines[start:])))
    df = df.replace(-999, np.nan).replace(-999.0, np.nan)
    if "DOY" in df.columns and "MO" not in df.columns:
        df["date"] = pd.to_datetime(df["YEAR"].astype(str) + df["DOY"].astype(int).astype(str).str.zfill(3), format="%Y%j")
    else:
        df["date"] = pd.to_datetime(dict(year=df["YEAR"], month=df["MO"], day=df["DY"]))
    keep = {k: v for k, v in COLS.items() if k in df.columns}
    return df.rename(columns=keep)[["date", *keep.values()]]


def _longest_run(mask: np.ndarray) -> int:
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def _features(d: pd.DataFrame) -> dict:
    rain = d["rain_mm"].to_numpy(float) if "rain_mm" in d else np.array([])
    out = {"n_days": int(d["rain_mm"].notna().sum()) if "rain_mm" in d else int(len(d))}          # days with a VALID rainfall value, not merely rows
    if len(rain):
        ok = ~np.isnan(rain)
        out.update({"rain_total_mm": float(np.nansum(rain)) if ok.any() else float("nan"), "rainy_days": int(np.sum(rain[ok] >= 1.0)), "dry_spell_max": _longest_run(ok & (rain < 1.0))})
    for k in ("t_mean", "t_max", "t_min", "rh"):
        if k in d:
            out[k] = float(d[k].mean())
    return out


def season_features(daily: pd.DataFrame, district: str, years) -> pd.DataFrame:
    """One row per (district, year0, season_class) with season_class in {'Kharif', 'Rabi', 'Annual'}; incomplete seasons keep their n_days."""
    rows = []
    for y in years:
        windows = {"Kharif": (f"{y}-06-01", f"{y}-10-31"), "Rabi": (f"{y}-11-01", f"{y + 1}-03-31"), "Annual": (f"{y}-06-01", f"{y + 1}-05-31")}
        for name, (a, b) in windows.items():
            d = daily[(daily["date"] >= a) & (daily["date"] <= b)]
            if len(d):
                rows.append({"district": district, "year0": int(y), "season_class": name, **_features(d)})
    return pd.DataFrame(rows)


def season_class(season: pd.Series) -> pd.Series:
    return season.where(season.isin(["Kharif", "Rabi"]), "Annual")


def join_weather(panel: pd.DataFrame, weather: pd.DataFrame, min_days_share: float = 0.9) -> pd.DataFrame:
    """Attach the target season's weather to each panel row; seasons with fewer than ``min_days_share`` of their days are dropped."""
    w = weather.copy()
    full = {"Kharif": 153, "Rabi": 151, "Annual": 365}
    w = w[w["n_days"] >= w["season_class"].map(full) * min_days_share]
    p = panel.copy()
    p["season_class"] = season_class(p["season"])
    out = p.merge(w.drop(columns=["n_days"]), on=["district", "year0", "season_class"], how="inner")
    return out.drop(columns=["season_class"])


WEATHER_FEATURES = ["rain_total_mm", "rainy_days", "dry_spell_max", "t_mean", "t_max", "t_min", "rh"]
