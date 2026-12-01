"""Paper 2 improvement: safe ways to use knowledge and class priors for RARE crops (5 / 20 shots).

Arms (XGBoost-small base):
  base              plain model
  balanced_relaxed  class-balanced sample weights + min_child_weight 0.1 (5-row classes must be reachable by leaves)
  logit_adjust      log p - tau log pi, tau picked on out-of-fold (OOF) probabilities
  soft:<kb>         log p + lambda * s(x)   (smoothed, capped margin score)   lambda picked on OOF
  pool:<kb>         (1 - w) p + w q(x)                                          w picked on OOF
Knowledge sources <kb>: independent (ecocrop, advisory) and their SHUFFLED controls, plus the LEAKY oracle ceiling.
Training-derived envelopes are deliberately NOT used here: their margins would leak the held-out fold into the OOF choice.
Strength grids contain 0 (= ignore the prior). Selection criterion: class-balanced OOF log-loss.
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
from .knowledge import KnowledgeBase
from .models import xgboost_small

TAU_GRID = (0.0, 0.25, 0.5, 0.75, 1.0)
LAMBDA_GRID = (0.0, 0.25, 0.5, 1.0)
W_GRID = (0.0, 0.1, 0.2, 0.4)


def _metrics(pred, yte, rare_mask, rare_classes):
    m = {"accuracy": float((pred == yte).mean()),
         "rare_recall": float((pred[rare_mask] == yte[rare_mask]).mean()),
         "common_accuracy": float((pred[~rare_mask] == yte[~rare_mask]).mean())}
    per = [float((pred[yte == c] == c).mean()) for c in rare_classes if (yte == c).any()]
    m["rare_macro_recall"] = float(np.mean(per))
    return m


def _oof_probs(Xtr, ytr, seed, n_splits=5):
    oof = np.zeros((len(ytr), int(ytr.max()) + 1))
    for tr, va in StratifiedKFold(n_splits, shuffle=True, random_state=seed).split(Xtr, ytr):
        oof[va] = xgboost_small(seed).fit(Xtr[tr], ytr[tr]).predict_proba(Xtr[va])
    return oof


def run(csv_path, rules_path=None, ecocrop_path=None, seed: int = 0, n_repeats: int = 10, shots=(5, 20),
        n_rare: int = 5) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    le = LabelEncoder().fit(df["label"])
    crops = list(le.classes_)
    X, y = df[FEATURES].to_numpy(float), le.transform(df["label"])
    K = len(crops)

    kbs: dict[str, KnowledgeBase] = {}
    if rules_path and Path(rules_path).exists():
        a = KnowledgeBase.from_advisory_rules(rules_path, ADVISORY_CROP_MAP, crops, ["temperature", "humidity", "ph"])
        kbs["advisory"] = KnowledgeBase(a.env.values(), crops, FEATURES)
    ecocrop_ok = bool(ecocrop_path and Path(ecocrop_path).exists())
    if ecocrop_ok:
        from . import ecocrop as ec
        kbs["ecocrop"] = ec.build_knowledge_base(ec.read_table(ecocrop_path), crops, FEATURES)
    oracle = KnowledgeBase.from_training_data(X, y, crops, FEATURES, source="ORACLE (all rows; leaky ceiling)")

    res: dict = {}
    chosen: dict = {}

    def put(scen, arm, m):
        for k, v in m.items():
            res.setdefault(scen, {}).setdefault(arm, {}).setdefault(k, []).append(v)

    for rep in range(n_repeats):
        s = seed + rep
        rng = np.random.default_rng(s)
        tr, te = train_test_split(np.arange(len(y)), test_size=0.3, stratify=y, random_state=s)
        rare = rng.choice(K, size=n_rare, replace=False)
        yte = y[te]
        rare_mask = np.isin(yte, rare)
        for k in shots:
            scen = f"fewshot_{k}"
            keep = [i for i in tr if y[i] not in rare] + [j for c in rare for j in rng.choice(tr[y[tr] == c], size=k, replace=False)]
            keep = np.array(sorted(keep))
            Xtr, ytr, Xte = X[keep], y[keep], X[te]
            base = xgboost_small(s).fit(Xtr, ytr)
            p_te = base.predict_proba(Xte)
            put(scen, "base", _metrics(p_te.argmax(1), yte, rare_mask, rare))

            counts = np.bincount(ytr, minlength=K).astype(float)
            bal = xgboost_small(s)
            bal.set_params(min_child_weight=0.1)
            bal.fit(Xtr, ytr, sample_weight=(1.0 / counts[ytr]) * len(ytr) / K)
            put(scen, "balanced_relaxed", _metrics(bal.predict_proba(Xte).argmax(1), yte, rare_mask, rare))

            oof = _oof_probs(Xtr, ytr, s)
            freq = counts / counts.sum()
            tau = priors.choose_strength(lambda p, g, freq=freq: priors.logit_adjust(p, freq, g), TAU_GRID, oof, ytr)
            chosen.setdefault(scen, {}).setdefault("logit_adjust", []).append(tau)
            put(scen, "logit_adjust", _metrics(priors.logit_adjust(p_te, freq, tau).argmax(1), yte, rare_mask, rare))

            sources = dict(kbs)
            for name in list(kbs):
                sources[f"{name}_shuffled"] = kbs[name].shuffled(seed=s)
            sources["oracle_env"] = oracle
            for name, kb in sources.items():
                s_tr = priors.prior_score(kb.margin_tensor(Xtr))
                s_te = priors.prior_score(kb.margin_tensor(Xte))
                lam = priors.choose_strength(lambda p, g, s_tr=s_tr: priors.soft_margin(p, s_tr, g), LAMBDA_GRID, oof, ytr)
                w = priors.choose_strength(lambda p, g, s_tr=s_tr: priors.linear_pool(p, s_tr, g), W_GRID, oof, ytr)
                chosen.setdefault(scen, {}).setdefault(f"soft:{name}", []).append(lam)
                chosen.setdefault(scen, {}).setdefault(f"pool:{name}", []).append(w)
                put(scen, f"soft:{name}", _metrics(priors.soft_margin(p_te, s_te, lam).argmax(1), yte, rare_mask, rare))
                put(scen, f"pool:{name}", _metrics(priors.linear_pool(p_te, s_te, w).argmax(1), yte, rare_mask, rare))

    summary = {sc: {arm: {m: stats.mean_ci(v) for m, v in mets.items()} for arm, mets in arms.items()} for sc, arms in res.items()}
    paired = {}
    for sc, arms in res.items():
        b = {m: np.array(v) for m, v in arms["base"].items()}
        paired[sc] = {arm: {m: stats.mean_ci(np.array(v) - b[m]) for m, v in mets.items()}
                      for arm, mets in arms.items() if arm != "base"}
    chosen_summary = {sc: {arm: {"mean": float(np.mean(v)), "share_zero": float(np.mean(np.array(v) == 0.0))}
                           for arm, v in d.items()} for sc, d in chosen.items()}
    return {"protocol": {"model": "XGB(60 trees, depth 4)", "split": "70/30 stratified", "repeats": n_repeats,
                         "shots": list(shots), "n_rare_classes": n_rare, "ecocrop_used": ecocrop_ok,
                         "knowledge_sources": sorted(kbs) + [f"{n}_shuffled" for n in sorted(kbs)] + ["oracle_env"],
                         "oracle_env_is_leaky_ceiling": True,
                         "grids": {"tau": list(TAU_GRID), "lambda": list(LAMBDA_GRID), "w": list(W_GRID)},
                         "selection": "class-balanced log-loss on 5-fold out-of-fold base probabilities; grids include 0",
                         "train_env_excluded": "its margins would leak the held-out fold into the OOF selection"},
            "arms": summary, "paired_vs_base": paired, "chosen_strength": chosen_summary}
