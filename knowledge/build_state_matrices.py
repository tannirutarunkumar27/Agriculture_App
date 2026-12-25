"""Build per-state crop knowledge matrices and run the main held-out-district evaluation. See common.py for the method and README.md for results."""
from common import *
from common import total_area as C_total
import common as _C
SHRINK_K = _C.SHRINK_K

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


# ---- local-practice table: share of each state's cropped land under each crop (what is actually grown, not a model)
state_total = collections.defaultdict(float)
for d, a in C_total.items():
    state_total[PLACES["states"][PLACES["districts"][d][1]]] += a
state_crop = collections.defaultdict(lambda: collections.defaultdict(float))
for (d, k), v in dc.items():
    state_crop[PLACES["states"][PLACES["districts"][d][1]]][k] += v["area"]
practice = {"meta": {"about": "Share (%) of each state's cropped area under each crop, from the same APY records (2001-2014, districts matched to the app). "
                              "Shown as local practice next to the matrices. It says what is grown, not what suits a field."},
            "states": {plain(s): {k: round(100 * a / state_total[s], 2) for k, a in sorted(c.items())} for s, c in state_crop.items() if state_total[s] > 0}}
(ROOT / "lovable-app/src/data/state-practice.json").write_text(json.dumps(practice, separators=(",", ":")))
print("wrote state-practice.json:", len(practice["states"]), "states")
