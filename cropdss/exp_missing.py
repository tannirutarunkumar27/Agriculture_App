"""Paper 3 improvement experiment: model-side missing-value handling x conformal calibration method.

Per repeat: stratified 50/25/25 train / calibration / test split (augmentation happens AFTER the split, on train only).
For every (base model, strategy) pipeline and missingness scenario the same corrupted calibration/test masks are used.

Conformal methods (LAC score, arg-max added to empty sets, alpha fixed):
  clean_cal         calibrated on COMPLETE calibration rows, tested on corrupted rows   (first-pass failure mode)
  marginal_matched  calibrated on equally corrupted calibration rows                    (first-pass fix)
  bucket_matched    Mondrian over missing-count buckets, calibrated on corrupted rows
  cp_mda_exact      pattern-wise calibration from COMPLETE rows masked to each test pattern (my earlier reconstruction)
  cp_mda_nested     sampled-mask superset-selection variant (my own; NOT the published Nested)
  cp_mda_exact_ref  reference-code-faithful Exact: incomplete calibration rows with missing set included in the test pattern
  cp_mda_nested_ref reference-code-faithful Nested: every calibration row masked by union(own mask, test pattern)
Metrics: marginal coverage, mean set size, singleton / empty share, coverage per missing-count bucket, worst bucket
(buckets with >= MIN_BUCKET test rows), top-1 accuracy. Everything is aggregated over repeats with t-intervals.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from . import stats
from .conformal import (
    GroupConditionalConformal,
    SplitConformal,
    evaluate,
    missing_count_bucket,
    missing_fraction_bucket,
)
from .constants import FEATURES
from .exp_conformal import make_mask
from .mask_conformal import cp_mda_exact_ref_sets, cp_mda_exact_sets, cp_mda_nested_ref_sets, cp_mda_nested_sets
from .missing_models import STRATEGIES, MissingPipeline

MIN_BUCKET = 15
MIN_PATTERN = 100          # pooled test rows needed before a missingness PATTERN's coverage is reported
BUCKET_CAP = 4
DEFAULT_SCENARIOS = (("mcar", 0.2), ("mcar", 0.4), ("mnar", 0.4), ("block", 0.4), ("mixed", 0.6))
DEFAULT_EXACT = (("mcar", 0.4), ("mixed", 0.6))


def _bucketer(mode: str):
    """'count': #missing features capped at BUCKET_CAP (suits ~7 features); 'fraction': share of missing features
    in 4 equal bins (+ the complete-row bucket), suits many features. Both give ids 0..BUCKET_CAP."""
    if mode == "count":
        return lambda mask: missing_count_bucket(mask, BUCKET_CAP)
    if mode == "fraction":
        return lambda mask: missing_fraction_bucket(mask, BUCKET_CAP)
    raise ValueError("bucket_mode must be 'count' or 'fraction'")


def _metrics(sets, y, mask, n_classes, acc, bucket):
    m = evaluate(sets, y, n_classes)
    b = bucket(mask)
    cov_b, n_b = {}, {}
    covered = sets[np.arange(len(y)), y]
    for k in range(BUCKET_CAP + 1):
        rows = b == k
        n_b[k] = int(rows.sum())
        cov_b[k] = float(covered[rows].mean()) if rows.sum() >= MIN_BUCKET else float("nan")
    valid = [v for v in cov_b.values() if not np.isnan(v)]
    pats, inv = np.unique(np.asarray(mask, dtype=bool), axis=0, return_inverse=True)
    inv = np.asarray(inv).reshape(-1)
    pattern_counts = {"".join("1" if v else "0" for v in pats[i]): [int(covered[inv == i].sum()), int((inv == i).sum())]
                      for i in range(len(pats))}
    return {"pattern_counts": pattern_counts, "coverage": m["coverage"], "mean_set_size": m["mean_set_size"], "singleton_share": m["singleton_share"],
            "empty_share": m["empty_share"], "accuracy": acc,
            "worst_bucket_coverage": float(min(valid)) if valid else float("nan"),
            "bucket_coverage": cov_b, "bucket_n": n_b}


def _load(csv_path, dataset: str):
    if dataset == "kaggle":
        df = pd.read_csv(csv_path)
        return df[FEATURES].to_numpy(float), LabelEncoder().fit_transform(df["label"]), list(FEATURES)
    from sklearn import datasets as skd
    d = {"digits": skd.load_digits, "wine": skd.load_wine}[dataset]()
    return np.asarray(d.data, dtype=float), np.asarray(d.target), [f"f{i}" for i in range(d.data.shape[1])]


def run(csv_path=None, dataset: str = "kaggle", seed: int = 0, n_repeats: int = 10, alpha: float = 0.1,
        scenarios=DEFAULT_SCENARIOS, strategies=STRATEGIES, bases=("xgb", "rf"), exact_scenarios=DEFAULT_EXACT,
        exact_strategies=("impute_mean", "native_aug"), bucket_mode: str = "count", cal_size: int | None = None,
        nested_aug: int = 20) -> dict:
    warnings.filterwarnings("ignore")
    bucket = _bucketer(bucket_mode)
    X, y, feats = _load(csv_path, dataset)
    n_classes = int(y.max()) + 1
    raw: dict = {}

    def put(base, strat, scen, method, m):
        raw.setdefault(base, {}).setdefault(strat, {}).setdefault(scen, {}).setdefault(method, []).append(m)

    for rep in range(n_repeats):
        s = seed + rep
        Xtr, Xrest, ytr, yrest = train_test_split(X, y, train_size=0.5, stratify=y, random_state=s)
        Xcal, Xte, ycal, yte = train_test_split(Xrest, yrest, train_size=0.5, stratify=yrest, random_state=s)
        rng = np.random.default_rng(20_000 + s)
        if cal_size is not None:                                   # calibration-size ablation: subsample the calibration rows
            idx = np.random.default_rng(30_000 + s).choice(len(ycal), size=min(cal_size, len(ycal)), replace=False)
            Xcal, ycal = Xcal[idx], ycal[idx]
        masks = {(k, r): (make_mask(k, Xcal, r, rng), make_mask(k, Xte, r, rng)) for k, r in scenarios}
        for base in bases:
            for strat in strategies:
                pipe = MissingPipeline(strat, base, seed=s).fit(Xtr, ytr)
                p_cal_clean = pipe.predict_proba(Xcal)
                clean_cp = SplitConformal("lac", ensure_nonempty=True).calibrate(p_cal_clean, ycal)
                for (kind, r), (mcal, mte) in masks.items():
                    scen = f"{kind}_{r}"
                    p_cal, p_te = pipe.predict_proba(Xcal, mcal), pipe.predict_proba(Xte, mte)
                    acc = float((p_te.argmax(1) == yte).mean())
                    put(base, strat, scen, "clean_cal", _metrics(clean_cp.predict_sets(p_te, alpha), yte, mte, n_classes, acc, bucket))
                    marg = SplitConformal("lac", ensure_nonempty=True).calibrate(p_cal, ycal)
                    put(base, strat, scen, "marginal_matched", _metrics(marg.predict_sets(p_te, alpha), yte, mte, n_classes, acc, bucket))
                    aps = SplitConformal("aps_rand", ensure_nonempty=True, seed=s).calibrate(p_cal, ycal)
                    put(base, strat, scen, "marginal_matched_apsrand",
                        _metrics(aps.predict_sets(p_te, alpha), yte, mte, n_classes, acc, bucket))
                    grp = GroupConditionalConformal(ensure_nonempty=True).calibrate(p_cal, ycal, bucket(mcal))
                    put(base, strat, scen, "bucket_matched",
                        _metrics(grp.predict_sets(p_te, bucket(mte), alpha), yte, mte, n_classes, acc, bucket))
                    if strat in exact_strategies and (kind, r) in exact_scenarios:
                        ex = cp_mda_exact_sets(pipe.predict_proba, Xcal, ycal, Xte, mte, alpha)
                        put(base, strat, scen, "cp_mda_exact", _metrics(ex, yte, mte, n_classes, acc, bucket))
                        nest = cp_mda_nested_sets(pipe.predict_proba, Xcal, ycal, Xte, mte, alpha,
                                                  lambda Xc, g, k=kind, rr=r: make_mask(k, Xc, rr, g), n_aug=nested_aug,
                                                  rng=np.random.default_rng(40_000 + s))
                        put(base, strat, scen, "cp_mda_nested", _metrics(nest, yte, mte, n_classes, acc, bucket))
                        # reference-faithful ports, calibrated on the NATURALLY incomplete calibration rows (mcal)
                        xr = cp_mda_exact_ref_sets(pipe.predict_proba, Xcal, mcal, ycal, Xte, mte, alpha)
                        put(base, strat, scen, "cp_mda_exact_ref", _metrics(xr, yte, mte, n_classes, acc, bucket))
                        nr = cp_mda_nested_ref_sets(pipe.predict_proba, Xcal, mcal, ycal, Xte, mte, alpha)
                        put(base, strat, scen, "cp_mda_nested_ref", _metrics(nr, yte, mte, n_classes, acc, bucket))

    def agg(ms):
        out = {k: stats.mean_ci([m[k] for m in ms if not np.isnan(m[k])]) if any(not np.isnan(m[k]) for m in ms) else None
               for k in ("coverage", "mean_set_size", "singleton_share", "empty_share", "accuracy", "worst_bucket_coverage")}
        out["bucket_coverage_mean"] = {str(k): (float(np.nanmean([m["bucket_coverage"][k] for m in ms]))
                                                if any(not np.isnan(m["bucket_coverage"][k]) for m in ms) else None)
                                       for k in range(BUCKET_CAP + 1)}
        out["bucket_n_mean"] = {str(k): float(np.mean([m["bucket_n"][k] for m in ms])) for k in range(BUCKET_CAP + 1)}
        pooled: dict = {}
        for m in ms:
            for key, (c, n) in m["pattern_counts"].items():
                a = pooled.setdefault(key, [0, 0])
                a[0] += c
                a[1] += n
        big = {k: c / n for k, (c, n) in pooled.items() if n >= MIN_PATTERN}
        out["pattern_level"] = ({"n_patterns_evaluated": len(big), "min_rows_per_pattern": MIN_PATTERN,
                                 "worst_pattern_coverage": float(min(big.values())),
                                 "mean_pattern_coverage": float(np.mean(list(big.values()))),
                                 "worst_pattern": min(big, key=big.get)} if big else None)
        return out

    summary = {b: {st: {sc: {me: agg(ms) for me, ms in mets.items()} for sc, mets in scs.items()} for st, scs in sts.items()}
               for b, sts in raw.items()}
    # paired set-size / coverage differences versus the first-pass baseline pipeline (impute_mean), per repeat
    paired = {}
    for b, sts in raw.items():
        if "impute_mean" not in sts:
            continue
        for st, scs in sts.items():
            if st == "impute_mean":
                continue
            for sc, mets in scs.items():
                for me, ms in mets.items():
                    base_ms = sts["impute_mean"][sc].get(me)
                    if base_ms is None:
                        continue
                    paired.setdefault(b, {}).setdefault(st, {}).setdefault(sc, {})[me] = {
                        "d_set_size": stats.mean_ci([a["mean_set_size"] - c["mean_set_size"] for a, c in zip(ms, base_ms, strict=True)]),
                        "d_coverage": stats.mean_ci([a["coverage"] - c["coverage"] for a, c in zip(ms, base_ms, strict=True)]),
                        "d_accuracy": stats.mean_ci([a["accuracy"] - c["accuracy"] for a, c in zip(ms, base_ms, strict=True)])}
    return {"protocol": {"dataset": dataset, "n_classes": n_classes, "split": "50/25/25 stratified", "repeats": n_repeats,
                         "alpha": alpha, "scenarios": [list(s) for s in scenarios], "strategies": list(strategies),
                         "bases": list(bases), "exact_scenarios": [list(s) for s in exact_scenarios],
                         "exact_strategies": list(exact_strategies), "min_bucket_rows": MIN_BUCKET, "bucket_cap": BUCKET_CAP, "bucket_mode": bucket_mode, "cal_size": cal_size,
                         "nested_aug": nested_aug, "min_pattern_rows_pooled": MIN_PATTERN,
                         "augmentation": "3 masked copies per train row, per-row rate U(0, 0.5), after the split",
                         "note": "cp_mda_exact / cp_mda_nested are my own reconstructions; *_ref follow the authors' regression reference code (LAC analogue, linear quantile); the papers themselves were not read"},
            "results": summary, "paired_vs_impute_mean": paired}
