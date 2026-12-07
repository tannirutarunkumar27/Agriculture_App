#!/usr/bin/env python3
"""Download daily NASA POWER weather for the EcoIrrigate Kolkata site and write the file the Paper 7 ablations read (``weather_csv`` in configs/paper7/twin_robust.yaml).

Run on YOUR machine (the assistant's build environment cannot reach NASA):
    pip install requests pandas
    python scripts/download_nasa_power_kolkata.py            # writes data/external/weather_kolkata_daily.csv
    python scripts/download_nasa_power_kolkata.py --lat 22.57 --lon 88.36 --start 20250101 --end 20250430

Output columns: date, tmin, tmax (C), rh_mean (%), wind_ms (m/s at 2 m), rs_mj (MJ m-2 day-1), precip_mm. Then set ``weather_csv`` in the config and rerun
``python -m cropdss.run configs/paper7/twin_robust.yaml``: it adds the Penman-Monteith ET0 ablation and a daily-precipitation ablation (rain spread evenly over the day, because its timing is unknown).

Honest limits. The endpoint and parameter names follow the NASA POWER documentation as summarised by search results and were NOT tested from the assistant's environment; if a
parameter errors, drop it (the ablations that need it are then skipped) or rerun with ``--community RE``. POWER is a gridded product of about 0.5 x 0.625 degrees, so it is a regional
estimate, not an on-site station, and its rainfall is a satellite-model blend that can miss or shift single storms. The coordinates default to central Kolkata and are approximate
(the EcoIrrigate release gives the city, not the plot). Radiation is converted from kWh m-2 day-1 to MJ if the file's units line says so.
"""
import argparse
import io
import sys
import time
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMS = "T2M_MAX,T2M_MIN,RH2M,WS2M,ALLSKY_SFC_SW_DWN,PRECTOTCORR"
RENAME = {"T2M_MAX": "tmax", "T2M_MIN": "tmin", "RH2M": "rh_mean", "WS2M": "wind_ms", "ALLSKY_SFC_SW_DWN": "rs_mj", "PRECTOTCORR": "precip_mm"}


def fetch(lat, lon, start, end, community="AG", retries=4, timeout=120):
    import requests  # imported here so that parse() can be used and tested without it

    last = None
    for attempt in range(retries):
        try:
            r = requests.get(URL, params={"parameters": PARAMS, "community": community, "latitude": lat, "longitude": lon, "start": start, "end": end, "format": "CSV"}, timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r.text
        except (requests.RequestException, OSError) as e:
            last = e
            time.sleep(5 * 2 ** attempt)
    raise RuntimeError(f"download failed after {retries} attempts: {last}")


def parse(text: str) -> pd.DataFrame:
    """Parse a POWER daily CSV into the file the ablations read; -999 is a missing value; radiation in kWh m-2 day-1 is converted to MJ (x 3.6)."""
    lines = text.splitlines()
    start = next((i + 1 for i, ln in enumerate(lines) if ln.strip() == "-END HEADER-"), None)
    if start is None:
        raise ValueError("not a POWER CSV: no '-END HEADER-' line (error page or truncated download?)")
    header = "\n".join(lines[:start]).lower()
    df = pd.read_csv(io.StringIO("\n".join(lines[start:]))).replace(-999, float("nan"))
    df["date"] = pd.to_datetime(df["YEAR"].astype(str) + df["DOY"].astype(int).astype(str).str.zfill(3), format="%Y%j")
    out = df.rename(columns=RENAME)[["date", *[v for v in RENAME.values() if v in df.rename(columns=RENAME).columns]]]
    if "rs_mj" in out and ("kw-hr" in header or "kwh" in header) and "mj" not in header.split("allsky_sfc_sw_dwn")[-1][:80]:
        out["rs_mj"] = out["rs_mj"] * 3.6
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lat", type=float, default=22.57)
    ap.add_argument("--lon", type=float, default=88.36)
    ap.add_argument("--start", default="20250101")
    ap.add_argument("--end", default="20250430")
    ap.add_argument("--community", default="AG")
    ap.add_argument("--out", default=str(REPO / "data" / "external" / "weather_kolkata_daily.csv"))
    a = ap.parse_args()
    df = parse(fetch(a.lat, a.lon, a.start, a.end, a.community))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(a.out).with_suffix(".tmp")
    df.to_csv(tmp, index=False)
    tmp.replace(a.out)
    print(f"wrote {a.out}: {len(df)} days, columns {list(df.columns)}, share missing {df.isna().mean().round(3).to_dict()}")


if __name__ == "__main__":
    sys.exit(main())
