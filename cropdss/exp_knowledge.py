"""Paper 2 experiment: does crop-requirement knowledge help, and where?

Questions answered from data
  AUDIT   how often do labelled Kaggle rows violate a knowledge source's hard envelope for their OWN crop,
          and does the right crop's envelope fit better than a wrong crop's (discrimination)?
  ARMS    base model vs knowledge as (a) margin features, (b) hard feasibility mask on class probabilities,
          for each knowledge source and its SHUFFLED control, under
            iid        test drawn like train
            shift      test inputs moved in physical units (induced climate/soil shift)
            fewshot_k  5 randomly chosen crops keep only k training rows
Knowledge sources
  ecocrop      independent (FAO EcoCrop via Recocrop), temperature + pH only, 22 crops   [optional file]
  advisory     AgriField authors' rule table, temperature/humidity/pH, 10 mapped crops   [box envelopes]
  train_env    DATA-DERIVED from the training rows (not independent knowledge)
  oracle_env   derived from ALL rows incl. test (LEAKY CEILING: "what if knowledge were perfect")
Everything is aggregated over repeats; nothing here is a claim about real regions.
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

from . import stats
from .knowledge import KnowledgeBase

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
ADVISORY_CROP_MAP = {"rice": "Rice", "maize": "Maize", "banana": "Banana", "chickpea": "Chickpea",
                     "blackgram": "Black gram", "lentil": "Lentil", "mango": "Mango", "orange": "Orange",
                     "papaya": "Papaya", "mungbean": "Green gram"}
SHIFT = {"temperature": +3.0, "humidity": -10.0, "ph": +0.4}      # additive, physical units
SHIFT_MULT = {"rainfall": 1.3}


def shift_inputs(X: np.ndarray, features=FEATURES) -> np.ndarray:
    Xs = np.array(X, dtype=float, copy=True)
    for f, d in SHIFT.items():
        Xs[:, features.index(f)] += d
    for f, m in SHIFT_MULT.items():
        Xs[:, features.index(f)] *= m
    return Xs


def _xgb(seed: int) -> XGBClassifier:
    return XGBClassifier(n_estimators=60, max_depth=4, learning_rate=0.2, subsample=0.8, colsample_bytree=0.8,
                         random_state=seed, n_jobs=-1, tree_method="hist", verbosity=0)


def label_audit(X: np.ndarray, y: np.ndarray, kbs: dict[str, KnowledgeBase], crops: list[str]) -> dict:
    """Per knowledge source: violation rate of true labels (overall, per crop, per feature) and the mean
    violation under WRONG covered crops (does the right crop's envelope fit better than a wrong one?)."""
    X = np.asarray(X, dtype=float)
    out = {}
    for name, kb in kbs.items():
        v = kb.violation_counts(X)                                  # (n, C)
        covered = np.array([c in kb.covered_crops() for c in crops])
        rows = covered[y]                                           # rows whose label crop has rules
        if not rows.any():
            out[name] = {"rows_with_rules": 0}
            continue
        true_v = v[np.arange(len(y)), y][rows]
        wrong_mean = float(np.mean([np.mean([v[i, j] for j in np.flatnonzero(covered) if j != y[i]])
                                    for i in np.flatnonzero(rows)]))
        lo, hi = kb._bounds()                                        # (C, F) hard bounds, NaN = no rule
        outside = (X < lo[y]) | (X > hi[y])                          # (n, F) outside the TRUE crop's range
        has_rule = ~np.isnan(lo[y])
        per_feature = {f: float(outside[has_rule[:, fi], fi].mean()) for fi, f in enumerate(kb.features) if has_rule[:, fi].any()}
        per_crop = {crops[c]: float((v[y == c, c] > 0).mean()) for c in np.flatnonzero(covered)}
        out[name] = {"rows_with_rules": int(rows.sum()), "covered_crops": int(covered.sum()),
                     "label_any_violation_rate": float((true_v > 0).mean()),
                     "label_mean_violations": float(true_v.mean()),
                     "wrong_crop_mean_violations": wrong_mean,
                     "discrimination_ratio_wrong_over_true": float(wrong_mean / max(true_v.mean(), 1e-9)),
                     "per_feature_label_violation_rate": per_feature,
                     "per_crop_label_violation_rate": per_crop}
    return out


def _arm_metrics(pred, yte, rare_mask, viol_counts):
    m = {"accuracy": float((pred == yte).mean())}
    if rare_mask is not None and rare_mask.any():
        m["rare_recall"] = float((pred[rare_mask] == yte[rare_mask]).mean())
    m["violation_top1"] = {k: float((v[np.arange(len(pred)), pred] > 0).mean()) for k, v in viol_counts.items()}
    return m


def run(csv_path, rules_path=None, ecocrop_path=None, seed: int = 0, n_repeats: int = 5,
        shots=(5, 20), n_rare: int = 5) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    le = LabelEncoder().fit(df["label"])
    crops = list(le.classes_)
    X, y = df[FEATURES].to_numpy(float), le.transform(df["label"])

    independent: dict[str, KnowledgeBase] = {}
    if rules_path and Path(rules_path).exists():
        independent["advisory"] = KnowledgeBase.from_advisory_rules(rules_path, ADVISORY_CROP_MAP, crops, ["temperature", "humidity", "ph"])
        independent["advisory"] = KnowledgeBase(independent["advisory"].env.values(), crops, FEATURES)
    ecocrop_ok = bool(ecocrop_path and Path(ecocrop_path).exists())
    if ecocrop_ok:
        from . import ecocrop as ec
        independent["ecocrop"] = ec.build_knowledge_base(ec.read_table(ecocrop_path), crops, FEATURES)

    oracle = KnowledgeBase.from_training_data(X, y, crops, FEATURES, source="ORACLE (all rows incl. test; leaky ceiling)")
    audit = {"independent_vs_all_labels": label_audit(X, y, {**independent, "oracle_env": oracle}, crops)}

    res: dict = {}                                    # scenario -> arm -> metric -> [per repeat]
    def put(scen, arm, m):
        for k, v in m.items():
            res.setdefault(scen, {}).setdefault(arm, {}).setdefault(k, []).append(v)

    for rep in range(n_repeats):
        s = seed + rep
        rng = np.random.default_rng(s)
        tr, te = train_test_split(np.arange(len(y)), test_size=0.3, stratify=y, random_state=s)
        rare = rng.choice(len(crops), size=n_rare, replace=False)
        scenarios = {"iid": (tr, X[te], False), "shift": (tr, shift_inputs(X[te]), False)}
        for k in shots:
            keep = [i for i in tr if y[i] not in rare] + [j for c in rare for j in rng.choice(tr[y[tr] == c], size=k, replace=False)]
            scenarios[f"fewshot_{k}"] = (np.array(sorted(keep)), X[te], True)

        done_fits: dict = {}                          # (train signature) -> shared fits for iid & shift
        for scen, (tr_idx, Xte, is_few) in scenarios.items():
            sig = tuple(tr_idx[:3]) + (len(tr_idx),)
            Xtr, ytr, yte = X[tr_idx], y[tr_idx], y[te]
            rare_mask = np.isin(yte, rare) if is_few else None
            kbs = dict(independent)
            kbs["train_env"] = KnowledgeBase.from_training_data(Xtr, ytr, crops, FEATURES, source="train-derived")
            kbs["oracle_env"] = oracle
            for name in list(kbs):
                if name != "oracle_env":
                    try:
                        kbs[f"{name}_shuffled"] = kbs[name].shuffled(seed=s)
                    except ValueError:
                        pass
            viol = {k: kb.violation_counts(Xte) for k, kb in kbs.items()}
            if sig in done_fits:
                base, feat_models = done_fits[sig]
            else:
                base = _xgb(s).fit(Xtr, ytr)
                feat_models = {}
                for name, kb in kbs.items():
                    Xa = np.hstack([Xtr, kb.margin_features_covered(Xtr)])
                    feat_models[name] = _xgb(s).fit(Xa, ytr)
                done_fits[sig] = (base, feat_models)
            p_base = base.predict_proba(Xte)
            put(scen, "none", _arm_metrics(p_base.argmax(1), yte, rare_mask, viol))
            put(scen, "label_reference", {"violation_top1": {k: float((v[np.arange(len(yte)), yte] > 0).mean()) for k, v in viol.items()}})
            for name, kb in kbs.items():
                pf = feat_models[name].predict_proba(np.hstack([Xte, kb.margin_features_covered(Xte)]))
                put(scen, f"feat:{name}", _arm_metrics(pf.argmax(1), yte, rare_mask, viol))
                for mv in (0, 1):
                    pm, n_all = kb.apply_mask(p_base, Xte, mv)
                    mm = _arm_metrics(pm.argmax(1), yte, rare_mask, viol)
                    mm["all_masked_share"] = n_all / len(yte)
                    put(scen, f"mask{mv}:{name}", mm)

    def agg(v):
        if isinstance(v[0], dict):
            return {k: stats.mean_ci([d[k] for d in v]) for k in v[0]}
        return stats.mean_ci(v)

    summary = {scen: {arm: {m: agg(v) for m, v in mets.items()} for arm, mets in arms.items()} for scen, arms in res.items()}
    # paired accuracy differences vs the base model
    paired = {}
    for scen, arms in res.items():
        base = np.array(arms["none"]["accuracy"])
        paired[scen] = {arm: stats.mean_ci(np.array(m["accuracy"]) - base) for arm, m in arms.items()
                        if arm not in ("none", "label_reference") and "accuracy" in m}
    return {"protocol": {"model": "XGB(60 trees, depth 4)", "split": "70/30 stratified", "repeats": n_repeats,
                         "shift_additive": SHIFT, "shift_multiplicative": SHIFT_MULT, "fewshot_shots": list(shots),
                         "n_rare_classes": n_rare, "ecocrop_used": ecocrop_ok,
                         "knowledge_sources": sorted(independent) + ["train_env", "oracle_env"],
                         "oracle_env_is_leaky_ceiling": True},
            "audit": audit, "arms": summary, "paired_accuracy_vs_none": paired}
