"""Papers 1-2: stronger controls, a positive control and an encoding comparison for the crop-requirement knowledge layer.

Why. The earlier knowledge experiments (docs/17, 22) found that independent knowledge (EcoCrop, AgriField advisory table) does not beat its SHUFFLED
control. Two reviewer questions remain: (1) is the shuffled control the right control (a wrong crop's real range is a *plausible but wrong* prior; a
range-matched random box and a jitter dose-response are different nulls), and (2) could this pipeline detect a benefit at all? Without a positive
control a null is uninterpretable.

Few-shot protocol as in docs/22 (5 random crops keep k training rows; 70/30 stratified split). Knowledge encodings compared under ONE protocol:
  none         plain XGBoost-small
  feat         envelope margins appended as features
  mask         hard feasibility mask on class probabilities (fail-open when every class is infeasible)
  soft         log p + lambda * s(x), lambda chosen on out-of-fold probabilities (grid contains 0)
  pool         (1 - w) p + w q(x), w chosen on out-of-fold probabilities (grid contains 0)
  augment      20 pseudo-rows per covered crop that has < 30 training rows: covered features uniform in the optimal range, other features resampled from the
               training marginals; labelled with the (possibly shuffled) crop
Knowledge variants for each source: true; SHUFFLED (envelopes given to a wrong covered crop); RANGE-MATCHED (same widths, random centre inside the training
range of that feature); JITTERED with centre shift sd = 0.1 / 0.25 / 0.5 hard widths (dose-response).
Datasets: the Kaggle table with the independent sources (advisory table, EcoCrop if the file is present), and a SYNTHETIC POSITIVE CONTROL in which classes
are overlapping boxes and the knowledge is the true generating box: any working pipeline must show a benefit there, and a shuffled / range-matched box
must not. The synthetic generator parameters were fixed before looking at results (box half-widths so that 5-shot recall is far from saturated).
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import LabelEncoder

from . import priors, stats
from .constants import FEATURES
from .exp_knowledge import ADVISORY_CROP_MAP
from .knowledge import Envelope, KnowledgeBase
from .models import xgboost_small

LAMBDA_GRID = (0.0, 0.25, 0.5, 1.0)
W_GRID = (0.0, 0.1, 0.2, 0.4)
ENCODINGS = ("feat", "mask", "soft", "pool", "augment")


def _metrics(pred, yte, rare_mask):
    out = {"accuracy": float((pred == yte).mean()), "rare_recall": float((pred[rare_mask] == yte[rare_mask]).mean())}
    out["common_accuracy"] = float((pred[~rare_mask] == yte[~rare_mask]).mean())
    return out


def _oof_probs(Xtr, ytr, seed, n_classes, n_splits=5):
    oof = np.full((len(ytr), n_classes), 1.0 / n_classes)
    for tr, va in StratifiedKFold(n_splits, shuffle=True, random_state=seed).split(Xtr, ytr):
        m = xgboost_small(seed).fit(Xtr[tr], _dense(ytr[tr]))
        p = m.predict_proba(Xtr[va])
        classes = np.unique(ytr[tr])
        full = np.zeros((len(va), n_classes))
        full[:, classes] = p
        oof[va] = full
    return oof


def _dense(y):
    """xgboost needs labels 0..K-1 without gaps: map the classes present to their rank."""
    return np.searchsorted(np.unique(y), y)


def _fit_predict(Xtr, ytr, Xte, seed, n_classes):
    classes = np.unique(ytr)
    m = xgboost_small(seed).fit(Xtr, np.searchsorted(classes, ytr))
    p = np.zeros((len(Xte), n_classes))
    p[:, classes] = m.predict_proba(Xte)
    return p


def _controls(kb: KnowledgeBase, Xtr: np.ndarray, seed: int, doses) -> dict[str, KnowledgeBase]:
    out = {"shuffled": kb.shuffled(seed=seed), "range": kb.range_matched(Xtr.min(0), Xtr.max(0), seed=seed)}
    for d in doses:
        out[f"jit{d:g}"] = kb.jittered(d, seed=seed)
    return out


def _augment(Xtr, ytr, kb: KnowledgeBase, n_pseudo: int, min_rows: int, seed: int):
    rng = np.random.default_rng(seed)
    counts = np.bincount(ytr, minlength=len(kb.crops))
    rows, labels = [], []
    for ci, c in enumerate(kb.crops):
        if counts[ci] >= min_rows or not any(kb.has(c, f) for f in kb.features):
            continue
        base = Xtr[rng.integers(0, len(Xtr), size=n_pseudo)].copy()          # uncovered features: resampled from the training marginals
        for fi, f in enumerate(kb.features):
            e = kb.env.get((c, f))
            if e is not None:
                base[:, fi] = rng.uniform(e.opt_lo, e.opt_hi, size=n_pseudo)
        rows.append(base)
        labels.append(np.full(n_pseudo, ci))
    if not rows:
        return Xtr, ytr
    return np.vstack([Xtr, *rows]), np.concatenate([ytr, *labels])


def _arm_probs(enc, kb, Xtr, ytr, Xte, p_base, oof, seed, K, n_pseudo, min_rows):
    if enc == "feat":
        return _fit_predict(np.hstack([Xtr, kb.margin_features_covered(Xtr)]), ytr, np.hstack([Xte, kb.margin_features_covered(Xte)]), seed, K)
    if enc == "mask":
        return kb.apply_mask(p_base, Xte, 0)[0]
    if enc == "soft":
        s_tr, s_te = priors.prior_score(kb.margin_tensor(Xtr)), priors.prior_score(kb.margin_tensor(Xte))
        lam = priors.choose_strength(lambda p, g: priors.soft_margin(p, s_tr, g), LAMBDA_GRID, oof, ytr)
        return priors.soft_margin(p_base, s_te, lam)
    if enc == "pool":
        s_tr, s_te = priors.prior_score(kb.margin_tensor(Xtr)), priors.prior_score(kb.margin_tensor(Xte))
        w = priors.choose_strength(lambda p, g: priors.linear_pool(p, s_tr, g), W_GRID, oof, ytr)
        return priors.linear_pool(p_base, s_te, w)
    Xa, ya = _augment(Xtr, ytr, kb, n_pseudo, min_rows, seed)
    return _fit_predict(Xa, ya, Xte, seed, K)


def synthetic_dataset(seed: int, n_classes: int = 12, n_features: int = 7, n_per_class: int = 250, half_lo: float = 0.2, half_hi: float = 0.45):
    """Overlapping boxes: class k is uniform on centre_k +- half_kf (+ small noise). Returns X, y, crop names, the TRUE knowledge base."""
    rng = np.random.default_rng(10_000 + seed)
    crops = [f"c{k}" for k in range(n_classes)]
    feats = [f"f{j}" for j in range(n_features)]
    centre = rng.uniform(0.0, 1.0, size=(n_classes, n_features))
    half = rng.uniform(half_lo, half_hi, size=(n_classes, n_features))
    X = np.vstack([centre[k] + half[k] * rng.uniform(-1, 1, size=(n_per_class, n_features)) + 0.05 * half[k] * rng.normal(size=(n_per_class, n_features))
                   for k in range(n_classes)])
    y = np.repeat(np.arange(n_classes), n_per_class)
    envs = [Envelope(crops[k], feats[j], centre[k, j] - 1.3 * half[k, j], centre[k, j] - half[k, j], centre[k, j] + half[k, j], centre[k, j] + 1.3 * half[k, j],
                     source="synthetic generating box") for k in range(n_classes) for j in range(n_features)]
    return X, y, crops, feats, KnowledgeBase(envs, crops, feats)


def _evaluate(make, n_repeats, seed, shots, n_rare, doses, n_pseudo, min_rows, encodings):
    res: dict = {}

    def put(scen, arm, m):
        for k, v in m.items():
            res.setdefault(scen, {}).setdefault(arm, {}).setdefault(k, []).append(v)

    for rep in range(n_repeats):
        s = seed + rep
        X, y, crops, sources = make(rep)
        K = len(crops)
        rng = np.random.default_rng(s)
        tr, te = train_test_split(np.arange(len(y)), test_size=0.3, stratify=y, random_state=s)
        rare = rng.choice(K, size=n_rare, replace=False)
        yte, Xte = y[te], X[te]
        rare_mask = np.isin(yte, rare)
        for k in shots:
            scen = f"fewshot_{k}"
            keep = np.array(sorted([i for i in tr if y[i] not in rare] + [j for c in rare for j in rng.choice(tr[y[tr] == c], size=k, replace=False)]))
            Xtr, ytr = X[keep], y[keep]
            p_base = _fit_predict(Xtr, ytr, Xte, s, K)
            put(scen, "none", _metrics(p_base.argmax(1), yte, rare_mask))
            oof = _oof_probs(Xtr, ytr, s, K)
            for name, kb in sources.items():
                variants = {"": kb, **{f"|{c}": ckb for c, ckb in _controls(kb, Xtr, s, doses).items()}}
                for vsuf, vkb in variants.items():
                    for enc in encodings:
                        pr = _arm_probs(enc, vkb, Xtr, ytr, Xte, p_base, oof, s, K, n_pseudo, min_rows)
                        put(scen, f"{enc}:{name}{vsuf}", _metrics(pr.argmax(1), yte, rare_mask))
    return res


def _summarise(res, sources, doses, encodings):
    summary = {sc: {arm: {m: stats.mean_ci(v) for m, v in mets.items()} for arm, mets in arms.items()} for sc, arms in res.items()}
    paired, contrast = {}, {}
    for sc, arms in res.items():
        none = {m: np.array(v) for m, v in arms["none"].items()}
        paired[sc] = {arm: {m: stats.mean_ci(np.array(v) - none[m]) for m, v in mets.items()} for arm, mets in arms.items() if arm != "none"}
        contrast[sc] = {}
        for name in sources:
            for enc in encodings:
                true = arms[f"{enc}:{name}"]
                for c in ["shuffled", "range", *[f"jit{d:g}" for d in doses]]:
                    ctl = arms[f"{enc}:{name}|{c}"]
                    contrast[sc][f"{enc}:{name} minus {c}"] = {m: stats.mean_ci(np.array(true[m]) - np.array(ctl[m])) for m in true}
    return summary, paired, contrast


def run(csv_path, rules_path=None, ecocrop_path=None, seed: int = 0, n_repeats: int = 20, shots=(5, 20), n_rare: int = 5, doses=(0.1, 0.25, 0.5),
        n_pseudo: int = 20, min_rows: int = 30, synthetic_repeats: int = 20, synthetic_shots=(5, 20), synthetic_rare: int = 4, encodings=ENCODINGS) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    le = LabelEncoder().fit(df["label"])
    crops = list(le.classes_)
    X, y = df[FEATURES].to_numpy(float), le.transform(df["label"])
    sources: dict[str, KnowledgeBase] = {}
    if rules_path and Path(rules_path).exists():
        a = KnowledgeBase.from_advisory_rules(rules_path, ADVISORY_CROP_MAP, crops, ["temperature", "humidity", "ph"])
        sources["advisory"] = KnowledgeBase(a.env.values(), crops, FEATURES)
    ecocrop_ok = bool(ecocrop_path and Path(ecocrop_path).exists())
    if ecocrop_ok:
        from . import ecocrop as ec
        sources["ecocrop"] = ec.build_knowledge_base(ec.read_table(ecocrop_path), crops, FEATURES)

    kag = _evaluate(lambda rep: (X, y, crops, sources), n_repeats, seed, shots, n_rare, doses, n_pseudo, min_rows, encodings)

    def make_syn(rep):
        Xs, ys, cs, _fs, kb = synthetic_dataset(seed + rep)
        return Xs, ys, cs, {"true_box": kb}

    syn = _evaluate(make_syn, synthetic_repeats, seed, synthetic_shots, synthetic_rare, doses, n_pseudo, min_rows, encodings)
    syn_sources = {"true_box": None}
    out = {}
    for key, res, src in (("kaggle", kag, sources), ("synthetic_positive_control", syn, syn_sources)):
        summary, paired, contrast = _summarise(res, src, doses, encodings)
        out[key] = {"arms": summary, "paired_vs_none": paired, "true_minus_control": contrast}
    return {"protocol": {"model": "XGB(60 trees, depth 4)", "split": "70/30 stratified", "repeats": n_repeats, "synthetic_repeats": synthetic_repeats,
                         "shots": list(shots), "synthetic_shots": list(synthetic_shots), "n_rare_classes": n_rare, "synthetic_rare_classes": synthetic_rare,
                         "ecocrop_used": ecocrop_ok, "sources": sorted(sources), "controls": ["shuffled", "range", *[f"jit{d:g}" for d in doses]],
                         "encodings": list(encodings), "augment": {"pseudo_rows": n_pseudo, "applies_to_crops_with_fewer_rows_than": min_rows},
                         "strength_grids": {"lambda": list(LAMBDA_GRID), "w": list(W_GRID)},
                         "selection": "class-balanced log-loss on 5-fold out-of-fold base probabilities; grids include 0",
                         "synthetic": "12 classes x 7 features, overlapping uniform boxes (half-width U(0.2, 0.45)), 250 rows per class; knowledge = the true box"},
            **out}


__all__ = ["run", "synthetic_dataset"]
