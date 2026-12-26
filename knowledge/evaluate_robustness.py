"""Robustness fixes listed in the paper plan: (1) a random-forest baseline, (2) SPATIALLY BLOCKED cross-validation (neighbouring districts held out together),
(3) the within-state one-crop test with the random forest.  Run: python3 knowledge/evaluate_robustness.py -> knowledge/evaluation_robustness.json

Spatial blocks: inside each state, districts are clustered by latitude/longitude (k-means, up to 5 clusters) and each cluster becomes one test fold, so a
held-out district never has its close neighbours in the training set. This answers the worry that held-out districts inside a state are too easy.
"""
import collections, json, warnings
import numpy as np
from scipy.stats import spearmanr
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from harness import C, PL, boot, read_apy, make_dc, nat_season, fit_matrices, design
warnings.filterwarnings("ignore")
OUT = C.ROOT / "knowledge/evaluation_robustness.json"
agg, tot, prod = read_apy(C.YEARS)
dc = make_dc(agg, tot)
districts = sorted({d for (d, _k) in dc})


def spatial_folds(ds, k=5, seed=0):
    f, rng = {}, np.random.default_rng(seed)
    for si in sorted({PL["districts"][d][1] for d in ds}):
        members = [d for d in ds if PL["districts"][d][1] == si]
        kk = min(k, max(len(members) // 3, 1))
        if kk == 1:
            for j, d in enumerate(members):
                f[d] = int(rng.integers(0, k))
            continue
        xy = np.array([[PL["districts"][d][2], PL["districts"][d][3]] for d in members])
        lab = KMeans(n_clusters=kk, n_init=10, random_state=seed).fit_predict(xy)
        order = rng.permutation(k)
        for d, c in zip(members, lab):
            f[d] = int(order[c % k])
    return f


def fit_models(train, ns, crops, with_state, kind):
    out = {}
    for k in crops:
        if k not in ns:
            continue
        X, y = [], []
        for d in train:
            X.append(design(C.climate(d, C.SEASON_MONTHS[ns[k]]), PL["districts"][d][1] if with_state else None))
            y.append(int(dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE))
        if sum(y) < 8 or len(y) - sum(y) < 3:
            continue
        X = np.array(X)
        if kind == "rf":
            out[k] = (RandomForestClassifier(n_estimators=120, min_samples_leaf=3, random_state=0, n_jobs=1).fit(X, y), None, None)
        else:
            mu, sd = X.mean(0), X.std(0) + 1e-9
            out[k] = (LogisticRegression(C=1.0, max_iter=3000).fit((X - mu) / sd, y), mu, sd)
    return out


def predict(model, x):
    m, mu, sd = model
    if mu is None:
        return float(m.predict_proba(np.array([x]))[0, 1])
    return float(m.predict_proba((np.array([x]) - mu) / sd)[0, 1])


def run(fold_of, label):
    res, collect = collections.defaultdict(dict), []
    nf = max(fold_of.values()) + 1
    for f in range(nf):
        train = {d for d in districts if fold_of[d] != f}
        test = [d for d in districts if fold_of[d] == f]
        if not test:
            continue
        ns = nat_season(dc, train)
        stseason = collections.defaultdict(collections.Counter)
        sa, stot = collections.defaultdict(float), collections.defaultdict(float)
        for (d, k), v in dc.items():
            if d in train:
                si = PL["districts"][d][1]
                stseason[(si, k)][v["season"]] += v["area"]
                sa[(si, k)] += v["area"]
        for d in train:
            stot[PL["districts"][d][1]] += tot[d]
        nat, st = fit_matrices(train, dc)
        crops = list(nat)
        M = {"lr_clim": fit_models(train, ns, crops, False, "lr"), "lr_state": fit_models(train, ns, crops, True, "lr"),
             "rf_clim": fit_models(train, ns, crops, False, "rf"), "rf_state": fit_models(train, ns, crops, True, "rf")}
        elig = [k for k in crops if k in ns and all(k in m for m in M.values())]
        states_with = list(st)
        rng = np.random.default_rng(f)
        for d in test:
            si = PL["districts"][d][1]
            grown = [dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE for k in elig]
            if len(elig) < 4 or not any(grown) or all(grown):
                continue
            cs = {k: C.climate(d, C.SEASON_MONTHS[(max(stseason[(si, k)], key=stseason[(si, k)].get) if stseason[(si, k)] else ns[k])]) for k in elig}
            cn = {k: C.climate(d, C.SEASON_MONTHS[ns[k]]) for k in elig}
            env = lambda k: (st[si][k] if (si in st and k in st[si]) else nat[k])
            sc = {"FAO": [C.score(C.fao_env(k), *cs[k]) for k in elig], "pooled_observed": [C.score(nat[k], *cs[k]) for k in elig],
                  "state_matrix": [C.score(env(k), *cs[k]) for k in elig],
                  "practice_only": [sa.get((si, k), 0.0) / stot[si] if stot[si] > 0 else 0.0 for k in elig],
                  "logistic_climate": [predict(M["lr_clim"][k], design(cn[k])) for k in elig],
                  "logistic_state": [predict(M["lr_state"][k], design(cn[k], si)) for k in elig],
                  "forest_climate": [predict(M["rf_clim"][k], design(cn[k])) for k in elig],
                  "forest_state": [predict(M["rf_state"][k], design(cn[k], si)) for k in elig]}
            others = [s for s in states_with if s != si]
            if others:
                sh = [C.auc([C.score(st[others[int(rng.integers(len(others)))]].get(k, nat[k]), *cs[k]) for k in elig], grown) for _ in range(8)]
                res["shuffled_state"][d] = float(np.mean([x for x in sh if x is not None]))
            for n, s in sc.items():
                a = C.auc(s, grown)
                if a is not None:
                    res[n][d] = a
            for j, k in enumerate(elig):
                collect.append((d, k, grown[j], {n: s[j] for n, s in sc.items()}))
    ds = sorted(set.intersection(*[set(v) for v in res.values()]))
    auc = {m: boot([v[d] for d in ds]) for m, v in res.items()}
    pairs = [("state_matrix", "pooled_observed"), ("state_matrix", "shuffled_state"), ("state_matrix", "FAO"), ("practice_only", "state_matrix"),
             ("logistic_state", "practice_only"), ("forest_state", "practice_only"), ("forest_climate", "logistic_climate"), ("forest_state", "logistic_state")]
    paired = {f"{a} minus {b}": boot([res[a][d] - res[b][d] for d in ds], seed=2) for a, b in pairs}
    # within state, one crop
    cells = collections.defaultdict(list)
    for d, k, g, s in collect:
        cells[(PL["districts"][d][1], k)].append((g, s))
    clim = ["FAO", "pooled_observed", "state_matrix", "logistic_climate", "forest_climate"]
    per = {m: [] for m in clim}
    for rows in cells.values():
        pos = sum(g for g, _ in rows)
        if pos >= 3 and len(rows) - pos >= 3:
            for m in clim:
                per[m].append(C.auc([s[m] for _, s in rows], [g for g, _ in rows]))
    within = {m: boot(v) for m, v in per.items()}
    wpaired = {f"{a} minus {b}": boot(np.array(per[a]) - np.array(per[b]), seed=3) for a, b in [("state_matrix", "pooled_observed"), ("forest_climate", "state_matrix"), ("logistic_climate", "state_matrix"), ("forest_climate", "logistic_climate")]}
    out = {"districts": len(ds), "across_crops_auc": auc, "across_crops_paired": paired, "within_state_one_crop": {"cells": len(per["FAO"]), "auc": within, "paired": wpaired}}
    print(label, {m: v["mean"] for m, v in auc.items()}, flush=True)
    print("  within-state:", {m: v["mean"] for m, v in within.items()}, flush=True)
    return out


rng = np.random.default_rng(0)
random_f = {}
for si in sorted({PL["districts"][d][1] for d in districts}):
    ds = [d for d in districts if PL["districts"][d][1] == si]
    rng.shuffle(ds)
    for j, d in enumerate(ds):
        random_f[d] = j % 5
results = {"random_district_folds": run(random_f, "random folds"), "spatially_blocked_folds": run(spatial_folds(districts), "spatial blocks")}
OUT.write_text(json.dumps(results, indent=1))
print("saved", OUT.name)
