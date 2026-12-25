"""Shared test harness (data readers, matrix fitting, classifiers, per-district AUC evaluation). Used by evaluate_alternatives.py and evaluate_method.py.

Original docstring of evaluate_alternatives.py: Alternatives that address the weak points of a paper on state-specific crop matrices.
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


