#!/usr/bin/env python3
"""Download daily NASA POWER weather (rainfall, relative humidity, temperature) for every district of Kerala and Tamil Nadu in the DES panel, and write one season-feature
CSV per state in the format ``weather.join_weather`` and the ``apy_forecast`` experiment read (``weather_csv``).

    python scripts/download_nasa_power_states.py                       # Kerala + Tamil Nadu -> data/external/nasa_power_<state>_seasons.csv
    python scripts/download_nasa_power_states.py --states Kerala --start 20000101 --end 20200331

What this is and is not
* POWER is a GRIDDED reanalysis/satellite product (about 0.5 x 0.625 degrees), not a rain gauge or a field humidity sensor. It gives every district a rainfall and humidity
  series, but districts inside one grid cell get IDENTICAL weather (the script reports them), and gridded rainfall can miss local convective storms.
* The coordinates below are APPROXIMATE district-headquarters positions from general knowledge, NOT boundary centroids and NOT checked against a gazetteer. At a 0.5 degree grid
  a few hundredths of a degree rarely change the cell, but replace them with boundary centroids (e.g. from the Census/LGD boundary file) before relying on a single district.
* Soil nutrients (N, P, K) are NOT available from this source; see docs/49_field_data_collection_protocol.md.
Downloads reuse the retry, validation and atomic-write logic of scripts/download_nasa_power_manipur.py.
"""
import argparse
import sys
import time
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
import download_nasa_power_manipur as base  # noqa: E402

from cropdss import weather  # noqa: E402

STATES = {
    "Kerala": {
        "Alappuzha": (9.49, 76.33), "Ernakulam": (9.98, 76.28), "Idukki": (9.85, 76.97), "Kannur": (11.87, 75.37), "Kasaragod": (12.50, 74.99),
        "Kollam": (8.89, 76.61), "Kottayam": (9.59, 76.52), "Kozhikode": (11.26, 75.78), "Malappuram": (11.07, 76.07), "Palakkad": (10.78, 76.65),
        "Pathanamthitta": (9.26, 76.78), "Thiruvananthapuram": (8.52, 76.94), "Thrissur": (10.53, 76.21), "Wayanad": (11.61, 76.08),
    },
    "Tamil Nadu": {
        "Ariyalur": (11.14, 79.08), "Chennai": (13.08, 80.27), "Coimbatore": (11.00, 76.96), "Cuddalore": (11.75, 79.77), "Dharmapuri": (12.13, 78.16),
        "Dindigul": (10.37, 77.98), "Erode": (11.34, 77.72), "Kancheepuram": (12.83, 79.70), "Kanniyakumari": (8.18, 77.43), "Karur": (10.96, 78.08),
        "Krishnagiri": (12.52, 78.21), "Madurai": (9.92, 78.12), "Nagapattinam": (10.77, 79.84), "Namakkal": (11.22, 78.17), "Perambalur": (11.23, 78.88),
        "Pudukkottai": (10.38, 78.82), "Ramanathapuram": (9.37, 78.83), "Salem": (11.66, 78.15), "Sivaganga": (9.85, 78.48), "Thanjavur": (10.79, 79.14),
        "The Nilgiris": (11.41, 76.70), "Theni": (10.01, 77.48), "Thiruvallur": (13.14, 79.91), "Thiruvarur": (10.77, 79.64), "Thoothukkudi": (8.76, 78.13),
        "Tiruchirappalli": (10.79, 78.70), "Tirunelveli": (8.73, 77.70), "Tiruppur": (11.11, 77.34), "Tiruvannamalai": (12.23, 79.07), "Vellore": (12.92, 79.13),
        "Viluppuram": (11.94, 79.49), "Virudhunagar": (9.59, 77.96),
    },
}


def slug(s: str) -> str:
    return s.lower().replace(" ", "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(REPO / "data" / "external"))
    ap.add_argument("--states", nargs="+", default=list(STATES), choices=list(STATES))
    ap.add_argument("--start", default="20000101")
    ap.add_argument("--end", default="20200331")
    ap.add_argument("--community", default="AG", choices=["AG", "RE", "SB"])
    ap.add_argument("--first-year", type=int, default=2000)
    ap.add_argument("--last-year", type=int, default=2019)
    a = ap.parse_args(argv)
    out = Path(a.out)
    (out / "weather").mkdir(parents=True, exist_ok=True)
    for state in a.states:
        seasons, series = [], {}
        for name, (lat, lon) in STATES[state].items():
            f = out / "weather" / f"nasa_power_{slug(state)}_{name.replace(' ', '_')}.csv"
            daily = None
            if f.exists():
                try:
                    daily = base.validate(f.read_text(encoding="utf-8"), a.start, a.end)
                except ValueError as e:
                    print(f"cached file for {name} is invalid ({e}); downloading again", flush=True)
                    f.unlink()
            if daily is None:
                print("downloading", state, name, lat, lon, flush=True)
                text = base.fetch(lat, lon, a.start, a.end, a.community)
                daily = base.validate(text, a.start, a.end)
                tmp = f.with_suffix(".tmp")
                tmp.write_text(text, encoding="utf-8")
                tmp.replace(f)
                time.sleep(1)
            series[name] = daily.set_index("date")["rain_mm"]
            seasons.append(weather.season_features(daily, name, range(a.first_year, a.last_year + 1)))
        table = pd.concat(seasons, ignore_index=True)
        dest = out / f"nasa_power_{slug(state)}_seasons.csv"
        table.to_csv(dest, index=False)
        names = list(series)
        same = [(names[i], names[j]) for i in range(len(names)) for j in range(i + 1, len(names)) if series[names[i]].equals(series[names[j]])]
        cells = len(names) - len({tuple(series[n].round(3).tolist()) for n in names})
        print(f"wrote {dest} {table.shape}; {len(names)} districts, {len(names) - cells} distinct weather series", flush=True)
        if same:
            print("NOTE: district pairs sharing a POWER grid cell (identical weather):", same, flush=True)


if __name__ == "__main__":
    main()
