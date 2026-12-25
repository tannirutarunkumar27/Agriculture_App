"""Stricter tests of the per-state matrices.  Run: python3 knowledge/evaluate_extended.py   ->  knowledge/evaluation_extended.json

1. Same-state held-out districts (as the main test) but with ONE fixed season per crop for every method, plus a rank metric.
2. Leave-whole-region-out: all districts of a region are removed before anything is fitted. A state matrix cannot exist for an
   unseen state, so this asks whether the pooled observed matrix transfers to places it has never seen.
3. A data-driven rival: a per-crop logistic regression on the same climate numbers (the matrix must beat or at least match it
   to justify itself; its advantage is that a matrix can be read and edited).
4. Shrinkage constant K swept from 0 to infinity (infinity = pooled national matrix), and percentile cut points swept.
All with 95% bootstrap intervals over districts.
"""
import collections, json, warnings
warnings.filterwarnings('ignore')
import numpy as np
from sklearn.linear_model import LogisticRegression
import common as C

OUT = C.ROOT / "knowledge/evaluation_extended.json"
PL = C.PLACES
REGION = {}
for r, names in {
    "North": ["Jammu and Kashmir", "Himachal Pradesh", "Punjab", "Haryana", "Uttarakhand", "Delhi", "Chandigarh", "Ladakh"],
    "Central": ["Uttar Pradesh", "Madhya Pradesh", "Chhattisgarh"],
    "East": ["Bihar", "Jharkhand", "West Bengal", "Odisha"],
    "Northeast": ["Assam", "Arunachal Pradesh", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Tripura", "Sikkim"],
    "West": ["Rajasthan", "Gujarat", "Maharashtra", "Goa"],
    "South": ["Andhra Pradesh", "Telangana", "Karnataka", "Kerala", "Tamil Nadu", "Puducherry"],
}.items():
    for n in names:
        REGION[n] = r


def region_of_district(d):
    return REGION.get(C.plain(PL["states"][PL["districts"][d][1]]))


def boot(a, n=2000, seed=1):
    a = np.asarray(a)
    r = np.random.default_rng(seed)
    bs = [a[r.integers(0, len(a), len(a))].mean() for _ in range(n)]
    return {"mean": round(float(a.mean()), 4), "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]}


def spearman(x, y):
    from scipy.stats import spearmanr
    if len(set(x)) < 2 or len(set(y)) < 2:
        return None
    return float(spearmanr(x, y)[0])


def national_season(train):
    area = collections.defaultdict(lambda: collections.Counter())
    for (d, k), v in C.dc.items():
        if d in train:
            area[k][v["season"]] += v["area"]
    return {k: max(c, key=c.get) for k, c in area.items()}


NSTATES = len(PL["states"])


def design(feat, si=None):
    tlo, thi, rain = feat
    x = [tlo, thi, rain / 100.0, tlo * tlo / 10, thi * thi / 10, (rain / 100.0) ** 2 / 10]
    if si is not None:
        x += [1.0 if j == si else 0.0 for j in range(NSTATES)]
    return x


def fit_classifiers(train, nat_season, crops, with_state=False):
    models = {}
    for k in crops:
        X, y = [], []
        for d in train:
            X.append(design(C.climate(d, C.SEASON_MONTHS[nat_season[k]]), PL["districts"][d][1] if with_state else None))
            y.append(int(C.dc.get((d, k), {"share": 0})["share"] >= C.PRESENT_SHARE))
        if sum(y) >= 20 and sum(y) < len(y) - 5:
            X = np.array(X)
            mu, sd = X.mean(0), X.std(0) + 1e-9
            m = LogisticRegression(C=1.0, max_iter=2000).fit((X - mu) / sd, y)
            models[k] = (m, mu, sd)
    return models


def run(train, test, mats, mode, K_values, region_holdout=False, clf=True, season_mode="national"):
    """mats built from train. Returns {condition: [per-district AUC]} and {condition: [per-district Spearman]}."""
    nat_season = national_season(train)
    out_auc, out_rho = collections.defaultdict(list), collections.defaultdict(list)
    saved_K = C.SHRINK_K
    nat = C.build(train, "all")["ALL"]
    sm = {}
    for K in K_values:
        C.SHRINK_K = K if K != float("inf") else 1e12
        sm[K] = C.build(train, "state", nat)
    C.SHRINK_K = saved_K
    models = fit_classifiers(train, nat_season, list(nat)) if clf else {}
    models_st = fit_classifiers(train, nat_season, list(nat), with_state=True) if (clf and not region_holdout) else {}
    st_season = collections.defaultdict(collections.Counter)
    for (d, k), v in C.dc.items():
        if d in train:
            st_season[(PL["districts"][d][1], k)][v["season"]] += v["area"]
    states_with = list(sm[K_values[0]])
    rng = np.random.default_rng(0)
    for d in test:
        si = PL["districts"][d][1]
        eligible = [k for k in nat if k in nat_season and (region_holdout or (si in sm[K_values[0]] and k in sm[K_values[0]][si]))]
        if clf:
            eligible = [k for k in eligible if k in models and (region_holdout or k in models_st)]
        if len(eligible) < 4:
            continue
        clim_c = {k: C.climate(d, C.SEASON_MONTHS[nat_season[k]]) for k in eligible}      # classifier: national season
        def _season(k):
            if season_mode == "state" and (si, k) in st_season:
                c = st_season[(si, k)]
                return max(c, key=c.get)
            return nat_season[k]
        clim = {k: C.climate(d, C.SEASON_MONTHS[_season(k)]) for k in eligible}            # matrices: per season_mode
        share = [C.dc.get((d, k), {"share": 0})["share"] for k in eligible]
        grown = [s >= C.PRESENT_SHARE for s in share]
        def add(name, scores):
            a = C.auc(scores, grown)
            if a is None:
                return None
            out_auc[name].append(a)
            rho = spearman(scores, share)
            if rho is not None:
                out_rho[name].append(rho)
            return a
        row = {}
        row["national_FAO"] = add("national_FAO", [C.score(C.fao_env(k), *clim[k]) for k in eligible])
        row["national_observed"] = add("national_observed", [C.score(nat[k], *clim[k]) for k in eligible])
        if clf:
            sc = []
            for k in eligible:
                m, mu, sd = models[k]
                sc.append(float(m.predict_proba(((np.array([design(clim_c[k])]) - mu) / sd))[0, 1]))
            row["logistic_regression_pooled"] = add("logistic_regression_pooled", sc)
            if models_st:
                sc2 = []
                for k in eligible:
                    m, mu, sd = models_st[k]
                    sc2.append(float(m.predict_proba(((np.array([design(clim_c[k], si)]) - mu) / sd))[0, 1]))
                row["logistic_regression_state_aware"] = add("logistic_regression_state_aware", sc2)
        if not region_holdout:
            for K in K_values:
                row[f"state_K={K}"] = add(f"state_K={K}", [C.score(sm[K][si][k], *clim[k]) for k in eligible])
            others = [s for s in states_with if s != si]
            sh = []
            for _ in range(20):
                o = sm[10][others[int(rng.integers(len(others)))]]
                a = C.auc([C.score(o.get(k, sm[10][si][k]), *clim[k]) for k in eligible], grown)
                if a is not None:
                    sh.append(a)
            if sh:
                out_auc["shuffled_state"].append(float(np.mean(sh)))
    return out_auc, out_rho


def summarise(d):
    return {k: boot(v) for k, v in d.items()}


results = {"settings": {"fixed_season": "national modal season per crop, same for every method", "present_share": C.PRESENT_SHARE}}
districts = sorted({di for (di, _k) in C.dc})

# ---- 1. same-state held-out districts, 5 folds, K sweep
K_VALUES = [0, 2, 5, 10, 20, 50, float("inf")]
rng = np.random.default_rng(C.SEED)
fold_of = {}
for si in sorted({PL["districts"][d][1] for d in districts}):
    ds = [d for d in districts if PL["districts"][d][1] == si]
    rng.shuffle(ds)
    for j, d in enumerate(ds):
        fold_of[d] = j % C.FOLDS
for smode in ("national", "state"):
    agg_auc, agg_rho = collections.defaultdict(list), collections.defaultdict(list)
    for f in range(C.FOLDS):
        train = {d for d in districts if fold_of[d] != f}
        test = [d for d in districts if fold_of[d] == f]
        a_, r_ = run(train, test, None, "within_state", K_VALUES, season_mode=smode)
        for k, v in a_.items():
            agg_auc[k] += v
        for k, v in r_.items():
            agg_rho[k] += v
    results[f"same_state_heldout_districts__matrices_scored_with_{smode}_season"] = {"auc": summarise(agg_auc), "spearman_with_area_share": summarise(agg_rho), "districts": len(agg_auc["national_FAO"])}
    print(smode, {k: v["mean"] for k, v in summarise(agg_auc).items()}, flush=True)
print("within-state done", flush=True)

# ---- 2. leave-whole-region-out (pooled matrix and classifier only; a state matrix does not exist for an unseen state)
reg_res = {}
all_auc = collections.defaultdict(list)
for R in sorted(set(REGION.values())):
    test = [d for d in districts if region_of_district(d) == R]
    train = {d for d in districts if region_of_district(d) != R}
    a, _ = run(train, test, None, "region", [10], region_holdout=True)
    reg_res[R] = {k: round(float(np.mean(v)), 3) for k, v in a.items() if v} | {"districts": len(a["national_FAO"])}
    for k, v in a.items():
        all_auc[k] += v
results["leave_one_region_out"] = {"per_region": reg_res, "all_districts": summarise(all_auc)}
print("region holdout done", flush=True)

OUT.write_text(json.dumps(results, indent=1))
print("REGION-OUT (AUC):", {k: v["mean"] for k, v in results["leave_one_region_out"]["all_districts"].items()})
