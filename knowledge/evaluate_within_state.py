"""Where do soil and irrigation help? Within one state, for one crop: which districts grow it?  Run: python3 knowledge/evaluate_within_state.py
Practice (the crop's share of the state) is the same for every district of a state, so only climate, soil and irrigation can separate districts.
Per-crop logistic regression (pooled over states, so it can rank districts inside any state); per (state, crop) AUC over held-out districts, then averaged.
Soil: Soil Health Card district medians (CC BY 4.0 per the dataset repo). Irrigation: ICRISAT irrigated share 2010-2016 (CC BY 4.0 per its repo). Not verified at source.
"""
import collections, csv, json, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from harness import C, PL, KEEP, boot, read_apy, make_dc, nat_season, folds
warnings.filterwarnings("ignore")
OUT = C.ROOT / "knowledge/evaluation_within_state.json"


def match_row(state, district):
    si = C.state_idx.get(C.norm(state))
    return None if si is None else C.match_district(si, district)


soil = {}
for r in csv.DictReader(open(KEEP / "shc_district_cc_by/district_allcycles_summary.csv", encoding="utf8")):
    try:
        v = [float(r["pH_median"]), float(r["OC_pct_median"]), float(r["N_kg_ha_median"]) / 100, float(r["P_kg_ha_median"]) / 10, float(r["K_kg_ha_median"]) / 100]
        n = float(r["n_samples"])
    except (ValueError, KeyError):
        continue
    if n >= 30 and 3.5 <= v[0] <= 10 and 0 < v[1] < 5 and 0.2 < v[2] < 8 and 0 < v[3] < 30 and 0.2 < v[4] < 15:
        d = match_row(r["state_name"], r["district_name"])
        if d is not None:
            soil[d] = v
irr_rows = list(csv.DictReader(open(KEEP / "icrisat_dld_cc_by/IrrigatedArea.csv", encoding="utf8")))
apy = {(r["Dist Code"], r["Year"]): r for r in csv.DictReader(open(KEEP / "icrisat_dld_cc_by/AreaProductionYield.csv", encoding="utf8"))}
cols = [c for c in irr_rows[0] if c.endswith("IRRIGATED AREA (1000 ha)")]
num, den = collections.defaultdict(float), collections.defaultdict(float)
for r in irr_rows:
    if not 2010 <= int(r["Year"]) <= 2016 or (r["Dist Code"], r["Year"]) not in apy:
        continue
    d = match_row(r["State Name"], r["Dist Name"])
    if d is None:
        continue
    for c in cols:
        try:
            i, t = float(r[c]), float(apy[(r["Dist Code"], r["Year"])][c.replace("IRRIGATED AREA", "AREA")])
        except (KeyError, ValueError):
            continue
        if i >= 0 and t > 0 and i <= t * 1.05:
            num[d] += min(i, t); den[d] += t
irr = {d: num[d] / den[d] for d in den if den[d] > 5}
print("soil districts:", len(soil), "| irrigation districts:", len(irr))

agg, tot, _ = read_apy(C.YEARS)
dc = make_dc(agg, tot)
districts = sorted({d for (d, _k) in dc})
fold_of = folds(districts)


def feats(d, k, ns, kind):
    tlo, thi, rain = C.climate(d, C.SEASON_MONTHS[ns[k]])
    x = [tlo, thi, rain / 100.0, tlo * tlo / 10, thi * thi / 10, (rain / 100.0) ** 2 / 10]
    if "soil" in kind:
        x += soil[d]
    if "irr" in kind:
        x += [irr[d]]
    return x


def run(subset, variants):
    preds = {v: [] for v in variants}
    for f in range(C.FOLDS):
        train = [d for d in subset if fold_of[d] != f]
        test = [d for d in subset if fold_of[d] == f]
        ns = nat_season(dc, set(train))
        for k in sorted(ns):
            y = [int(dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE) for d in train]
            if sum(y) < 15 or len(y) - sum(y) < 5:
                continue
            for v, kind in variants.items():
                X = np.array([feats(d, k, ns, kind) for d in train]); mu, sd = X.mean(0), X.std(0) + 1e-9
                m = LogisticRegression(C=1.0, max_iter=3000).fit((X - mu) / sd, y)
                p = m.predict_proba((np.array([feats(d, k, ns, kind) for d in test]) - mu) / sd)[:, 1]
                for d, s in zip(test, p):
                    preds[v].append((PL["districts"][d][1], k, d, int(dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE), float(s)))
    cells = collections.defaultdict(lambda: collections.defaultdict(list))
    for v, rows in preds.items():
        for si, k, d, g, s in rows:
            cells[(si, k)][v].append((g, s))
    per = {v: [] for v in variants}
    for key, byv in cells.items():
        ok = all(len(byv[v]) >= 6 and 3 <= sum(g for g, _ in byv[v]) <= len(byv[v]) - 3 for v in variants)
        if ok:
            for v in variants:
                per[v].append(C.auc([s for _, s in byv[v]], [g for g, _ in byv[v]]))
    base = list(variants)[0]
    out = {"state_crop_cells": len(per[base]), "auc": {v: boot(a) for v, a in per.items()},
           "paired_vs_climate": {v: boot(np.array(per[v]) - np.array(per[base]), seed=2) for v in variants if v != base}}
    print(len(per[base]), {v: out["auc"][v]["mean"] for v in variants}, flush=True)
    return out


res = {"note": "per (state, crop) AUC across held-out districts; same cells and districts for every variant"}
res["soil_subset"] = run([d for d in districts if d in soil], {"climate": "", "+soil": "soil"})
res["irrigation_subset"] = run([d for d in districts if d in irr], {"climate": "", "+irrigation": "irr"})
res["soil_and_irrigation_subset"] = run([d for d in districts if d in soil and d in irr], {"climate": "", "+soil": "soil", "+irrigation": "irr", "+soil+irrigation": "soil irr"})
OUT.write_text(json.dumps(res, indent=1))
for k in ("soil_subset", "irrigation_subset", "soil_and_irrigation_subset"):
    print(k, {m: f"{v['mean']:+} [{v['ci95'][0]},{v['ci95'][1]}]" for m, v in res[k]["paired_vs_climate"].items()})
