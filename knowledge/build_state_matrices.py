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
APY = Path(os.environ.get("APY_CSV", "/tmp/claude-0/s/839114907850/scratchpad/state_data_probe/keep/crop_production_APY_1997_2015.csv"))
PLACES = json.loads((ROOT / "lovable-app/src/data/places.json").read_text())
ENGINE = json.loads((ROOT / "lovable-app/src/data/engine-data.json").read_text())
OUT_MATRIX = ROOT / "lovable-app/src/data/state-matrices.json"
OUT_EVAL = ROOT / "knowledge/evaluation.json"

YEARS = range(2001, 2015)            # overlap of the crop file (to 2015, thin at the end) and the 2001-2025 climate normals
MIN_DISTRICTS = 5                    # fewer districts than this -> keep the national matrix for that crop in that state
SHRINK_K = 10.0                      # state weight = n / (n + K), n = districts growing the crop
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


# ---- evaluation: out-of-fold districts within each state
rng = np.random.default_rng(SEED)
districts = sorted({di for (di, _k) in dc})
fold_of = {}
for si in sorted({PLACES["districts"][d][1] for d in districts}):
    ds = [d for d in districts if PLACES["districts"][d][1] == si]
    rng.shuffle(ds)
    for j, d in enumerate(ds):
        fold_of[d] = j % FOLDS
conds = collections.defaultdict(list)       # condition -> list of per-district AUC
state_res = collections.defaultdict(lambda: collections.defaultdict(list))
shuffle_draws = 20
for fold in range(FOLDS):
    train = {d for d in districts if fold_of[d] != fold}
    test = [d for d in districts if fold_of[d] == fold]
    nat_m = build(train, "all")["ALL"]
    st_m = build(train, "state", nat_m)
    states_with = [s for s in st_m]
    for d in test:
        si = PLACES["districts"][d][1]
        if si not in st_m:
            continue
        crops = [k for k in st_m[si] if k in nat_m]          # crops all conditions can score
        if len(crops) < 4:
            continue
        # temperature/rain evaluated in the crop's own season in this district (season fixed by what is observed in the state)
        seas = {}
        for k in crops:
            sc = collections.Counter()
            for (dd, kk), v in dc.items():
                if kk == k and PLACES["districts"][dd][1] == si and dd in train:
                    sc[v["season"]] += v["area"]
            seas[k] = max(sc, key=sc.get)
        clim = {k: climate(d, SEASON_MONTHS[seas[k]]) for k in crops}
        grown = [dc.get((d, k), {"share": 0})["share"] >= PRESENT_SHARE for k in crops]
        def run(envfun):
            return auc([score(envfun(k), *clim[k]) for k in crops], grown)
        res = {
            "national_FAO": run(fao_env),
            "national_observed": run(lambda k: nat_m[k]),
            "state_matrix": run(lambda k: st_m[si][k]),
        }
        sh = []
        others = [s for s in states_with if s != si]
        for _ in range(shuffle_draws):
            o = st_m[others[int(rng.integers(len(others)))]]
            sh.append(run(lambda k: o.get(k, st_m[si][k])))
        res["shuffled_state"] = float(np.mean([x for x in sh if x is not None])) if any(x is not None for x in sh) else None
        if all(v is not None for v in res.values()):
            for c, v in res.items():
                conds[c].append(v)
                state_res[PLACES["states"][si]][c].append(v)

n = len(conds["state_matrix"])
summ = {}
boot = np.random.default_rng(1)
for c, v in conds.items():
    a = np.array(v)
    bs = [a[boot.integers(0, len(a), len(a))].mean() for _ in range(2000)]
    summ[c] = {"mean_auc": round(float(a.mean()), 4), "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]}
diff = np.array(conds["state_matrix"]) - np.array(conds["national_FAO"])
bs = [diff[boot.integers(0, len(diff), len(diff))].mean() for _ in range(2000)]
paired = {"state_minus_FAO": {"mean": round(float(diff.mean()), 4), "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]}}
diff2 = np.array(conds["state_matrix"]) - np.array(conds["shuffled_state"])
bs2 = [diff2[boot.integers(0, len(diff2), len(diff2))].mean() for _ in range(2000)]
paired["state_minus_shuffled"] = {"mean": round(float(diff2.mean()), 4), "ci95": [round(float(np.percentile(bs2, 2.5)), 4), round(float(np.percentile(bs2, 97.5)), 4)]}
diff3 = np.array(conds["state_matrix"]) - np.array(conds["national_observed"])
bs3 = [diff3[boot.integers(0, len(diff3), len(diff3))].mean() for _ in range(2000)]
paired["state_minus_national_observed"] = {"mean": round(float(diff3.mean()), 4), "ci95": [round(float(np.percentile(bs3, 2.5)), 4), round(float(np.percentile(bs3, 97.5)), 4)]}
better = sum(1 for v in state_res.values() if np.mean(v["state_matrix"]) > np.mean(v["national_observed"]))
paired["states_where_state_beats_national_observed"] = f"{better} of {len(state_res)}"
per_state = {s: {"districts": len(v["state_matrix"]), "state_matrix": round(float(np.mean(v["state_matrix"])), 3), "national_FAO": round(float(np.mean(v["national_FAO"])), 3)}
             for s, v in sorted(state_res.items())}
report = {"districts_evaluated": n, "folds": FOLDS, "seed": SEED, "metric": "mean per-district AUC of crop suitability score for crops grown vs not grown (temperature + rainfall only)",
          "conditions": summ, "paired": paired, "per_state": per_state,
          "settings": {"years": [YEARS.start, YEARS.stop - 1], "min_districts": MIN_DISTRICTS, "shrink_k": SHRINK_K, "present_share": PRESENT_SHARE}}
OUT_EVAL.write_text(json.dumps(report, indent=1))
print(json.dumps({"n": n, **summ, **paired}, indent=1))

# ---- final matrices from ALL districts, in the app's format
nat_all = build(set(districts), "all")["ALL"]
final = build(set(districts), "state", nat_all)
app = {"meta": {"about": "Per-state temperature and rainfall envelopes [min, optimum low, optimum high, max] from observed crop area; "
                         "shrunk toward the pooled national observed envelope, then the national FAO/ICAR matrix. Guidance only; pH stays national.",
                "source": "APY crop area 1997-2015 (MIT-licensed GitHub mirror of DES data), climate: NASA POWER district normals",
                "years": [YEARS.start, YEARS.stop - 1], "min_districts": MIN_DISTRICTS, "shrink_k": SHRINK_K}, "states": {}}
for si, crops in final.items():
    app["states"][plain(PLACES["states"][si])] = {k: {"temperature": v["temperature"], "rainfall": v["rainfall"], "n": v["n"]} for k, v in sorted(crops.items())}
OUT_MATRIX.write_text(json.dumps(app, separators=(",", ":")))
cov = sum(len(v) for v in app["states"].values())
print(f"wrote {OUT_MATRIX.name}: {len(app['states'])} states, {cov} state-crop envelopes, {OUT_MATRIX.stat().st_size // 1024} KB")
