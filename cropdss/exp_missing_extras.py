"""Paper 3 extras on the Kaggle table (XGBoost, native_aug pipeline unless stated), three parts run on the same splits:

  mask_shift   calibration masks MCAR 20 %, deployment masks MCAR 40 % / mixed <= 60 %: unweighted marginal calibration vs mask-density-ratio
               WEIGHTED conformal (Fan-et-al.-style analogue) vs bucket calibration vs CP-MDA-Exact-style (needs no calibration masks)
  abstention   deployment masks mixed <= 60 %: risk-coverage (AURC, risk at 50/80 % answered) of conformal set size vs max-probability, margin,
               entropy, ensemble mutual information (5 seeds) and the missing-sensor count
  aug_range    masked-training rate range max_rate in {0.25, 0.5, 0.75}: accuracy, matched-calibration set size and coverage
"""

from __future__ import annotations

import time
import warnings

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from . import selective, stats
from .conformal import (
    GroupConditionalConformal,
    SplitConformal,
    conformal_quantile,
    evaluate,
    lac_scores,
    missing_count_bucket,
)
from .constants import FEATURES
from .exp_conformal import make_mask
from .mask_conformal import PatternMondrianConformal, cp_mda_exact_ref_sets
from .missing_models import MissingPipeline
from .weighted_conformal import mask_density_ratio, weighted_conformal_sets

BUCKET_CAP = 4


def _split(X, y, s):
    Xtr, Xr, ytr, yr = train_test_split(X, y, train_size=0.5, stratify=y, random_state=s)
    Xc, Xt, yc, yt = train_test_split(Xr, yr, train_size=0.5, stratify=yr, random_state=s)
    return Xtr, ytr, Xc, yc, Xt, yt


