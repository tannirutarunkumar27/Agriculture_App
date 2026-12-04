#!/usr/bin/env python3
"""Download daily NASA POWER weather for the nine legacy Manipur districts and write the files the project expects.

Run on YOUR machine (the assistant's environment cannot reach NASA):
    pip install requests pandas numpy
    python scripts/download_nasa_power_manipur.py            # writes data/external/weather/*.csv and data/external/nasa_power_manipur_seasons.csv
    python scripts/download_nasa_power_manipur.py --out D:/data --start 19970101 --end 20250331 --community AG
Then upload nasa_power_manipur_seasons.csv (small) to the assistant, or point ``weather_csv`` in configs/real/apy_manipur.yaml at it.

Notes
* No API key is needed. Endpoint and parameter names follow the NASA POWER documentation as summarised by search results; they were NOT tested from the
  assistant's environment. If ALLSKY or another parameter errors, drop it; if the AG community errors, rerun with --community RE.
* POWER's grid is about 0.5 x 0.625 degrees, so several districts share a cell and then get IDENTICAL weather: the exact coordinate matters little, but
  districts in one cell cannot be told apart by weather. The coordinates below are APPROXIMATE (general knowledge, not a boundary file): replace them with
  centroids from a boundary file if you have one. The script reports which districts received identical series.
* Dates: 1 Jan 1997 .. 31 Mar 2025 (so that Rabi 2024 is complete). Annual (Jun Y .. May Y+1) 2024 is incomplete and is dropped by ``weather.join_weather``.
* Robustness: each download is retried with back-off, validated (parsable, enough days, expected columns, share of -999 values) and written atomically, so a
  truncated response is never cached. Paths are relative to the REPOSITORY, not to the folder you run the script from, unless --out is given.
"""
import argparse
import sys
import time
from pathlib import Path

import pandas as pd
import requests

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from cropdss import weather  # noqa: E402

DISTRICTS = {  # approximate (lat, lon): replace with boundary centroids when available
    "Bishnupur": (24.63, 93.77), "Chandel": (24.32, 94.00), "Churachandpur": (24.33, 93.68), "Imphal East": (24.80, 93.97),
    "Imphal West": (24.80, 93.94), "Senapati": (25.27, 94.02), "Tamenglong": (24.99, 93.50), "Thoubal": (24.64, 94.01), "Ukhrul": (25.10, 94.36),
}
URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMS = "PRECTOTCORR,T2M,T2M_MAX,T2M_MIN,RH2M"
EXPECTED = {"rain_mm", "t_mean", "t_max", "t_min", "rh"}


def fetch(lat, lon, start, end, community="AG", retries=4, timeout=300):
    """One POWER point request with exponential back-off on network errors, HTTP 429/5xx and truncated bodies."""
    last = None
    for attempt in range(retries):
        try:
            r = requests.get(URL, params={"parameters": PARAMS, "community": community, "latitude": lat, "longitude": lon, "start": start, "end": end,
                                          "format": "CSV"}, timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r.text
        except (requests.RequestException, OSError) as e:
            last = e
            time.sleep(5 * 2 ** attempt)
    raise RuntimeError(f"download failed after {retries} attempts: {last}")


def validate(text, start, end, min_valid_share=0.95):
    """Parse the CSV and check it before it is cached; returns the parsed daily frame."""
    daily = weather.read_power_csv(text)
    missing = EXPECTED - set(daily.columns)
    if missing:
        raise ValueError(f"columns missing from the response: {sorted(missing)} (drop the parameter or change --community)")
    n_expected = (pd.Timestamp(end) - pd.Timestamp(start)).days + 1
    if len(daily) < 0.99 * n_expected:
        raise ValueError(f"only {len(daily)} of {n_expected} days returned (truncated response?)")
    share_valid = float(daily["rain_mm"].notna().mean())
    if share_valid < min_valid_share:
        raise ValueError(f"only {share_valid:.1%} of rainfall values are valid (-999 = missing)")
    return daily


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(REPO / "data" / "external"), help="output folder (default: <repo>/data/external)")
    ap.add_argument("--start", default="19970101")
    ap.add_argument("--end", default="20250331")
    ap.add_argument("--community", default="AG", choices=["AG", "RE", "SB"])
    ap.add_argument("--first-year", type=int, default=1997)
    ap.add_argument("--last-year", type=int, default=2024)
    a = ap.parse_args(argv)
    out = Path(a.out)
    (out / "weather").mkdir(parents=True, exist_ok=True)
    seasons, series = [], {}
    for name, (lat, lon) in DISTRICTS.items():
        f = out / "weather" / f"nasa_power_{name.replace(' ', '_')}.csv"
        if f.exists():
            try:
                daily = validate(f.read_text(encoding="utf-8"), a.start, a.end)
            except ValueError as e:
                print(f"cached file for {name} is invalid ({e}); downloading again", flush=True)
                f.unlink()
        if not f.exists():
            print("downloading", name, lat, lon, flush=True)
            text = fetch(lat, lon, a.start, a.end, a.community)
            daily = validate(text, a.start, a.end)
            tmp = f.with_suffix(".tmp")
            tmp.write_text(text, encoding="utf-8")
            tmp.replace(f)                                                # atomic: never leave a half-written cache file
            time.sleep(2)                                                 # be polite to the service
        else:
            daily = validate(f.read_text(encoding="utf-8"), a.start, a.end)
        series[name] = daily.set_index("date")["rain_mm"]
        seasons.append(weather.season_features(daily, name, range(a.first_year, a.last_year + 1)))
    table = pd.concat(seasons, ignore_index=True)
    dest = out / "nasa_power_manipur_seasons.csv"
    table.to_csv(dest, index=False)
    names = list(series)
    same = [(names[i], names[j]) for i in range(len(names)) for j in range(i + 1, len(names)) if series[names[i]].equals(series[names[j]])]
    print("wrote", dest, table.shape)
    if same:
        print("NOTE: these district pairs share a POWER grid cell and have identical weather:", same)


if __name__ == "__main__":
    main()
