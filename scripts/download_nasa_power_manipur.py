#!/usr/bin/env python3
"""Download daily NASA POWER weather for the nine legacy Manipur districts and write the files the project expects.

Run on YOUR machine (the assistant's environment cannot reach NASA):
    pip install requests pandas
    python scripts/download_nasa_power_manipur.py            # writes data/external/weather/*.csv and nasa_power_manipur_seasons.csv
Then upload data/external/nasa_power_manipur_seasons.csv (small) to the assistant.

Notes
* No API key is needed. Endpoint and parameter names are from NASA POWER documentation as summarised by search results; they were NOT tested
  from the assistant's environment. If ALLSKY or another parameter errors, drop it; if the AG community errors, try community=RE.
* POWER's grid is about 0.5 x 0.625 degrees, so several districts share a cell and the exact coordinate matters little. The coordinates below
  are APPROXIMATE district locations written from general knowledge (not from a boundary file): replace them with centroids from a
  boundary file if you have one.
* Dates: 1 Jan 1997 .. 31 Mar 2025 (so that Rabi 2024 is complete).
"""
import sys
import time
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cropdss import weather  # noqa: E402

DISTRICTS = {  # approximate (lat, lon): replace with boundary centroids when available
    "Bishnupur": (24.63, 93.77), "Chandel": (24.32, 94.00), "Churachandpur": (24.33, 93.68), "Imphal East": (24.80, 93.97),
    "Imphal West": (24.80, 93.94), "Senapati": (25.27, 94.02), "Tamenglong": (24.99, 93.50), "Thoubal": (24.64, 94.01), "Ukhrul": (25.10, 94.36),
}
URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMS = "PRECTOTCORR,T2M,T2M_MAX,T2M_MIN,RH2M"
OUT = Path("data/external")


def fetch(lat, lon, start="19970101", end="20250331", community="AG"):
    r = requests.get(URL, params={"parameters": PARAMS, "community": community, "latitude": lat, "longitude": lon, "start": start, "end": end,
                                  "format": "CSV"}, timeout=300)
    r.raise_for_status()
    return r.text


def main():
    (OUT / "weather").mkdir(parents=True, exist_ok=True)
    seasons = []
    for name, (lat, lon) in DISTRICTS.items():
        f = OUT / "weather" / f"nasa_power_{name.replace(' ', '_')}.csv"
        if not f.exists():
            print("downloading", name, lat, lon, flush=True)
            f.write_text(fetch(lat, lon))
            time.sleep(2)                                              # be polite to the service
        daily = weather.read_power_csv(str(f))
        seasons.append(weather.season_features(daily, name, range(1997, 2025)))
    out = pd.concat(seasons, ignore_index=True)
    out.to_csv(OUT / "nasa_power_manipur_seasons.csv", index=False)
    print("wrote", OUT / "nasa_power_manipur_seasons.csv", out.shape)


if __name__ == "__main__":
    main()
