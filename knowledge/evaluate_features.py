"""Which extra information actually helps? Run: python3 knowledge/evaluate_features.py -> knowledge/evaluation_features.json

Same protocol as evaluate_extended.py (held-out districts inside each state, AUC of 'grown vs not grown' across crops within a district),
but every comparison is run on EXACTLY the same districts, so differences are paired.
  Classifier variants (per-crop logistic regression): climate | + state | + soil | + soil + state | + irrigation | + matrix scores
  Matrix variants: area-weighted vs yield-weighted envelopes.
Soil: Soil Health Card district medians (CC BY 4.0 per the dataset repo). Irrigation: ICRISAT district database (CC BY 4.0 per the repo),
a district-level irrigated share over the crops present in both tables, 2010-2016.  Neither is verified against the original source.
"""
import collections, csv, json, os, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import common as C

warnings.filterwarnings("ignore")
KEEP = C.Path(os.environ.get("EXTRA_DATA", "/tmp/claude-0/s/839114907850/scratchpad/state_data_probe2/keep"))
OUT = C.ROOT / "knowledge/evaluation_features.json"
PL = C.PLACES
NST = len(PL["states"])


def match_row(state, district):
    si = C.state_idx.get(C.norm(state))
    return None if si is None else C.match_district(si, district)


# ---------------- soil (SHC district medians)
soil = {}
with open(KEEP / "shc_district_cc_by/district_allcycles_summary.csv", encoding="utf8") as f:
    for r in csv.DictReader(f):
        try:
            v = dict(pH=float(r["pH_median"]), OC=float(r["OC_pct_median"]), N=float(r["N_kg_ha_median"]), P=float(r["P_kg_ha_median"]), K=float(r["K_kg_ha_median"]))
            n = float(r["n_samples"])
        except (ValueError, KeyError):
            continue
        if n < 30 or not (3.5 <= v["pH"] <= 10 and 0 < v["OC"] < 5 and 20 < v["N"] < 800 and 0 < v["P"] < 300 and 20 < v["K"] < 1500):
            continue          # range filter: the repo itself flags implausible district medians
        d = match_row(r["state_name"], r["district_name"])
        if d is not None:
            soil[d] = [v["pH"], v["OC"], v["N"] / 100, v["P"] / 10, v["K"] / 100]
print("districts with usable soil:", len(soil))

# ---------------- irrigation share (ICRISAT, district level, 2010-2016)
def read(p):
    with open(p, encoding="utf8") as f:
        return list(csv.DictReader(f))

irr_rows = read(KEEP / "icrisat_dld_cc_by/IrrigatedArea.csv")
apy_rows = {(r["Dist Code"], r["Year"]): r for r in read(KEEP / "icrisat_dld_cc_by/AreaProductionYield.csv")}
cols = [c for c in irr_rows[0] if c.endswith("IRRIGATED AREA (1000 ha)")]
num = collections.defaultdict(float)
den = collections.defaultdict(float)
for r in irr_rows:
    if not (2010 <= int(r["Year"]) <= 2016):
        continue
    a = apy_rows.get((r["Dist Code"], r["Year"]))
    if not a:
        continue
    d = match_row(r["State Name"], r["Dist Name"])
    if d is None:
        continue
    for c in cols:
        ac = c.replace("IRRIGATED AREA", "AREA")
        try:
            i, t = float(r[c]), float(a[ac])
        except (KeyError, ValueError):
            continue
        if i >= 0 and t > 0 and i <= t * 1.05:
            num[d] += min(i, t)
            den[d] += t
irr = {d: num[d] / den[d] for d in den if den[d] > 5}
print("districts with irrigation share:", len(irr))

# ---------------- yield per (district, crop) for yield-weighted envelopes
prod = collections.defaultdict(float)
area_p = collections.defaultdict(float)
with open(C.APY, encoding="utf8") as f:
    for r in csv.DictReader(f):
        try:
            y, a, p = int(r["Crop_Year"]), float(r["Area"]), float(r["Production"])
        except ValueError:
            continue
        if y not in C.YEARS or not a > 0 or not p >= 0:
            continue
        st = C.norm(r["State_Name"].strip())
        k = C.LABEL_TO_KEY.get(r["Crop"].strip().lower())
        if st not in C.state_idx or not k:
            continue
        d = C.match_district(C.state_idx[st], r["District_Name"].strip())
        if d is not None:
            prod[(d, k)] += p
            area_p[(d, k)] += a
