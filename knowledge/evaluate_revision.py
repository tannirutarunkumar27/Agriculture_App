"""Re-analysis that answers the peer-review objections to the three drafts.   Run: python3 knowledge/evaluate_revision.py -> knowledge/evaluation_revision.json

What it adds to evaluate_robustness.py (same districts, same crop eligibility rule, same folds seeds):
  1. state-season vs national-season scoring.  The 'state season' (modal season of the crop in the state's TRAINING districts) carries label-derived information, so
     every method is also scored with ONE national season per crop (no state information at all).
  2. a climate-free 'presence indicator' baseline: share of the state's training districts that record the crop at all.
  3. a stricter shuffled-state placebo: the other state is drawn only among states that have their own envelope for that crop.
  4. temperature scored with the season MEAN (Ecocrop-style) instead of the app's min/max of monthly means.
  5. envelopes fitted only on districts that grow the crop (label-consistent) instead of every district that records any area.
  6. label threshold sensitivity (0.1%, 0.5%, 1%, 2% of district cropped area).
  7. bootstrap that resamples STATES (clusters) instead of districts.
  8. K chosen by nested cross-validation (inner folds inside each training set), not on the evaluation folds.
Everything is fitted on training districts only; test districts only supply their own climate and label.
"""
import collections, json, sys, time, warnings
import numpy as np
from sklearn.cluster import KMeans
from harness import C, PL, read_apy, make_dc, nat_season, fit_matrices
warnings.filterwarnings("ignore")
OUT = C.ROOT / "knowledge/evaluation_revision.json"
KGRID = [0.0, 5.0, 10.0, 20.0, 50.0, 1e9]
t0 = time.time()
log = lambda *a: print(f"[{time.time() - t0:6.0f}s]", *a, flush=True)

agg, tot, prod = read_apy(C.YEARS)
STATE = {d: PL["districts"][d][1] for d in range(len(PL["districts"]))}


