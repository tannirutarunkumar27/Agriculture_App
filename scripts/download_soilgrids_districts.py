#!/usr/bin/env python3
"""Download MODELLED soil covariates (SoilGrids 2.0, ISRIC; CC BY 4.0) for the districts used in the real-data experiments.

    python scripts/download_soilgrids_districts.py                  # -> data/soil/soilgrids_districts.csv

What this is and is not
* SoilGrids is a machine-learning map at 250 m, NOT a laboratory measurement of the farmer's field. It gives pH (H2O), total nitrogen, soil organic carbon, clay and sand. It has NO plant-available P or K and no Olsen-P / ammonium-acetate K. Available N, P, K for Indian fields come from Soil Health Card laboratory data
  (soilhealth.dac.gov.in / data.gov.in), which this session cannot reach; see docs/49_field_data_collection_protocol.md.
* Values are the depth-weighted mean of the 0-5 and 5-15 cm layers (topsoil, 0-15 cm) at the district-headquarters coordinate (APPROXIMATE, unverified). When that pixel is masked (water, built-up) the
  script takes the median of the nearest unmasked pixels on a 0.05 and then 0.10 degree ring and records the offset in ``sample_note``. A headquarters pixel is not the
  district average: districts are large and soils vary, so this is a coarse covariate.
* One request per point, four in parallel; the service is slow and rate limited, so the script backs off on HTTP 429/5xx.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import download_nasa_power_manipur as manipur  # noqa: E402
import download_nasa_power_states as states  # noqa: E402

URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"
PROPS = ["phh2o", "nitrogen", "soc", "clay", "sand"]
DEPTHS = {"0-5cm": 5.0, "5-15cm": 10.0}      # layer thickness (cm) for the depth-weighted mean
OUT_NAME = {"phh2o": "ph_h2o", "nitrogen": "total_n_g_kg", "soc": "soc_g_kg", "clay": "clay_pct", "sand": "sand_pct"}


def query(lat: float, lon: float, retries: int = 5, sleep: float = 3.0):
    """Return {property: depth-weighted mean in target units} or None when every layer is masked."""
    import requests                      # imported here: only the download needs it (not in the pinned test dependencies)

    params = [("lon", f"{lon:.4f}"), ("lat", f"{lat:.4f}"), ("value", "mean")] + [("property", p) for p in PROPS] + [("depth", d) for d in DEPTHS]
    for k in range(retries):
        try:
            r = requests.get(URL, params=params, timeout=300)
        except requests.RequestException as e:
            print("   request error:", type(e).__name__, flush=True)
            time.sleep(sleep * (k + 1))
            continue
        if r.status_code == 200:
            break
        print("   HTTP", r.status_code, flush=True)
        time.sleep(sleep * (k + 1) * 2)
    else:
        raise RuntimeError(f"SoilGrids request failed for {lat},{lon}")
    out = {}
    for layer in r.json()["properties"]["layers"]:
        d = layer["unit_measure"]["d_factor"]
        num = den = 0.0
        for dep in layer["depths"]:
            v = dep["values"]["mean"]
            if v is None:
                continue
            w = DEPTHS[dep["label"]]
            num += w * v / d
            den += w
        if den:
            out[layer["name"]] = num / den
    return out or None


def sample(lat: float, lon: float):
    """HQ pixel first; if masked, the median of the nearest unmasked pixels on a 0.05 then a 0.10 degree ring."""
    got = query(lat, lon)
    if got:
        return got, "headquarters pixel"
    for step in (0.05, 0.10):
        pts = [(lat + a * step, lon + b * step) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))]
        vals = []
        for la, lo in pts:
            g = query(la, lo)
            if g:
                vals.append(g)
        if vals:
            return {k: float(np.median([v[k] for v in vals if k in v])) for k in vals[0]}, f"median of {len(vals)} unmasked pixels on a {step} degree ring"
    return None, "all pixels masked"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(REPO / "data" / "soil" / "soilgrids_districts.csv"))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--reverse", action="store_true", help="process districts from the end (to split a run across two processes with different --out files, then concatenate)")
    a = ap.parse_args(argv)
    todo = [(s, d, ll) for s, ds in states.STATES.items() for d, ll in ds.items()] + [("Manipur", d, ll) for d, ll in manipur.DISTRICTS.items()]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    have = set(zip(done.get("state", []), done.get("district", []), strict=False))
    rows = done.to_dict("records")
    pending = [(st, d, ll) for st, d, ll in todo if (st, d) not in have]
    if a.reverse:
        pending.reverse()

    def work(item):
        st, d, (lat, lon) = item
        print("soilgrids", st, d, lat, lon, flush=True)
        vals, note = sample(lat, lon)
        row = {"state": st, "district": d, "lat": lat, "lon": lon, "sample_note": note}
        row.update({OUT_NAME[k]: round(v, 3) for k, v in (vals or {}).items()})
        return row

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for fut in as_completed([ex.submit(work, it) for it in pending]):
            row = fut.result()
            rows.append(row)
            pd.DataFrame(rows).to_csv(out.with_suffix(".tmp"), index=False)
            out.with_suffix(".tmp").replace(out)
    print("wrote", out, len(rows), "rows")


if __name__ == "__main__":
    main()