def _label_dependent_mask(y, k, rng):
    """Stress test: crops in the upper half of the label order lose sensor 6 (rainfall) with probability 0.8, the others 0.05; the other sensors are MCAR 0.2."""
    m = rng.random((len(y), len(FEATURES))) < 0.2
    m[:, 6] = rng.random(len(y)) < np.where(y >= k // 2, 0.8, 0.05)
    return m


def _row(sets, y, mask, k, seconds=None):
    m = evaluate(sets, y, k)
    b = missing_count_bucket(mask, BUCKET_CAP)
    cov = sets[np.arange(len(y)), y]
    per = [float(cov[b == i].mean()) for i in range(BUCKET_CAP + 1) if (b == i).sum() >= 15]
    size = sets.sum(axis=1)
    out = {"coverage": m["coverage"], "size": m["mean_set_size"], "worst_bucket": float(min(per)) if per else float("nan"),
           "singleton_share": float((size == 1).mean()), "full_set_share": float((size == k).mean())}
    if seconds is not None:
        out["seconds"] = float(seconds)
    return out


ALL_PARTS = ("mask_shift", "abstention", "aug_range", "pattern_mondrian", "label_mask")


def run(csv_path, seed: int = 0, n_repeats: int = 8, alpha: float = 0.1, cal_rate: float = 0.2, parts=ALL_PARTS,
        ensemble: int = 5, max_rates=(0.25, 0.5, 0.75)) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    le = LabelEncoder().fit(df["label"])
    X, y = df[FEATURES].to_numpy(float), le.transform(df["label"])
    k = int(y.max()) + 1
    raw: dict = {}

    def put(path, v):
        raw.setdefault(path, []).append(v)

    for rep in range(n_repeats):
        s = seed + rep
        Xtr, ytr, Xc, yc, Xt, yt = _split(X, y, s)
        rng = np.random.default_rng(200_000 + s)
        pipe = MissingPipeline("native_aug", "xgb", seed=s).fit(Xtr, ytr)
        if "mask_shift" in parts:
            mcal = make_mask("mcar", Xc, cal_rate, rng)
            pc = pipe.predict_proba(Xc, mcal)
            scores_cal = lac_scores(pc)[np.arange(len(yc)), yc]
            for kind, rate in (("mcar", 0.4), ("mixed", 0.6)):
                mte = make_mask(kind, Xt, rate, rng)
                pt = pipe.predict_proba(Xt, mte)
                tag = f"mask_shift/{kind}{rate}"
                unw = SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc).predict_sets(pt, alpha)
                put(f"{tag}/unweighted_marginal", _row(unw, yt, mte, k))
                w_cal, w_te = mask_density_ratio(mcal, mte)
                put(f"{tag}/weighted_marginal", _row(weighted_conformal_sets(scores_cal, w_cal, pt, w_te, alpha), yt, mte, k))
                grp = GroupConditionalConformal(ensure_nonempty=True).calibrate(pc, yc, missing_count_bucket(mcal, BUCKET_CAP))
                put(f"{tag}/bucket_calibrated_on_shifted_masks", _row(grp.predict_sets(pt, missing_count_bucket(mte, BUCKET_CAP), alpha), yt, mte, k))
                put(f"{tag}/cp_mda_exact_ref_complete_cal_rows",
                    _row(cp_mda_exact_ref_sets(pipe.predict_proba, Xc, np.zeros(Xc.shape, dtype=bool), yc, Xt, mte, alpha), yt, mte, k))
                put(f"{tag}/effective_sample_size_ratio", {"v": float(w_cal.sum() ** 2 / (w_cal ** 2).sum() / len(w_cal))})
        if "abstention" in parts:
            mte = make_mask("mixed", Xt, 0.6, rng)
            mcal = make_mask("mixed", Xc, 0.6, rng)
            pc = pipe.predict_proba(Xc, mcal)
            pt = pipe.predict_proba(Xt, mte)
            sets = SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc).predict_sets(pt, alpha)
            err = (pt.argmax(1) != yt).astype(float)
            others = [MissingPipeline("native_aug", "xgb", seed=s + 100 * (j + 1)).fit(Xtr, ytr).predict_proba(Xt, mte) for j in range(ensemble - 1)]
            mi = selective.ensemble_mutual_information([pt, *others])
            pmax = pt.max(axis=1)
            scores = {"conformal_set_size": (sets.sum(axis=1).astype(float), 1 - pmax), "one_minus_max_prob": (1 - pmax, None),
                      "one_minus_margin": (1 - selective.margin(pt), None), "entropy": (selective.entropy(pt), None),
                      "ensemble_mutual_information": (mi, None), "missing_count": (mte.sum(axis=1).astype(float), 1 - pmax),
                      "random": (rng.random(len(yt)), None)}
            for name, (u, tb) in scores.items():
                rc = selective.risk_coverage(u, err, tie_break=tb)
                put(f"abstention/{name}", {"aurc": rc["aurc"], "risk_at_50": rc["risk_at_50"], "risk_at_80": rc["risk_at_80"], "risk_full": rc["risk_full"]})
        if "pattern_mondrian" in parts:
            for kind, rate in (("mcar", 0.4), ("mixed", 0.6)):
                mcal = make_mask(kind, Xc, rate, rng)
                mte = make_mask(kind, Xt, rate, rng)
                pc, pt = pipe.predict_proba(Xc, mcal), pipe.predict_proba(Xt, mte)
                tag = f"pattern_mondrian/{kind}{rate}"
                t0 = time.perf_counter()
                sets = SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc).predict_sets(pt, alpha)
                put(f"{tag}/marginal", _row(sets, yt, mte, k, time.perf_counter() - t0))
                t0 = time.perf_counter()
                sets = GroupConditionalConformal(ensure_nonempty=True).calibrate(pc, yc, missing_count_bucket(mcal, BUCKET_CAP)).predict_sets(
                    pt, missing_count_bucket(mte, BUCKET_CAP), alpha)
                put(f"{tag}/bucket", _row(sets, yt, mte, k, time.perf_counter() - t0))
                for n_min in (15, 30):
                    t0 = time.perf_counter()
                    pm = PatternMondrianConformal(n_min=n_min, cap=BUCKET_CAP).calibrate(pc, yc, mcal)
                    sets = pm.predict_sets(pt, mte, alpha)
                    r = _row(sets, yt, mte, k, time.perf_counter() - t0)
                    r["fallback_share"] = pm.fallback_share_
                    put(f"{tag}/exact_pattern_nmin{n_min}", r)
                t0 = time.perf_counter()
                sets = cp_mda_exact_ref_sets(pipe.predict_proba, Xc, np.zeros(Xc.shape, dtype=bool), yc, Xt, mte, alpha)
                put(f"{tag}/cp_mda_exact_ref_complete_cal_rows", _row(sets, yt, mte, k, time.perf_counter() - t0))
        if "label_mask" in parts:
            # label-dependent missingness (a stress test: CP-MDA/bucket/weighted assume the mask is independent of Y given X): crops in the upper half of the label
            # order lose the rainfall sensor (feature 6) with probability 0.8, the rest with probability 0.05; other features MCAR 0.2. Calibration: MCAR 0.2 everywhere.
            mcal = make_mask("mcar", Xc, 0.2, rng)
            mte = _label_dependent_mask(yt, k, rng)
            pc, pt = pipe.predict_proba(Xc, mcal), pipe.predict_proba(Xt, mte)
            put("label_mask/marginal_calibrated_mcar0.2", _row(SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc).predict_sets(pt, alpha), yt, mte, k))
            grp = GroupConditionalConformal(ensure_nonempty=True).calibrate(pc, yc, missing_count_bucket(mcal, BUCKET_CAP))
            put("label_mask/bucket_calibrated_mcar0.2", _row(grp.predict_sets(pt, missing_count_bucket(mte, BUCKET_CAP), alpha), yt, mte, k))
            put("label_mask/cp_mda_exact_ref", _row(cp_mda_exact_ref_sets(pipe.predict_proba, Xc, np.zeros(Xc.shape, dtype=bool), yc, Xt, mte, alpha), yt, mte, k))
            hi = yt >= k // 2
            sets = SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc).predict_sets(pt, alpha)
            cov = sets[np.arange(len(yt)), yt]
            put("label_mask/coverage_by_label_half/marginal_upper_half", {"v": float(cov[hi].mean())})
            put("label_mask/coverage_by_label_half/marginal_lower_half", {"v": float(cov[~hi].mean())})
        if "aug_range" in parts:
            for mr in max_rates:
                p2 = MissingPipeline("native_aug", "xgb", seed=s, max_rate=mr).fit(Xtr, ytr)
                for kind, rate in (("mcar", 0.4), ("mixed", 0.6)):
                    mcal = make_mask(kind, Xc, rate, rng)
                    mte = make_mask(kind, Xt, rate, rng)
                    pc, pt = p2.predict_proba(Xc, mcal), p2.predict_proba(Xt, mte)
                    sets = SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc).predict_sets(pt, alpha)
                    r = _row(sets, yt, mte, k)
                    r["accuracy"] = float((pt.argmax(1) == yt).mean())
                    put(f"aug_range/max_rate{mr}/{kind}{rate}", r)
    summary: dict = {}
    for path, vals in raw.items():
        keys = vals[0].keys()
        summary[path] = {kk: stats.mean_ci([v[kk] for v in vals if not np.isnan(v[kk])]) for kk in keys}
    return {"protocol": {"dataset": "kaggle", "model": "xgboost_100 via MissingPipeline native_aug", "repeats": n_repeats, "alpha": alpha, "cal_rate": cal_rate,
                         "parts": list(parts), "ensemble_size": ensemble, "max_rates": list(max_rates),
                         "note": "weighted conformal is a classification analogue of Fan et al. (paper/code not read in full); abstention compares conformal set size with non-conformal scores"},
            "results": summary}


__all__ = ["run", "conformal_quantile"]
