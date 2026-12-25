"""Alternatives that address the weak points of a paper on state-specific crop matrices.
Run: python3 knowledge/evaluate_alternatives.py  ->  knowledge/evaluation_alternatives.json

Weak point                                   -> alternative tested here
 1. a classifier beats the matrices           -> A. data efficiency: how do they compare when little data is available?
 2. 'grown' is not 'suited' (circular)        -> D. an independent outcome: does the score track district YIELD among districts that grow the crop?
 3. spatial optimism (neighbouring districts) -> B. leave-one-STATE-out with a regional (neighbour-state) prior
 4. no out-of-time test                       -> C. fit on 2001-2008, test on 2009-2014
 5. licence risk of the crop-area mirror      -> E. replicate on the ICRISAT district database (CC BY 4.0 per its repo)
Every comparison uses the same test districts for every method. State matrix = state envelope where >= 5 districts grow the crop, else the pooled one.
"""
import collections, csv, json, os, warnings
import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
import common as C

warnings.filterwarnings("ignore")
PL = C.PLACES
NST = len(PL["states"])
KEEP = C.Path(os.environ.get("EXTRA_DATA", "/tmp/claude-0/s/839114907850/scratchpad/state_data_probe2/keep"))
OUT = C.ROOT / "knowledge/evaluation_alternatives.json"
K_MAT = 20.0
MIN_POS = 8


