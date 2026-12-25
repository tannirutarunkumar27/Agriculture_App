"""Method: practice-weighted state envelope (PWSE).  Run: python3 knowledge/evaluate_method.py -> knowledge/evaluation_method.json

Idea. A plain classifier beat the matrices because it also knows how common a crop already is in the state. PWSE keeps two readable parts and combines them:
  fit      = the state envelope score of the district's season climate (0 to 1, the matrix we already have)
  practice = the share of the state's cropped land the crop covers (from the training districts only; for training rows the district itself is left out)
  P(grown) = logistic( a + b * log(practice) + c * log(fit) )     (3 numbers for all crops, so the whole model fits in one line and every part can be read)
Ablations show which part does the work: practice alone, fit alone, PWSE with the pooled envelope instead of the state one.
Rival: per-crop logistic regression on climate and state (many more parameters, not readable as a matrix).
Tests: held-out districts, out-of-time (fit 2001-2008, test 2009-2014), replication on the ICRISAT district database, yield correlation, a worked example.
"""
import collections, csv, json, math, warnings
import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from harness import (C, PL, KEEP, K_MAT, boot, read_apy, make_dc, nat_season, fit_matrices, fit_lr, design, folds)

warnings.filterwarnings("ignore")
OUT = C.ROOT / "knowledge/evaluation_method.json"
EPS_P, EPS_F = 1e-3, 0.02


def practice_tables(train, dc_fit, totals):
    sa, stot = collections.defaultdict(float), collections.defaultdict(float)
    for d in train:
        stot[PL["districts"][d][1]] += totals[d]
    for (d, k), v in dc_fit.items():
        if d in train:
            sa[(PL["districts"][d][1], k)] += v["area"]
    return sa, stot


def evaluate_method(train, test, dc_fit, dc_label, totals, collect=None, want_model=False):
    ns = nat_season(dc_fit, train)
    stseason = collections.defaultdict(collections.Counter)
    for (d, k), v in dc_fit.items():
        if d in train:
            stseason[(PL["districts"][d][1], k)][v["season"]] += v["area"]
    nat, st = fit_matrices(train, dc_fit)
    rival_state = fit_lr(train, dc_fit, ns, list(nat), True)
    rival_pool = fit_lr(train, dc_fit, ns, list(nat), False)
    crops = [k for k in nat if k in ns and k in rival_state and k in rival_pool]
    sa, stot = practice_tables(train, dc_fit, totals)

    def row(d, k, in_train):
        si = PL["districts"][d][1]
        s = max(stseason[(si, k)], key=stseason[(si, k)].get) if stseason[(si, k)] else ns[k]
        cl = C.climate(d, C.SEASON_MONTHS[s])
        env = st[si][k] if (si in st and k in st[si]) else nat[k]
        a, t = sa.get((si, k), 0.0), stot[si]
        if in_train:
            a -= dc_fit.get((d, k), {"area": 0.0})["area"]
            t -= totals[d]
        share = a / t if t > 0 else 0.0
        return share, C.score(env, *cl), C.score(nat[k], *cl), cl

    X, y = [], []
    for d in train:
        for k in crops:
            share, fs, fp, _ = row(d, k, True)
            X.append([math.log(share + EPS_P), math.log(fs + EPS_F), math.log(fp + EPS_F)])
            y.append(int(dc_fit.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE))
    X, y = np.array(X), np.array(y)
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    m_full = LogisticRegression(C=1.0, max_iter=2000).fit(Z[:, [0, 1]], y)
    m_poolenv = LogisticRegression(C=1.0, max_iter=2000).fit(Z[:, [0, 2]], y)
    m_fit_only = LogisticRegression(C=1.0, max_iter=2000).fit(Z[:, [1]], y)

    res = collections.defaultdict(dict)
    for d in test:
        si = PL["districts"][d][1]
        grown = [dc_label.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE for k in crops]
        if len(crops) < 4 or not any(grown) or all(grown):
            continue
        feats = [row(d, k, False) for k in crops]
        F = np.array([[math.log(f[0] + EPS_P), math.log(f[1] + EPS_F), math.log(f[2] + EPS_F)] for f in feats])
        Zt = (F - mu) / sd
        cn = {k: C.climate(d, C.SEASON_MONTHS[ns[k]]) for k in crops}
        sc = {
            "FAO": [C.score(C.fao_env(k), *feats[j][3]) for j, k in enumerate(crops)],
            "pooled_observed": [f[2] for f in feats],
            "state_matrix (fit only)": [f[1] for f in feats],
            "practice_only": [f[0] for f in feats],
            "PWSE (practice + state envelope)": m_full.decision_function(Zt[:, [0, 1]]).tolist(),
            "PWSE with pooled envelope": m_poolenv.decision_function(Zt[:, [0, 2]]).tolist(),
            "logistic_pooled (rival)": [float(rival_pool[k][0].predict_proba((np.array([design(cn[k])]) - rival_pool[k][1]) / rival_pool[k][2])[0, 1]) for k in crops],
            "logistic_state_aware (rival)": [float(rival_state[k][0].predict_proba((np.array([design(cn[k], si)]) - rival_state[k][1]) / rival_state[k][2])[0, 1]) for k in crops],
        }
        for name, s in sc.items():
            a = C.auc(s, grown)
            if a is not None:
                res[name][d] = a
        if collect is not None:
            for j, k in enumerate(crops):
                collect.append((d, k, grown[j], {n: s[j] for n, s in sc.items()}))
    info = {"coef_practice_fit": [round(float(v), 3) for v in m_full.coef_[0]], "intercept": round(float(m_full.intercept_[0]), 3), "feature_means": [round(float(v), 3) for v in mu[:2]], "feature_sd": [round(float(v), 3) for v in sd[:2]]}
    return (res, info) if want_model else res


