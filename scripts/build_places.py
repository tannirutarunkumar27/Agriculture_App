"""Build app/web/places.json: every Indian district with its state, a point inside it, and its climate (NASA POWER monthly normals).

Why: the app should not ask a farmer for rainfall or temperature. Once the farmer picks a district (or shares GPS), the app reads
these numbers from satellite/reanalysis data. This table makes that work offline and where the phone cannot reach NASA POWER.

Inputs (download once into data/external/geo/, gitignored):
  geoBoundaries gbOpen IND ADM2 (districts, 2021; Pathways Data / lgdirectory.gov.in; ODbL 1.0) and ADM1 (states; DataMeet; CC BY 2.5 IN):
    https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/IND/ADM2/geoBoundaries-IND-ADM2_simplified.geojson
    https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/IND/ADM1/geoBoundaries-IND-ADM1_simplified.geojson
  NASA POWER climatology (MERRA-2, 0.5 x 0.625 degree grid; CC BY 4.0) is fetched by this script, one parameter and one 10 x 10 degree box
  per call, and cached in data/external/geo/power_*.json.

Output: app/web/places.json (ODbL 1.0, because it is derived from the geoBoundaries district database; attribution inside the file).
Each district row: [name, state index, lat, lon, T2M monthly mean degC x12, rain mm/day x12, RH2M % x12].
"""
from __future__ import annotations

import json
import math
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "external" / "geo"
OUT = ROOT / "app" / "web" / "places.json"
PARAMS = ["T2M", "PRECTOTCORR", "RH2M"]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
BOXES = [(la, lo) for la in (6, 16, 26) for lo in (68, 78, 88)] + [(36, 72), (36, 76)]  # India: 6-38N, 68-98E (Ladakh tops out near 37N)
URL = ("https://power.larc.nasa.gov/api/temporal/climatology/regional?parameters={p}&community=AG"
       "&latitude-min={a}&latitude-max={b}&longitude-min={c}&longitude-max={d}&format=JSON")


def fetch_grid() -> dict[tuple[float, float], dict[str, list[float]]]:
    grid: dict[tuple[float, float], dict[str, list[float]]] = {}
    for p in PARAMS:
        for la, lo in BOXES:
            cache = GEO / f"power_{p}_{la}_{lo}.json"
            if not cache.exists():
                url = URL.format(p=p, a=la, b=min(la + 10, 38), c=lo, d=min(lo + 10, 98))
                for attempt in range(4):
                    try:
                        with urllib.request.urlopen(url, timeout=180) as r:
                            cache.write_bytes(r.read())
                        break
                    except OSError:
                        time.sleep(2 ** attempt)
                else:
                    sys.exit(f"NASA POWER did not answer for {p} {la} {lo}")
            for f in json.loads(cache.read_text()).get("features", []):
                lon, lat = f["geometry"]["coordinates"][:2]
                vals = [f["properties"]["parameter"][p][m] for m in MONTHS]
                if all(v > -900 for v in vals):
                    grid.setdefault((round(lat, 3), round(lon, 3)), {})[p] = vals
    return {k: v for k, v in grid.items() if len(v) == len(PARAMS)}


def rings(geom: dict) -> list[list[list[float]]]:
    """Outer rings of a (Multi)Polygon."""
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [p[0] for p in polys]


def area_centroid(ring: list[list[float]]) -> tuple[float, float, float]:
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1], strict=True):
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    if abs(a) < 1e-12:
        return 0.0, ring[0][0], ring[0][1]
    return abs(a) / 2, cx / (3 * a), cy / (3 * a)


def inside(x: float, y: float, ring: list[list[float]]) -> bool:
    hit = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1], strict=True):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def point_in(geom: dict) -> tuple[float, float]:
    """A point inside the largest part: its centroid if inside, else the nearest-to-centroid point of a scan grid inside it."""
    _, ring = max(((area_centroid(r)[0], r) for r in rings(geom)), key=lambda t: t[0])
    _, x, y = area_centroid(ring)
    if inside(x, y, ring):
        return x, y
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    best = None
    for i in range(41):
        for j in range(41):
            px = min(xs) + (max(xs) - min(xs)) * i / 40
            py = min(ys) + (max(ys) - min(ys)) * j / 40
            if inside(px, py, ring):
                d = (px - x) ** 2 + (py - y) ** 2
                if best is None or d < best[0]:
                    best = (d, px, py)
    return (best[1], best[2]) if best else (x, y)


def climate_at(lat: float, lon: float, grid: dict) -> dict[str, list[float]]:
    """Inverse-distance mean of the 4 nearest grid cells (cells are about 55 x 65 km)."""
    near = sorted(grid, key=lambda k: (k[0] - lat) ** 2 + ((k[1] - lon) * math.cos(math.radians(lat))) ** 2)[:4]
    w = [1 / max(1e-6, math.hypot(k[0] - lat, (k[1] - lon) * math.cos(math.radians(lat)))) for k in near]
    return {p: [sum(wi * grid[k][p][m] for wi, k in zip(w, near, strict=True)) / sum(w) for m in range(12)] for p in PARAMS}


def main() -> None:
    GEO.mkdir(parents=True, exist_ok=True)
    adm2 = json.loads((GEO / "geoBoundaries-IND-ADM2_simplified.geojson").read_text())["features"]
    adm1 = json.loads((GEO / "geoBoundaries-IND-ADM1_simplified.geojson").read_text())["features"]
    grid = fetch_grid()
    states = sorted({f["properties"]["shapeName"] for f in adm1})
    rows = []
    for f in adm2:
        lon, lat = point_in(f["geometry"])
        st = next((f1["properties"]["shapeName"] for f1 in adm1 if any(inside(lon, lat, r) for r in rings(f1["geometry"]))), None)
        if st is None:  # coastal point just outside the simplified state outline: take the state with the nearest centroid
            st = min(adm1, key=lambda f1: sum((a - b) ** 2 for a, b in zip(point_in(f1["geometry"]), (lon, lat), strict=True)))["properties"]["shapeName"]
        c = climate_at(lat, lon, grid)
        rows.append([f["properties"]["shapeName"], states.index(st), round(lat, 3), round(lon, 3),
                     [round(v, 1) for v in c["T2M"]], [round(v, 2) for v in c["PRECTOTCORR"]], [round(v) for v in c["RH2M"]]])
    rows.sort(key=lambda r: (states[r[1]], r[0]))
    OUT.write_text(json.dumps({
        "_about": "Districts of India with a point inside each and its climate normals. Built by scripts/build_places.py.",
        "_licence": "ODbL 1.0 (derived from geoBoundaries IND ADM2 2021: Pathways Data Pvt. Ltd. / lgdirectory.gov.in). "
                    "States: geoBoundaries IND ADM1 from DataMeet, CC BY 2.5 IN. Climate: NASA POWER (MERRA-2) climatology 2001-2025, CC BY 4.0.",
        "_fields": ["district", "state_index", "lat", "lon", "temp_c_monthly", "rain_mm_per_day_monthly", "humidity_pct_monthly"],
        "states": states, "districts": rows}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} districts, {len(states)} states, {len(grid)} climate cells, {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
