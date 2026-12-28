"""Build per-state crop knowledge matrices from observed crop area, and test them against the national matrix.

Idea: the national matrix (FAO Ecocrop / ICAR, engine-data.json) says what a crop tolerates in general. A state matrix says
what the crop is actually grown under in that state: the area-weighted 5th/25th/75th/95th percentiles of season temperature and
annual rainfall over the districts where it is grown, shrunk toward the national matrix when few districts grow it.

Inputs  : APY crop area CSV (state, district, year, season, crop, area), district climate from places.json (NASA POWER normals).
Outputs : lovable-app/src/data/state-matrices.json (used by the app) and knowledge/evaluation.json (the test results).
Run     : APY_CSV=/path/to/crop_production_APY_1997_2015.csv python3 knowledge/build_state_matrices.py

What this is NOT: a validated agronomic recommendation. Grown is not the same as suitable (farmer choice, irrigation, markets,
subsidies). Soil pH has no state data here, so only temperature and rainfall envelopes change; pH stays national.
"""
import csv, collections, difflib, json, os, re, sys, unicodedata
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
_LOCAL = ROOT / "data_raw" / "crop_production_APY_1997_2015.csv"          # put the APY file here (not committed; see papers/REPRODUCE.md)
APY = Path(os.environ.get("APY_CSV", str(_LOCAL if _LOCAL.exists() else "/tmp/claude-0/s/839114907850/scratchpad/state_data_probe/keep/crop_production_APY_1997_2015.csv")))
PLACES = json.loads((ROOT / "lovable-app/src/data/places.json").read_text())
ENGINE = json.loads((ROOT / "lovable-app/src/data/engine-data.json").read_text())
OUT_MATRIX = ROOT / "lovable-app/src/data/state-matrices.json"
OUT_EVAL = ROOT / "knowledge/evaluation.json"

YEARS = range(2001, 2015)            # overlap of the crop file (to 2015, thin at the end) and the 2001-2025 climate normals
MIN_DISTRICTS = 5                    # fewer districts than this -> keep the national matrix for that crop in that state
SHRINK_K = 20.0                      # state weight = n / (n + K); K=20 was fixed from an early sweep; K=5..20 agree within 0.001 and nested CV picks 5 (evaluation_revision.json)
PRESENT_SHARE = 0.005                # a crop counts as "grown" in a district above 0.5% of its cropped area
FOLDS, SEED = 5, 0
DAYS = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
SEASON_MONTHS = {"kharif": [5, 6, 7, 8, 9], "rabi": [9, 10, 11, 0, 1, 2], "summer": [2, 3, 4, 5], "autumn": [7, 8, 9, 10],
                 "winter": [11, 0, 1], "whole year": list(range(12))}

# engine crop key -> labels in the APY file
CROSSWALK = {
    "rice": ["Rice"], "maize": ["Maize"], "chickpea": ["Gram"], "kidneybeans": ["Rajmash Kholar"], "pigeonpeas": ["Arhar/Tur"],
    "mothbeans": ["Moth"], "mungbean": ["Moong(Green Gram)"], "blackgram": ["Urad"], "lentil": ["Masoor", "Lentil"],
    "banana": ["Banana"], "mango": ["Mango"], "grapes": ["Grapes"], "apple": ["Apple"], "orange": ["Orange"], "papaya": ["Papaya"],
    "coconut": ["Coconut"], "cotton": ["Cotton(lint)"], "jute": ["Jute", "Jute & mesta"], "coffee": ["Coffee"], "wheat": ["Wheat"],
    "sugarcane": ["Sugarcane"], "groundnut": ["Groundnut"], "soybean": ["Soyabean"], "sorghum": ["Jowar"], "pearlmillet": ["Bajra"],
    "fingermillet": ["Ragi"], "sunflower": ["Sunflower"], "potato": ["Potato"], "sesame": ["Sesamum"], "castor": ["Castor seed"],
    "eggplant": ["Brinjal"], "onion": ["Onion"], "okra": ["Bhindi"],
}
LABEL_TO_KEY = {lab.lower(): k for k, labs in CROSSWALK.items() for lab in labs}


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]", "", s)


def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


# ---- district lookup
state_idx = {norm(s): i for i, s in enumerate(PLACES["states"])}
by_state = collections.defaultdict(dict)
for i, d in enumerate(PLACES["districts"]):
    by_state[d[1]][norm(d[0])] = i


def match_district(si, name):
    n = norm(name)
    pool = by_state[si]
    if n in pool:
        return pool[n]
    m = difflib.get_close_matches(n, list(pool), 1, 0.85)
    return pool[m[0]] if m else None


def climate(di, months):
    d = PLACES["districts"][di]
    t = [d[4][m] for m in months]
    return float(min(t)), float(max(t)), float(sum(d[5][m] * DAYS[m] for m in range(12)))   # same as the app: season temperature range