yld = {key: prod[key] / area_p[key] for key in prod if area_p[key] > 0}
p95 = {}
for k in C.CROSSWALK:
    v = [y for (d, kk), y in yld.items() if kk == k]
    if len(v) >= 20:
        p95[k] = float(np.percentile(v, 95))
dc_yield = {}
for key, v in C.dc.items():
    d, k = key
    w = min(yld[key] / p95[k], 1.0) if (key in yld and k in p95 and p95[k] > 0) else 0.5     # unknown yield -> neutral half weight
    dc_yield[key] = {**v, "area": v["area"] * max(w, 0.05)}
print("yield-weighted cells:", len(dc_yield))

districts = sorted({d for (d, _k) in C.dc})
rng = np.random.default_rng(C.SEED)
fold_of = {}
for si in sorted({PL["districts"][d][1] for d in districts}):
    ds = [d for d in districts if PL["districts"][d][1] == si]
    rng.shuffle(ds)
    for j, d in enumerate(ds):
        fold_of[d] = j % C.FOLDS


def boot(a, seed=1):
    a = np.asarray(a)
    r = np.random.default_rng(seed)
    bs = [a[r.integers(0, len(a), len(a))].mean() for _ in range(2000)]
    return {"mean": round(float(a.mean()), 4), "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]}


def nat_season(train):
    cnt = collections.defaultdict(collections.Counter)
    for (d, k), v in C.dc.items():
        if d in train:
            cnt[k][v["season"]] += v["area"]
    return {k: max(c, key=c.get) for k, c in cnt.items()}


def feats(d, k, ns, kind, extra):
    tlo, thi, rain = C.climate(d, C.SEASON_MONTHS[ns[k]])
    x = [tlo, thi, rain / 100.0, tlo * tlo / 10, thi * thi / 10, (rain / 100.0) ** 2 / 10]
    if "state" in kind:
        si = PL["districts"][d][1]
        x += [1.0 if j == si else 0.0 for j in range(NST)]
    if "soil" in kind:
        x += soil[d]
    if "irr" in kind:
        x += [irr[d]]
    if "matrix" in kind:
        x += extra[d][k]
    return x


def classifier_experiment(subset, variants, name):
    """subset: districts with all needed data. variants: {label: kind-string}. Paired over the same test districts."""
    res = {v: [] for v in variants}
    for f in range(C.FOLDS):
        train = {d for d in subset if fold_of[d] != f}
        test = [d for d in subset if fold_of[d] == f]
        ns = nat_season(set(districts) - {d for d in districts if fold_of[d] == f})
        # matrix scores for the 'matrix' variant, from matrices built WITHOUT the test fold
        nat = C.build(set(districts) - {d for d in districts if fold_of[d] == f}, "all")["ALL"]
        stm = C.build(set(districts) - {d for d in districts if fold_of[d] == f}, "state", nat)
        extra = {}
        for d in subset:
            si = PL["districts"][d][1]
            extra[d] = {}
            for k in nat:
                tl, th, rn = C.climate(d, C.SEASON_MONTHS[ns.get(k, "kharif")])
                s_state = C.score(stm[si][k], tl, th, rn) if (si in stm and k in stm[si]) else C.score(nat[k], tl, th, rn)
                extra[d][k] = [C.score(nat[k], tl, th, rn), s_state]
        models = {v: {} for v in variants}
        crops = []
        for k in nat:
            if k not in ns:
                continue
            y = [int(C.dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE) for d in train]
            if sum(y) < 20 or sum(y) > len(y) - 5:
                continue
            ok = True
            for v, kind in variants.items():
                X = np.array([feats(d, k, ns, kind, extra) for d in train])
                mu, sd = X.mean(0), X.std(0) + 1e-9
                models[v][k] = (LogisticRegression(C=1.0, max_iter=3000).fit((X - mu) / sd, y), mu, sd)
            crops.append(k)
        for d in test:
            si = PL["districts"][d][1]
            elig = [k for k in crops if True]
            if len(elig) < 4:
                continue
            grown = [C.dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE for k in elig]
            row = {}
            for v, kind in variants.items():
                sc = []
                for k in elig:
                    m, mu, sd = models[v][k]
                    sc.append(float(m.predict_proba((np.array([feats(d, k, ns, kind, extra)]) - mu) / sd)[0, 1]))
                row[v] = C.auc(sc, grown)
            if all(a is not None for a in row.values()):
                for v, a in row.items():
                    res[v].append(a)
    out = {"districts": len(res[next(iter(variants))]), "auc": {v: boot(a) for v, a in res.items()}}
    base = list(variants)[0]
    out["paired_vs_" + base] = {v: boot(np.array(res[v]) - np.array(res[base]), seed=2) for v in variants if v != base}
    print(name, out["districts"], {v: out["auc"][v]["mean"] for v in variants}, flush=True)
    return out


results = {"notes": "AUC across crops within each held-out district; logistic regression per crop; same districts for every variant."}
soil_set = [d for d in districts if d in soil]
results["soil_subset"] = classifier_experiment(soil_set, {"climate": "", "+state": "state", "+soil": "soil", "+soil+state": "soil state", "+matrix scores": "matrix", "+state+matrix scores": "state matrix"}, "soil subset")
irr_set = [d for d in districts if d in irr]
results["irrigation_subset"] = classifier_experiment(irr_set, {"climate": "", "+irrigation": "irr", "+state": "state", "+state+irrigation": "state irr"}, "irrigation subset")
both = [d for d in districts if d in irr and d in soil]
results["soil_and_irrigation_subset"] = classifier_experiment(both, {"climate": "", "+soil": "soil", "+irrigation": "irr", "+soil+irrigation": "soil irr"}, "soil+irrigation subset")


# ---------------- matrices: area-weighted vs yield-weighted (state-season scoring, K from the sweep)
def matrix_experiment(K):
    saved, C.SHRINK_K = C.SHRINK_K, K
    res = collections.defaultdict(list)
    for f in range(C.FOLDS):
        train = {d for d in districts if fold_of[d] != f}
        test = [d for d in districts if fold_of[d] == f]
        orig = C.dc
        nat_a = C.build(train, "all")["ALL"]; st_a = C.build(train, "state", nat_a)
        C.dc = dc_yield
        nat_y = C.build(train, "all")["ALL"]; st_y = C.build(train, "state", nat_y)
        C.dc = orig
        ns = nat_season(train)
        stseason = collections.defaultdict(collections.Counter)
        for (d, k), v in C.dc.items():
            if d in train:
                stseason[(PL["districts"][d][1], k)][v["season"]] += v["area"]
        for d in test:
            si = PL["districts"][d][1]
            if si not in st_a or si not in st_y:
                continue
            crops = [k for k in st_a[si] if k in st_y[si] and k in nat_a and k in nat_y]
            if len(crops) < 4:
                continue
            seas = {k: (max(stseason[(si, k)], key=stseason[(si, k)].get) if stseason[(si, k)] else ns.get(k, "kharif")) for k in crops}
            clim = {k: C.climate(d, C.SEASON_MONTHS[seas[k]]) for k in crops}
            grown = [C.dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE for k in crops]
            for name, fn in {"pooled_area": lambda k: nat_a[k], "pooled_yield": lambda k: nat_y[k], "state_area": lambda k: st_a[si][k], "state_yield": lambda k: st_y[si][k]}.items():
                a = C.auc([C.score(fn(k), *clim[k]) for k in crops], grown)
                if a is not None:
                    res[name].append(a)
    C.SHRINK_K = saved
    n = min(len(v) for v in res.values())
    return {"districts": n, "auc": {k: boot(v[:n]) for k, v in res.items()}, "state_yield_minus_state_area": boot(np.array(res["state_yield"][:n]) - np.array(res["state_area"][:n]), seed=3)}


results["matrix_weighting_K20"] = matrix_experiment(20)
print("matrix weighting:", {k: v["mean"] for k, v in results["matrix_weighting_K20"]["auc"].items()}, results["matrix_weighting_K20"]["state_yield_minus_state_area"])
OUT.write_text(json.dumps(results, indent=1))
print("saved", OUT.name)