PAIRS = [("PWSE (practice + state envelope)", "state_matrix (fit only)"), ("PWSE (practice + state envelope)", "practice_only"), ("PWSE (practice + state envelope)", "PWSE with pooled envelope"),
         ("PWSE (practice + state envelope)", "pooled_observed"), ("logistic_state_aware (rival)", "PWSE (practice + state envelope)"), ("practice_only", "state_matrix (fit only)")]


def summarise(per):
    ds = sorted(set.intersection(*[set(v) for v in per.values()]))
    return ({m: boot([v[d] for d in ds]) for m, v in per.items()},
            {f"{a} minus {b}": boot([per[a][d] - per[b][d] for d in ds], seed=2) for a, b in PAIRS if a in per and b in per}, len(ds))


results = {"settings": {"K": K_MAT, "eps_practice": EPS_P, "eps_fit": EPS_F, "model": "P(grown)=logistic(a + b*log(practice) + c*log(fit)); 3 numbers for all crops"}}

# ---- 1. held-out districts inside each state
agg_all, tot_all, prod_all = read_apy(C.YEARS)
dc_all = make_dc(agg_all, tot_all)
districts = sorted({d for (d, _k) in dc_all})
fold_of = folds(districts)
acc, collect, infos = collections.defaultdict(dict), [], []
for f in range(C.FOLDS):
    train = {d for d in districts if fold_of[d] != f}
    test = [d for d in districts if fold_of[d] == f]
    r, info = evaluate_method(train, test, dc_all, dc_all, tot_all, collect=collect, want_model=True)
    infos.append(info)
    for m, dd in r.items():
        acc[m].update(dd)
a, p, n = summarise(acc)
results["1_held_out_districts"] = {"districts": n, "auc": a, "paired": p, "fitted_coefficients_per_fold": infos}
print("1 held-out districts:", {m: v["mean"] for m, v in a.items()}, flush=True)
print("  paired:", {m: v["mean"] for m, v in p.items()}, flush=True)

# ---- 2. out-of-time
agg_a, tot_a, _ = read_apy(range(2001, 2009))
agg_b, tot_b, _ = read_apy(range(2009, 2015))
dc_a, dc_b = make_dc(agg_a, tot_a), make_dc(agg_b, tot_b)
dist_t = sorted({d for (d, _k) in dc_a} & {d for (d, _k) in dc_b})
ft = folds(dist_t)
acc = collections.defaultdict(dict)
for f in range(C.FOLDS):
    train = {d for d in dist_t if ft[d] != f}
    test = [d for d in dist_t if ft[d] == f]
    for m, dd in evaluate_method(train, test, dc_a, dc_b, tot_a).items():
        acc[m].update(dd)
a, p, n = summarise(acc)
results["2_out_of_time_fit_2001_2008_test_2009_2014"] = {"districts": n, "auc": a, "paired": p}
print("2 out-of-time:", {m: v["mean"] for m, v in a.items()}, flush=True)

# ---- 3. replication on ICRISAT
MAP = {"RICE": "rice", "WHEAT": "wheat", "SORGHUM": "sorghum", "PEARL MILLET": "pearlmillet", "MAIZE": "maize", "FINGER MILLET": "fingermillet",
       "CHICKPEA": "chickpea", "PIGEONPEA": "pigeonpeas", "GROUNDNUT": "groundnut", "SESAMUM": "sesame", "CASTOR": "castor", "SUNFLOWER": "sunflower",
       "SOYABEAN": "soybean", "SUGARCANE": "sugarcane", "COTTON": "cotton", "POTATOES": "potato", "ONION": "onion"}
ic_area, ic_tot = collections.defaultdict(float), collections.defaultdict(float)
with open(KEEP / "icrisat_dld_cc_by/AreaProductionYield.csv", encoding="utf8") as f:
    for r in csv.DictReader(f):
        if int(r["Year"]) not in C.YEARS:
            continue
        st = C.state_idx.get(C.norm(r["State Name"]))
        d = C.match_district(st, r["Dist Name"]) if st is not None else None
        if d is None:
            continue
        for col, k in MAP.items():
            try:
                x = float(r[f"{col} AREA (1000 ha)"])
            except (KeyError, ValueError):
                continue
            if x > 0:
                ic_area[(d, k)] += x
                ic_tot[d] += x