# ---- read crop rows -> (state, district index, crop key, season) -> area
agg = collections.defaultdict(float)
total_area = collections.defaultdict(float)
unmatched = set()
with open(APY, encoding="utf8") as f:
    for r in csv.DictReader(f):
        try:
            year, area = int(r["Crop_Year"]), float(r["Area"])
        except ValueError:
            continue
        if year not in YEARS or not area > 0:
            continue
        st = norm(r["State_Name"].strip())
        if st not in state_idx:
            continue
        di = match_district(state_idx[st], r["District_Name"].strip())
        if di is None:
            unmatched.add((r["State_Name"].strip(), r["District_Name"].strip()))
            continue
        total_area[di] += area
        key = LABEL_TO_KEY.get(r["Crop"].strip().lower())
        season = r["Season"].strip().lower()
        if key and season in SEASON_MONTHS:
            agg[(di, key, season)] += area
print(f"records kept: {len(agg)} (district, crop, season) cells | districts with data: {len(total_area)} | unmatched district names: {len(unmatched)}")

# rows per (district, crop): modal season, area share
cell = collections.defaultdict(dict)       # (di, crop) -> {season: area}
for (di, k, s), a in agg.items():
    cell[(di, k)][s] = a
dc = {}                                    # (di, crop) -> dict(season, area, share)
for (di, k), seasons in cell.items():
    season = max(seasons, key=seasons.get)
    dc[(di, k)] = {"season": season, "area": sum(seasons.values()), "share": sum(seasons.values()) / total_area[di]}
for (di, k), v in dc.items():
    v["tlo"], v["thi"], v["rain"] = climate(di, SEASON_MONTHS[v["season"]])


def wquant(x, w, qs):
    o = np.argsort(x)
    x, w = np.asarray(x)[o], np.asarray(w)[o]
    c = (np.cumsum(w) - 0.5 * w) / w.sum()
    return [float(np.interp(q, c, x)) for q in qs]


QS = (0.05, 0.25, 0.75, 0.95)
FAO = ENGINE["envelopes"]


def fit(rows, crop, feat, shrink, prior=None):
    """rows: list of (temp low, temp high, rain, area). Temperature is fitted on both range ends, because the app scores a range. returns [vmin, optlo, opthi, vmax] or None.
    prior: envelope to shrink toward (the pooled national observed envelope when available, else FAO)."""
    n = len(rows)
    if n < MIN_DISTRICTS:
        return None
    if feat == "temperature":
        x = [r[0] for r in rows] + [r[1] for r in rows]
        w = [r[3] / 2 for r in rows] * 2
    else:
        x, w = [r[2] for r in rows], [r[3] for r in rows]
    obs = np.array(wquant(x, w, QS))
    nat = np.array(prior if prior is not None else FAO[crop][feat], dtype=float)
    wt = n / (n + SHRINK_K) if shrink else 1.0
    est = np.sort(wt * obs + (1 - wt) * nat)
    return [round(float(v), 2) for v in est]


def build(train_dis, by="state", nat=None):
    """train_dis: set of district indices usable for fitting. returns {state_index or 'ALL': {crop: {feature: env, n}}}
    nat: pooled national observed matrix (from build(..., 'all')['ALL']); state fits shrink toward it, then FAO."""
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for (di, k), v in dc.items():
        if di in train_dis:
            g = PLACES["districts"][di][1] if by == "state" else "ALL"
            groups[g][k].append((v["tlo"], v["thi"], v["rain"], v["area"]))
    out = {}
    for g, crops in groups.items():
        out[g] = {}
        for k, rows in crops.items():
            if k not in FAO:
                continue
            pr = (lambda f: nat[k][f]) if (by == "state" and nat and k in nat) else (lambda f: None)
            e = {f: fit(rows, k, f, shrink=(by == "state"), prior=pr(f)) for f in ("temperature", "rainfall")}
            if all(e.values()):
                out[g][k] = {**e, "n": len(rows)}
    return out


def trap(v, a, b, c, d):
    if not (a <= v <= d):
        return 0.0
    if b <= v <= c:
        return 1.0
    return (v - a) / (b - a) if v < b else (d - v) / (d - c)


def score(env, tlo, thi, r):
    """Same rule as the app engine: the worst of the two ends of the temperature range, and rainfall."""
    return min(trap(tlo, *env["temperature"]), trap(thi, *env["temperature"]), trap(r, *env["rainfall"]))


def fao_env(k):
    return {"temperature": FAO[k]["temperature"], "rainfall": FAO[k]["rainfall"]}


def auc(scores, grown):
    pos = [s for s, g in zip(scores, grown) if g]
    neg = [s for s, g in zip(scores, grown) if not g]
    if not pos or not neg:
        return None
    wins = sum((p > q) + 0.5 * (p == q) for p in pos for q in neg)
    return wins / (len(pos) * len(neg))


