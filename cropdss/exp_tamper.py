"""Paper 5: which edits of an explanation record does ``verify_record`` catch, layer by layer? (Kaggle XGBoost crop model.)

Layers: ``v0`` = checks of the first version (recommendation and probability recomputed, attribution ADDITIVITY, counterfactual replayed, rule trace);
``recompute`` = v0 + re-running the seeded Shapley recorded in the record; ``conformal`` = + recomputing the conformal set; ``anchored`` = + comparing with a digest
kept outside the record. Edits are applied to a deep copy of a genuine record. For every scenario the detection rate over records is reported per layer,
together with the false-positive rate on untouched records.
Scenarios: clean (no edit), edit_input, edit_recommended, edit_probability, attr_scale (breaks additivity), attr_swap and attr_shift (additivity PRESERVED),
cf_drop_changes (counterfactual claims success with no change), cf_nudge (a valid-looking change of a counterfactual value), set_add / set_remove (conformal
set), rule_trace_clear, and model_swap (the record is verified against a model retrained with another seed).
Not testable here and stated as limits: scaffolded models that detect off-manifold queries (Slack et al. 2020), an adversary who also controls the
verifier's model and background, and edits that keep every recomputed quantity unchanged (e.g. rewording).
"""

from __future__ import annotations

import copy
import warnings

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from . import explain as ex
from . import stats
from .conformal import SplitConformal
from .constants import FEATURES, HARD_BOUNDS
from .knowledge import KnowledgeBase
from .models import PRESETS

LAYERS = ("v0", "recompute", "conformal", "anchored")


def _conformal_fn(cp, proba, alpha: float):
    def f(x):
        return cp.predict_sets(proba(np.asarray(x)[None]), alpha)[0]
    return f


def _edit(rec: dict, scenario: str, crops: list[str], rng) -> dict:
    r = copy.deepcopy(rec)
    phi = r["attribution"]["phi"]
    names = list(phi)
    if scenario == "edit_input":
        f = names[int(rng.integers(len(names)))]
        r["input"][f] = float(r["input"][f] * 1.1 + 0.1)
    elif scenario == "edit_recommended":
        others = [c for c in r["conformal_set"] if c != r["recommended"]] or [c for c in crops if c != r["recommended"]]
        r["recommended"] = others[0]
    elif scenario == "edit_probability":
        r["probability"] = float(min(1.0, r["probability"] + 0.05)) if r["probability"] < 0.95 else float(r["probability"] - 0.05)
    elif scenario == "attr_scale":
        r["attribution"]["phi"] = {k: 1.2 * v for k, v in phi.items()}
    elif scenario in ("attr_swap", "attr_shift"):
        order = sorted(names, key=lambda k: -abs(phi[k]))
        a, b = order[0], order[-1] if scenario == "attr_shift" else order[1]
        new = dict(phi)
        if scenario == "attr_swap":
            new[a], new[b] = phi[b], phi[a]
        else:
            moved = 0.2 * phi[a]
            new[a], new[b] = phi[a] - moved, phi[b] + moved
        r["attribution"]["phi"] = new
        r["attribution"]["top"] = [{"feature": k, "phi": new[k]} for k in sorted(names, key=lambda k: -abs(new[k]))[:3]]
    elif scenario == "cf_drop_changes":
        r["counterfactual"]["changes"] = []
        r["counterfactual"]["success"] = True
    elif scenario == "cf_nudge":
        if r["counterfactual"]["changes"]:
            c = r["counterfactual"]["changes"][0]
            lo, hi = HARD_BOUNDS[c["feature"]]
            c["to"] = float(np.clip(c["to"] + 0.05 * (hi - lo), lo, hi))
    elif scenario == "set_add":
        extra = [c for c in crops if c not in r["conformal_set"]]
        r["conformal_set"] = r["conformal_set"] + extra[:1]
    elif scenario == "set_remove":
        keep = [c for c in r["conformal_set"] if c != r["recommended"]]
        r["conformal_set"] = keep if len(keep) < len(r["conformal_set"]) else r["conformal_set"][:-1]
    elif scenario == "rule_trace_clear":
        r["rule_trace"] = []
    return r


SCENARIOS = ("clean", "edit_input", "edit_recommended", "edit_probability", "attr_scale", "attr_swap", "attr_shift", "cf_drop_changes", "cf_nudge", "set_add", "set_remove",
             "rule_trace_clear", "model_swap")


def run(csv_path, seed: int = 0, n_repeats: int = 3, n_rows: int = 25, n_perm: int = 40, alpha: float = 0.1) -> dict:
    warnings.filterwarnings("ignore")
    df = pd.read_csv(csv_path)
    le = LabelEncoder().fit(df["label"])
    X, y = df[FEATURES].to_numpy(float), le.transform(df["label"])
    crops = list(le.classes_)
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=s)
        Xtr, Xcal, ytr, ycal = train_test_split(Xtr, ytr, test_size=0.25, stratify=ytr, random_state=s)
        model = PRESETS["xgboost_small"](s).fit(Xtr, ytr)
        other = PRESETS["xgboost_small"](s + 777).fit(Xtr[::2], ytr[::2])                       # a different model, for the model-swap scenario
        proba, proba_o = model.predict_proba, other.predict_proba
        cp = SplitConformal("lac", ensure_nonempty=True).calibrate(proba(Xcal), ycal)
        kb = KnowledgeBase.from_training_data(Xtr, np.array(ytr), crops, FEATURES)
        rng = np.random.default_rng(40_000 + s)
        rows = rng.choice(len(Xte), size=min(n_rows, len(Xte)), replace=False)
        for r in rows:
            x = Xte[r]
            rec = ex.explanation_record(proba, x, FEATURES, crops, Xtr, cp.predict_sets(proba(x[None]), alpha)[0], kb=kb, n_perm=n_perm, seed=s)
            anchored = rec["digest"]
            for sc in SCENARIOS:
                rr = rec if sc in ("clean", "model_swap") else _edit(rec, sc, crops, rng)
                used = proba_o if sc == "model_swap" else proba
                cfn = _conformal_fn(cp, used, alpha)
                fns = {"v0": dict(recompute_attribution=False), "recompute": dict(recompute_attribution=True),
                       "conformal": dict(recompute_attribution=True, conformal_fn=cfn),
                       "anchored": dict(recompute_attribution=True, conformal_fn=cfn, expected_digest=anchored)}
                for layer in LAYERS:
                    fails = ex.verify_record(rr, used, FEATURES, crops, Xtr, kb=kb, **fns[layer])
                    raw.setdefault(f"{sc}/{layer}", []).append(float(bool(fails)))
                if sc not in ("clean", "model_swap"):                                        # an attacker who also rewrites the embedded digest
                    rr2 = copy.deepcopy(rr)
                    rr2["digest"] = ex.record_digest(rr2)
                    fails = ex.verify_record(rr2, used, FEATURES, crops, Xtr, kb=kb, recompute_attribution=True, conformal_fn=cfn, expected_digest=anchored)
                    raw.setdefault(f"{sc}/anchored_redigested_edit", []).append(float(bool(fails)))
    summary = {k: stats.mean_ci(v) for k, v in raw.items()}
    return {"protocol": {"dataset": "kaggle (22 crops)", "model": "xgboost_small", "repeats": n_repeats, "records_per_repeat": n_rows, "n_perm": n_perm,
                         "note": "values are detection rates (share of records flagged); 'clean' rows are false-positive rates; anchored_redigested_edit = the digest is rewritten by the editor but an external copy is kept"},
            "results": summary}


__all__ = ["run", "SCENARIOS"]