ns_apy = nat_season(dc_all, set(districts))
dc_ic = {}
for (d, k), x in ic_area.items():
    s = ns_apy.get(k, "kharif")
    v = {"season": s, "area": x * 1000, "share": x / ic_tot[d]}
    v["tlo"], v["thi"], v["rain"] = C.climate(d, C.SEASON_MONTHS[s])
    dc_ic[(d, k)] = v
tot_ic = {d: t * 1000 for d, t in ic_tot.items()}
dist_ic = sorted({d for (d, _k) in dc_ic})
fi = folds(dist_ic)
acc = collections.defaultdict(dict)
for f in range(C.FOLDS):
    train = {d for d in dist_ic if fi[d] != f}
    test = [d for d in dist_ic if fi[d] == f]
    for m, dd in evaluate_method(train, test, dc_ic, dc_ic, tot_ic).items():
        acc[m].update(dd)
a, p, n = summarise(acc)
results["3_replication_ICRISAT"] = {"districts": n, "auc": a, "paired": p}
print("3 ICRISAT:", {m: v["mean"] for m, v in a.items()}, flush=True)

# ---- 4. yield correlation among districts that grow the crop (run 1 predictions)
yld = {key: pr / ar for key, (pr, ar) in prod_all.items() if ar > 0}
by = collections.defaultdict(list)
for d, k, grown, sc in collect:
    if grown and (d, k) in yld:
        by[k].append((yld[(d, k)], sc))
methods = list(collect[0][3])
vals = {m: [] for m in methods}
for k, rows in by.items():
    if len(rows) < 30:
        continue
    for m in methods:
        s = [r[1][m] for r in rows]
        vals[m].append(float(spearmanr(s, [r[0] for r in rows])[0]) if len(set(s)) > 1 else 0.0)
results["4_yield_spearman_among_growing_districts"] = {"crops": len(vals[methods[0]]), "mean": {m: round(float(np.mean(v)), 3) for m, v in vals.items()}}
print("4 yield:", results["4_yield_spearman_among_growing_districts"]["mean"], flush=True)

# ---- 4b. the test that practice cannot answer: for ONE crop in ONE state, does the score tell which districts grow it?
# (practice is the same for every district of a state, so it ties at 0.5 by construction; only climate can separate districts)
cells = collections.defaultdict(list)
for d, k, grown, sc in collect:
    cells[(PL["districts"][d][1], k)].append((grown, sc))
per_method = {m: [] for m in methods}
n_cells = 0
for key, rows in cells.items():
    pos = sum(1 for g, _ in rows if g)
    if pos < 3 or len(rows) - pos < 3:
        continue
    n_cells += 1
    for m in methods:
        per_method[m].append(C.auc([sc[m] for _, sc in rows], [g for g, _ in rows]))
within = {m: boot(v) for m, v in per_method.items()}
paired_w = {f"{a} minus {b}": boot(np.array(per_method[a]) - np.array(per_method[b]), seed=3)
            for a, b in [("state_matrix (fit only)", "pooled_observed"), ("state_matrix (fit only)", "FAO"), ("pooled_observed", "FAO"),
                         ("logistic_pooled (rival)", "state_matrix (fit only)"), ("PWSE (practice + state envelope)", "practice_only")]}
results["4b_within_state_one_crop_which_districts_grow_it"] = {"state_crop_cells": n_cells, "auc": within, "paired": paired_w,
    "note": "Per (state, crop) AUC across held-out districts, then averaged over cells with at least 3 growing and 3 non-growing districts. Practice ties at 0.5 by construction."}
print("4b within-state, one crop:", {m: v["mean"] for m, v in within.items()}, "cells", n_cells, flush=True)
print("   paired:", {m: f"{v['mean']:+} [{v['ci95'][0]},{v['ci95'][1]}]" for m, v in paired_w.items()}, flush=True)

# ---- 5. worked example: why does the model rank crops this way for one district (fit on all data)
train_all = set(districts)
ns = nat_season(dc_all, train_all)
nat, st = fit_matrices(train_all, dc_all)
sa, stot = practice_tables(train_all, dc_all, tot_all)
chennai = next(i for i, d in enumerate(PL["districts"]) if d[0] == "Chennai" and C.plain(PL["states"][d[1]]) == "Tamil Nadu")
si = PL["districts"][chennai][1]
rows = []
for k in sorted(nat):
    if k not in ns:
        continue
    cl = C.climate(chennai, C.SEASON_MONTHS[ns[k]])
    env = st[si][k] if (si in st and k in st[si]) else nat[k]
    rows.append({"crop": k, "share_of_state_cropland_pct": round(100 * sa.get((si, k), 0) / stot[si], 2), "climate_fit_state_envelope": round(C.score(env, *cl), 2), "climate_fit_FAO": round(C.score(C.fao_env(k), *cl), 2)})
results["5_example_Chennai_Tamil_Nadu"] = sorted(rows, key=lambda r: -r["share_of_state_cropland_pct"])[:12]
OUT.write_text(json.dumps(results, indent=1))
print("saved", OUT.name)