def spatial_folds(ds, k=5, seed=0):
    f, rng = {}, np.random.default_rng(seed)
    for si in sorted({STATE[d] for d in ds}):
        members = [d for d in ds if STATE[d] == si]
        kk = min(k, max(len(members) // 3, 1))
        if kk == 1:
            for d in members:
                f[d] = int(rng.integers(0, k))
            continue
        xy = np.array([[PL["districts"][d][2], PL["districts"][d][3]] for d in members])
        lab = KMeans(n_clusters=kk, n_init=10, random_state=seed).fit_predict(xy)
        order = rng.permutation(k)
        for d, c in zip(members, lab):
            f[d] = int(order[c % k])
    return f


def national_blocks(ds, k=5, seed=0):
    """Cross-border spatial blocks: k-means on ALL district centroids, each cluster one test fold (whole regions are held out, states can be split)."""
    xy = np.array([[PL["districts"][d][2], PL["districts"][d][3]] for d in ds])
    lab = KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(xy)
    return {d: int(c) for d, c in zip(ds, lab)}


def random_folds(ds, k=5, seed=0):
    rng, f = np.random.default_rng(seed), {}
    for si in sorted({STATE[d] for d in ds}):
        m = [d for d in ds if STATE[d] == si]
        rng.shuffle(m)
        for j, d in enumerate(m):
            f[d] = j % k
    return f


def boot_d(a, seed=1, n=1500):
    a = np.asarray(a, float)
    r = np.random.default_rng(seed)
    b = [a[r.integers(0, len(a), len(a))].mean() for _ in range(n)]
    return [round(float(a.mean()), 4), round(float(np.percentile(b, 2.5)), 4), round(float(np.percentile(b, 97.5)), 4)]


def boot_s(by_state, seed=1, n=1500):
    """Cluster bootstrap: resample states with replacement; each state contributes all its districts."""
    keys = list(by_state)
    arrs = [np.asarray(by_state[k], float) for k in keys]
    allv = np.concatenate(arrs)
    r = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        pick = r.integers(0, len(keys), len(keys))
        out.append(np.concatenate([arrs[i] for i in pick]).mean())
    return [round(float(allv.mean()), 4), round(float(np.percentile(out, 2.5)), 4), round(float(np.percentile(out, 97.5)), 4)]


def summarise(res, pairs):
    """res: {method: {district: auc}} -> district-bootstrap and state-cluster-bootstrap summaries."""
    ds = sorted(set.intersection(*[set(v) for v in res.values()]))
    by = lambda f: collections.defaultdict(list, {})
    out = {"districts": len(ds), "auc": {}, "paired": {}}
    for m, v in res.items():
        g = collections.defaultdict(list)
        for d in ds:
            g[STATE[d]].append(v[d])
        out["auc"][m] = {"district_ci": boot_d([v[d] for d in ds]), "state_ci": boot_s(g)}
    for a, b in pairs:
        if a in res and b in res:
            g = collections.defaultdict(list)
            for d in ds:
                g[STATE[d]].append(res[a][d] - res[b][d])
            out["paired"][f"{a} minus {b}"] = {"district_ci": boot_d([res[a][d] - res[b][d] for d in ds], seed=2), "state_ci": boot_s(g, seed=2)}
    return out


def fit_one(train, dcf, K):
    nat, st = fit_matrices(train, dcf, K)
    return nat, st


def run(dc_all, dcl, fold_of, K=20.0, fit_grown=False, present=0.005, Kfn=None, within=False, tag=""):
    """dc_all: (district,crop)->row (all records). dcl: same, used for labels. K: shrinkage constant, or Kfn(train)->K for nested selection."""
    C.PRESENT_SHARE = present
    districts = sorted({d for (d, _k) in dc_all})
    res, collect, chosenK, nelig = collections.defaultdict(dict), [], [], []
    nf = max(fold_of.values()) + 1
    for f in range(nf):
        train = {d for d in districts if fold_of[d] != f}
        test = [d for d in districts if fold_of[d] == f]
        if not test:
            continue
        dcf = {k: v for k, v in dc_all.items() if v["share"] >= present} if fit_grown else dc_all
        Kuse = Kfn(train, dcf) if Kfn else K
        chosenK.append(Kuse)
        ns = nat_season(dcf, train)
        stseason, sa, stot, nrec, ntr = collections.defaultdict(collections.Counter), collections.defaultdict(float), collections.defaultdict(float), collections.defaultdict(int), collections.defaultdict(int)
        for (d, k), v in dcf.items():
            if d in train:
                si = STATE[d]
                stseason[(si, k)][v["season"]] += v["area"]
                sa[(si, k)] += v["area"]
                nrec[(si, k)] += 1
        for d in train:
            stot[STATE[d]] += tot[d]
            ntr[STATE[d]] += 1
        nat, st = fit_one(train, dcf, Kuse)
        elig = []
        for k in nat:
            if k not in ns:
                continue
            y = [int(dc_all.get((d, k), {"share": 0})["share"] >= present) for d in train]
            if sum(y) >= 8 and len(y) - sum(y) >= 3:
                elig.append(k)
        nelig.append(len(elig))
        rng = np.random.default_rng(f)
        have = {k: [s for s in st if k in st[s]] for k in elig}
        for d in test:
            si = STATE[d]
            grown = [dcl.get((d, k), {"share": 0})["share"] >= present for k in elig]
            if len(elig) < 4 or not any(grown) or all(grown):
                continue
            cs = {k: C.climate(d, C.SEASON_MONTHS[(max(stseason[(si, k)], key=stseason[(si, k)].get) if stseason[(si, k)] else ns[k])]) for k in elig}
            cn = {k: C.climate(d, C.SEASON_MONTHS[ns[k]]) for k in elig}
            env = lambda k: (st[si][k] if (si in st and k in st[si]) else nat[k])
            sc = {}
            for tag2, cl in (("s", cs), ("n", cn)):
                sc[f"FAO_{tag2}"] = [C.score(C.fao_env(k), *cl[k]) for k in elig]
                sc[f"pooled_{tag2}"] = [C.score(nat[k], *cl[k]) for k in elig]
                sc[f"state_{tag2}"] = [C.score(env(k), *cl[k]) for k in elig]
            sc["practice_only"] = [sa.get((si, k), 0.0) / stot[si] if stot[si] > 0 else 0.0 for k in elig]
            sc["presence_indicator"] = [nrec.get((si, k), 0) / ntr[si] if ntr[si] > 0 else 0.0 for k in elig]
            for tag2, cl in (("s", cs), ("n", cn)):
                sh = []
                for _ in range(8):
                    vals = []
                    for k in elig:
                        pool = [s for s in have[k] if s != si]
                        o = st[pool[int(rng.integers(len(pool)))]][k] if pool else nat[k]
                        vals.append(C.score(o, *cl[k]))
                    sh.append(C.auc(vals, grown))
                sh = [x for x in sh if x is not None]
                if sh:
                    res[f"shuffled_strict_{tag2}"][d] = float(np.mean(sh))
            for n, s in sc.items():
                a = C.auc(s, grown)
                if a is not None:
                    res[n][d] = a
            if within:
                for j, k in enumerate(elig):
                    collect.append((d, k, grown[j], {n: s[j] for n, s in sc.items()}))
    pairs = [("state_s", "pooled_s"), ("state_n", "pooled_n"), ("state_s", "shuffled_strict_s"), ("state_n", "shuffled_strict_n"), ("state_s", "FAO_s"), ("state_n", "FAO_n"), ("pooled_n", "FAO_n"),
             ("presence_indicator", "state_s"), ("practice_only", "state_s"), ("practice_only", "presence_indicator"), ("state_s", "state_n"), ("FAO_s", "FAO_n")]
    out = summarise(res, pairs)
    out["chosen_K"] = chosenK
    out["crops_scored_per_fold"] = nelig
    if within:
        cells = collections.defaultdict(list)
        for d, k, g, s in collect:
            cells[(STATE[d], k)].append((g, s))
        meth = ["FAO_s", "pooled_s", "state_s", "presence_indicator"]
        per = {m: {} for m in meth}
        for key, rows in cells.items():
            pos = sum(g for g, _ in rows)
            if pos >= 3 and len(rows) - pos >= 3:
                for m in meth:
                    a = C.auc([s[m] for _, s in rows], [g for g, _ in rows])
                    if a is not None:
                        per[m][key] = a
        keys = sorted(set.intersection(*[set(v) for v in per.values()]))
        w = {"cells": len(keys), "auc": {}, "paired": {}}
        for m in meth:
            g = collections.defaultdict(list)
            for key in keys:
                g[key[0]].append(per[m][key])
            w["auc"][m] = {"cell_ci": boot_d([per[m][k] for k in keys]), "state_ci": boot_s(g)}
        for a, b in [("state_s", "pooled_s"), ("state_s", "FAO_s"), ("pooled_s", "FAO_s")]:
            g = collections.defaultdict(list)
            for key in keys:
                g[key[0]].append(per[a][key] - per[b][key])
            w["paired"][f"{a} minus {b}"] = {"cell_ci": boot_d([per[a][k] - per[b][k] for k in keys], seed=2), "state_ci": boot_s(g, seed=2)}
        out["within_state_one_crop"] = w
    log(f"done {tag}")
    return out


def nested_K(fold_seed_base=100):
    """Choose K inside each training set by 3-fold inner CV on state_s AUC."""
    def pick(train, dcf):
        tr = sorted(train)
        inner = random_folds(tr, k=3, seed=fold_seed_base)
        best, bestv = 20.0, -1
        for K in (5.0, 20.0, 50.0):
            vals = []
            for g in range(3):
                itrain = {d for d in tr if inner[d] != g}
                itest = [d for d in tr if inner[d] == g]
                nat, st = fit_one(itrain, dcf, K)
                ns = nat_season(dcf, itrain)
                stseason = collections.defaultdict(collections.Counter)
                for (d, k), v in dcf.items():
                    if d in itrain:
                        stseason[(STATE[d], k)][v["season"]] += v["area"]
                elig = [k for k in nat if k in ns]
                for d in itest:
                    si = STATE[d]
                    grown = [dc_base.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE for k in elig]
                    if len(elig) < 4 or not any(grown) or all(grown):
                        continue
                    sc = [C.score((st[si][k] if (si in st and k in st[si]) else nat[k]), *C.climate(d, C.SEASON_MONTHS[(max(stseason[(si, k)], key=stseason[(si, k)].get) if stseason[(si, k)] else ns[k])])) for k in elig]
                    a = C.auc(sc, grown)
                    if a is not None:
                        vals.append(a)
            m = float(np.mean(vals)) if vals else 0.0
            if m > bestv:
                best, bestv = K, m
        return best
    return pick


dc_base = make_dc(agg, tot)
districts = sorted({d for (d, _k) in dc_base})
log("districts with data:", len(districts))
import csv as _csv, os as _os
_md = C.ROOT / "knowledge/data_manifest"; _md.mkdir(exist_ok=True)
with open(_md / "analysed_districts.csv", "w", newline="", encoding="utf8") as _f:
    w = _csv.writer(_f); w.writerow(["district_index", "district", "state", "lat", "lon", "in_analysis"])
    ins = set(districts)
    for i, d in enumerate(PL["districts"]):
        w.writerow([i, d[0], PL["states"][d[1]], d[2], d[3], int(i in ins)])
with open(_md / "unmatched_apy_district_names.csv", "w", newline="", encoding="utf8") as _f:
    w = _csv.writer(_f); w.writerow(["state_in_apy", "district_in_apy"]); [w.writerow(list(u)) for u in sorted(C.unmatched)] if hasattr(C, "unmatched") else None
R = {"settings": {"K": 20, "present_share": 0.005, "folds": 5, "kgrid_nested": [5, 20, 50]}}
rf, sf = random_folds(districts), spatial_folds(districts)
R["random_base"] = run(dc_base, dc_base, rf, within=True, tag="random_base")
R["spatial_base"] = run(dc_base, dc_base, sf, within=True, tag="spatial_base")
R["spatial_national_blocks"] = run(dc_base, dc_base, national_blocks(districts), within=True, tag="national_blocks")
R["fit_on_grown_only_random"] = run(dc_base, dc_base, rf, fit_grown=True, tag="fit_grown")
for p in (0.001, 0.01, 0.02):
    R[f"label_threshold_{p}"] = run(dc_base, dc_base, rf, present=p, tag=f"thr{p}")
R["K_sweep_random"] = {}
for K in KGRID:
    r = run(dc_base, dc_base, rf, K=K, tag=f"K{K}")
    R["K_sweep_random"][str(K)] = {m: r["auc"][m]["district_ci"][0] for m in ("state_s", "state_n", "pooled_s", "pooled_n")}
R["nested_K_random"] = run(dc_base, dc_base, rf, Kfn=nested_K(), tag="nested_K")
# temperature as the season mean (Ecocrop-style) instead of min/max of the monthly means
_orig = C.climate
C.climate = lambda di, months: (lambda t, d: (float(np.mean(t)), float(np.mean(t)), d))([PL["districts"][di][4][m] for m in months], float(sum(PL["districts"][di][5][m] * C.DAYS[m] for m in range(12))))
dc_mean = make_dc(agg, tot)
R["temperature_as_season_mean_random"] = run(dc_mean, dc_mean, rf, tag="temp_mean")
C.climate = _orig
json.dump(R, open(OUT, "w"), indent=1)
log("saved", OUT)