def boot(a, seed=1):
    a = np.asarray(a, dtype=float)
    r = np.random.default_rng(seed)
    bs = [a[r.integers(0, len(a), len(a))].mean() for _ in range(1500)]
    return {"mean": round(float(a.mean()), 4), "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)], "n": len(a)}


# ------------------------------------------------------------------ data helpers
def read_apy(years):
    """(district, crop, season) -> area, per-district totals, and (district, crop) -> (production, area_with_production)."""
    agg, tot, prod = collections.defaultdict(float), collections.defaultdict(float), collections.defaultdict(lambda: [0.0, 0.0])
    with open(C.APY, encoding="utf8") as f:
        for r in csv.DictReader(f):
            try:
                y, a = int(r["Crop_Year"]), float(r["Area"])
            except ValueError:
                continue
            if y not in years or not a > 0:
                continue
            st = C.norm(r["State_Name"].strip())
            if st not in C.state_idx:
                continue
            d = C.match_district(C.state_idx[st], r["District_Name"].strip())
            if d is None:
                continue
            tot[d] += a
            k = C.LABEL_TO_KEY.get(r["Crop"].strip().lower())
            s = r["Season"].strip().lower()
            if k and s in C.SEASON_MONTHS:
                agg[(d, k, s)] += a
            if k:
                try:
                    p = float(r["Production"])
                    prod[(d, k)][0] += p
                    prod[(d, k)][1] += a
                except ValueError:
                    pass
    return agg, tot, prod


def make_dc(agg, tot):
    cell = collections.defaultdict(dict)
    for (d, k, s), a in agg.items():
        cell[(d, k)][s] = a
    dc = {}
    for (d, k), ss in cell.items():
        s = max(ss, key=ss.get)
        v = {"season": s, "area": sum(ss.values()), "share": sum(ss.values()) / tot[d]}
        v["tlo"], v["thi"], v["rain"] = C.climate(d, C.SEASON_MONTHS[s])
        dc[(d, k)] = v
    return dc


def nat_season(dc, train):
    cnt = collections.defaultdict(collections.Counter)
    for (d, k), v in dc.items():
        if d in train:
            cnt[k][v["season"]] += v["area"]
    return {k: max(c, key=c.get) for k, c in cnt.items()}


def design(feat, si=None):
    tlo, thi, rain = feat
    x = [tlo, thi, rain / 100.0, tlo * tlo / 10, thi * thi / 10, (rain / 100.0) ** 2 / 10]
    if si is not None:
        x += [1.0 if j == si else 0.0 for j in range(NST)]
    return x


def fit_matrices(train, dc_fit, K=K_MAT):
    saved_dc, saved_k = C.dc, C.SHRINK_K
    C.dc, C.SHRINK_K = dc_fit, K
    try:
        nat = C.build(train, "all")["ALL"]
        st = C.build(train, "state", nat)
    finally:
        C.dc, C.SHRINK_K = saved_dc, saved_k
    return nat, st


def fit_lr(train, dc_fit, ns, crops, with_state):
    models = {}
    for k in crops:
        if k not in ns:
            continue
        X, y = [], []
        for d in train:
            X.append(design(C.climate(d, C.SEASON_MONTHS[ns[k]]), PL["districts"][d][1] if with_state else None))
            y.append(int(dc_fit.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE))
        if sum(y) >= MIN_POS and len(y) - sum(y) >= 3:
            X = np.array(X)
            mu, sd = X.mean(0), X.std(0) + 1e-9
            models[k] = (LogisticRegression(C=1.0, max_iter=3000).fit((X - mu) / sd, y), mu, sd)
    return models


def evaluate(train, test, dc_fit, dc_label, collect=None, shuffles=10, seed=0):
    """Per-district AUC for each method. Returns {method: {district: auc}}."""
    ns = nat_season(dc_fit, train)
    stseason = collections.defaultdict(collections.Counter)
    for (d, k), v in dc_fit.items():
        if d in train:
            stseason[(PL["districts"][d][1], k)][v["season"]] += v["area"]
    nat, st = fit_matrices(train, dc_fit)
    m_pool = fit_lr(train, dc_fit, ns, list(nat), False)
    m_state = fit_lr(train, dc_fit, ns, list(nat), True)
    crops = [k for k in nat if k in m_pool and k in m_state]
    states_with = list(st)
    rng = np.random.default_rng(seed)
    res = collections.defaultdict(dict)
    for d in test:
        si = PL["districts"][d][1]
        if len(crops) < 4:
            continue
        grown = [dc_label.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE for k in crops]
        if not any(grown) or all(grown):
            continue
        cn = {k: C.climate(d, C.SEASON_MONTHS[ns[k]]) for k in crops}
        cs = {k: C.climate(d, C.SEASON_MONTHS[(max(stseason[(si, k)], key=stseason[(si, k)].get) if stseason[(si, k)] else ns[k])]) for k in crops}
        env_state = lambda k, src: (src[si][k] if (si in src and k in src[si]) else nat[k])
        sc = {
            "FAO": [C.score(C.fao_env(k), *cs[k]) for k in crops],
            "pooled_observed": [C.score(nat[k], *cs[k]) for k in crops],
            "state_matrix": [C.score(env_state(k, st), *cs[k]) for k in crops],
        }
        sc["logistic_pooled"] = [float(m_pool[k][0].predict_proba((np.array([design(cn[k])]) - m_pool[k][1]) / m_pool[k][2])[0, 1]) for k in crops]
        sc["logistic_state_aware"] = [float(m_state[k][0].predict_proba((np.array([design(cn[k], si)]) - m_state[k][1]) / m_state[k][2])[0, 1]) for k in crops]
        others = [s for s in states_with if s != si]
        if others:
            sh = []
            for _ in range(shuffles):
                o = st[others[int(rng.integers(len(others)))]]
                sh.append(C.auc([C.score(o.get(k, nat[k]), *cs[k]) for k in crops], grown))
            res["shuffled_state"][d] = float(np.mean([x for x in sh if x is not None]))
        for name, s in sc.items():
            a = C.auc(s, grown)
            if a is not None:
                res[name][d] = a
        if collect is not None:
            for j, k in enumerate(crops):
                collect.append((d, k, grown[j], {n: s[j] for n, s in sc.items()}))
    return res


def folds(districts, seed=0):
    rng = np.random.default_rng(seed)
    f = {}
    for si in sorted({PL["districts"][d][1] for d in districts}):
        ds = [d for d in districts if PL["districts"][d][1] == si]
        rng.shuffle(ds)
        for j, d in enumerate(ds):
            f[d] = j % C.FOLDS
    return f


PAIRS = [("state_matrix", "pooled_observed"), ("state_matrix", "shuffled_state"), ("state_matrix", "FAO"), ("pooled_observed", "FAO"),
         ("logistic_state_aware", "state_matrix"), ("regional_prior_neighbour_states", "pooled_observed_other_states"),
         ("regional_prior_neighbour_states", "FAO"), ("pooled_observed_other_states", "FAO"), ("logistic_other_states", "pooled_observed_other_states")]
PAIRED = {}


def summarise(per_method):
    common = set.intersection(*[set(v) for v in per_method.values()])
    ds = sorted(common)
    out = {m: boot([v[d] for d in ds]) for m, v in per_method.items()}
    PAIRED["last"] = {f"{a} minus {b}": boot([per_method[a][d] - per_method[b][d] for d in ds], seed=2) for a, b in PAIRS if a in per_method and b in per_method}
    return out, len(common)


results = {"settings": {"K": K_MAT, "min_positives_for_classifier": MIN_POS, "present_share": C.PRESENT_SHARE}}
agg_all, tot_all, prod_all = read_apy(C.YEARS)
dc_all = make_dc(agg_all, tot_all)
districts = sorted(tot_all)
districts = sorted({d for (d, _k) in dc_all})
fold_of = folds(districts)

# ------------------------------------------------------------------ A. data efficiency
A = {}
collect_full = []
for frac in (0.05, 0.1, 0.25, 0.5, 1.0):
    reps = 1 if frac == 1.0 else 3
    acc = collections.defaultdict(lambda: collections.defaultdict(list))
    for rep in range(reps):
        rng = np.random.default_rng(100 + rep)
        for f in range(C.FOLDS):
            train_all = [d for d in districts if fold_of[d] != f]
            test = [d for d in districts if fold_of[d] == f]
            train = set(rng.choice(train_all, max(int(round(frac * len(train_all))), 8), replace=False).tolist()) if frac < 1 else set(train_all)
            r = evaluate(train, test, dc_all, dc_all, collect=collect_full if frac == 1.0 else None, seed=rep)
            for m, dd in r.items():
                for d, a in dd.items():
                    acc[m][d].append(a)
    per = {m: {d: float(np.mean(v)) for d, v in dd.items()} for m, dd in acc.items()}
    s, n = summarise(per)
    A[str(frac)] = {"districts": n, "auc": s, "paired": dict(PAIRED["last"])}
    print("A frac", frac, {m: v["mean"] for m, v in s.items()}, flush=True)
results["A_data_efficiency_training_fraction"] = A

# ------------------------------------------------------------------ D. yield as an independent outcome (uses the full-data run of A)
yld = {key: p / a for key, (p, a) in prod_all.items() if a > 0}
by_crop = collections.defaultdict(list)
for d, k, grown, sc in collect_full:
    if grown and (d, k) in yld:
        by_crop[k].append((yld[(d, k)], sc))
D = {"per_crop_spearman_score_vs_yield": {}}
methods = ["FAO", "pooled_observed", "state_matrix", "logistic_pooled", "logistic_state_aware"]
vals = {m: [] for m in methods}
for k, rows in by_crop.items():
    if len(rows) < 30:
        continue
    y = [r[0] for r in rows]
    row = {}
    for m in methods:
        s = [r[1][m] for r in rows]
        rho = spearmanr(s, y)[0] if len(set(s)) > 1 else 0.0
        row[m] = round(float(rho), 3)
        vals[m].append(float(rho))
    D["per_crop_spearman_score_vs_yield"][k] = row | {"districts": len(rows)}
D["mean_over_crops"] = {m: round(float(np.mean(v)), 3) for m, v in vals.items()}
D["crops"] = len(vals["FAO"])
D["crops_where_state_matrix_beats_FAO"] = int(sum(a > b for a, b in zip(vals["state_matrix"], vals["FAO"])))
D["note"] = "Spearman between suitability score and district yield (production/area) among held-out districts that grow the crop. Yield is only partly independent of 'grown': yield also reflects irrigation, inputs and management."
results["D_yield_validation"] = D
print("D yield:", D["mean_over_crops"], "beats FAO in", D["crops_where_state_matrix_beats_FAO"], "of", D["crops"], flush=True)

# ------------------------------------------------------------------ C. out-of-time
agg_a, tot_a, _ = read_apy(range(2001, 2009))
agg_b, tot_b, _ = read_apy(range(2009, 2015))
dc_a, dc_b = make_dc(agg_a, tot_a), make_dc(agg_b, tot_b)
dist_t = sorted({d for (d, _k) in dc_a} & {d for (d, _k) in dc_b})
ft = folds(dist_t)
acc = collections.defaultdict(dict)
for f in range(C.FOLDS):
    train = {d for d in dist_t if ft[d] != f}
    test = [d for d in dist_t if ft[d] == f]
    r = evaluate(train, test, dc_a, dc_b)
    for m, dd in r.items():
        acc[m].update(dd)
s, n = summarise(acc)
results["C_out_of_time_fit_2001_2008_test_2009_2014"] = {"districts": n, "auc": s, "paired": dict(PAIRED["last"])}
print("C out-of-time:", {m: v["mean"] for m, v in s.items()}, flush=True)

# ------------------------------------------------------------------ B. leave-one-state-out with a regional prior
REGION = {}
for r, names in {"North": ["Jammu and Kashmir", "Himachal Pradesh", "Punjab", "Haryana", "Uttarakhand", "Delhi", "Chandigarh", "Ladakh"],
                 "Central": ["Uttar Pradesh", "Madhya Pradesh", "Chhattisgarh"], "East": ["Bihar", "Jharkhand", "West Bengal", "Odisha"],
                 "Northeast": ["Assam", "Arunachal Pradesh", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Tripura", "Sikkim"],
                 "West": ["Rajasthan", "Gujarat", "Maharashtra", "Goa"], "South": ["Andhra Pradesh", "Telangana", "Karnataka", "Kerala", "Tamil Nadu", "Puducherry"]}.items():
    for n_ in names:
        REGION[n_] = r
reg_of = lambda d: REGION.get(C.plain(PL["states"][PL["districts"][d][1]]))
accB = collections.defaultdict(dict)
for si in sorted({PL["districts"][d][1] for d in districts}):
    test = [d for d in districts if PL["districts"][d][1] == si]
    if len(test) < 5:
        continue
    train = {d for d in districts if PL["districts"][d][1] != si}
    ns = nat_season(dc_all, train)
    nat, _ = fit_matrices(train, dc_all)
    R = reg_of(test[0])
    same_region = {d for d in train if reg_of(d) == R}
    saved = C.dc
    C.dc = dc_all
    reg = C.build(same_region, "all")["ALL"]
    C.dc = saved
    reg_env = {}
    for k, e in reg.items():
        if k in nat:
            w = e["n"] / (e["n"] + K_MAT)
            reg_env[k] = {f: [round(float(x), 2) for x in np.sort(w * np.array(e[f]) + (1 - w) * np.array(nat[k][f]))] for f in ("temperature", "rainfall")}
    models = fit_lr(train, dc_all, ns, list(nat), False)
    crops = [k for k in nat if k in models and k in ns]
    for d in test:
        grown = [dc_all.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE for k in crops]
        if len(crops) < 4 or not any(grown) or all(grown):
            continue
        cl = {k: C.climate(d, C.SEASON_MONTHS[ns[k]]) for k in crops}
        sc = {"FAO": [C.score(C.fao_env(k), *cl[k]) for k in crops],
              "pooled_observed_other_states": [C.score(nat[k], *cl[k]) for k in crops],
              "regional_prior_neighbour_states": [C.score(reg_env.get(k, nat[k]), *cl[k]) for k in crops],
              "logistic_other_states": [float(models[k][0].predict_proba((np.array([design(cl[k])]) - models[k][1]) / models[k][2])[0, 1]) for k in crops]}
        for name, s in sc.items():
            a = C.auc(s, grown)
            if a is not None:
                accB[name][d] = a
s, n = summarise(accB)
results["B_leave_one_state_out"] = {"districts": n, "auc": s, "paired": dict(PAIRED["last"])}
print("B leave-one-state-out:", {m: v["mean"] for m, v in s.items()}, flush=True)

# ------------------------------------------------------------------ E. replication on ICRISAT (openly licensed per its repo)
MAP = {"RICE": "rice", "WHEAT": "wheat", "SORGHUM": "sorghum", "PEARL MILLET": "pearlmillet", "MAIZE": "maize", "FINGER MILLET": "fingermillet",
       "CHICKPEA": "chickpea", "PIGEONPEA": "pigeonpeas", "GROUNDNUT": "groundnut", "SESAMUM": "sesame", "CASTOR": "castor", "SUNFLOWER": "sunflower",
       "SOYABEAN": "soybean", "SUGARCANE": "sugarcane", "COTTON": "cotton", "POTATOES": "potato", "ONION": "onion"}
ic_area, ic_tot = collections.defaultdict(float), collections.defaultdict(float)
with open(KEEP / "icrisat_dld_cc_by/AreaProductionYield.csv", encoding="utf8") as f:
    for r in csv.DictReader(f):
        y = int(r["Year"])
        if y not in C.YEARS:
            continue
        st = C.state_idx.get(C.norm(r["State Name"]))
        d = C.match_district(st, r["Dist Name"]) if st is not None else None
        if d is None:
            continue
        for col, k in MAP.items():
            try:
                a = float(r[f"{col} AREA (1000 ha)"])
            except (KeyError, ValueError):
                continue
            if a > 0:
                ic_area[(d, k)] += a
                ic_tot[d] += a
ns_apy = nat_season(dc_all, set(districts))
dc_ic = {}
for (d, k), a in ic_area.items():
    s = ns_apy.get(k, "kharif")
    v = {"season": s, "area": a * 1000, "share": a / ic_tot[d]}
    v["tlo"], v["thi"], v["rain"] = C.climate(d, C.SEASON_MONTHS[s])
    dc_ic[(d, k)] = v
dist_ic = sorted({d for (d, _k) in dc_ic})
fi = folds(dist_ic)
accE = collections.defaultdict(dict)
for f in range(C.FOLDS):
    train = {d for d in dist_ic if fi[d] != f}
    test = [d for d in dist_ic if fi[d] == f]
    r = evaluate(train, test, dc_ic, dc_ic)
    for m, dd in r.items():
        accE[m].update(dd)
s, n = summarise(accE)
results["E_replication_on_ICRISAT_district_database"] = {"districts": n, "crops_mapped": len(set(MAP.values())), "auc": s, "paired": dict(PAIRED["last"])}
print("E ICRISAT:", {m: v["mean"] for m, v in s.items()}, "districts", n, flush=True)

OUT.write_text(json.dumps(results, indent=1))
print("saved", OUT.name)
