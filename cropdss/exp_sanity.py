"""Paper 5: data-randomisation sanity check for attributions (Adebayo et al. 2018), on the same two tasks as ``exp_roar``.

Question: does an attribution depend on what the model has learned? If the labels are shuffled before training, the model learns nothing about crops (or yield), and a faithful
attribution method must give different attributions on the same rows. If it gave nearly the same ones, it would be explaining the inputs, not the model.

For each task and repeat we train three random forests with identical settings: ``real`` (real labels, seed s), ``real2`` (real labels, another seed: how much attributions move when only
the training randomness changes, the reproducibility ceiling) and ``shuffled`` (labels permuted). Attributions are per-row interventional TreeSHAP values |phi| on the same test rows
(for classification, for the class the ``real`` model predicts). Reported: the mean per-row Spearman rank correlation between the attribution vectors of two models, the share of rows on which
their top feature agrees, and the test score of each model (the shuffled model should be at chance, otherwise the randomisation did not remove the signal). A random attribution vector has expected rank correlation 0
and top-1 agreement 1/f, which sets the floor.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import rankdata
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from . import stats
from .exp_roar import _score, _shap_abs, _task_kaggle, _task_yield


def _row_spearman(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ra, rb = np.apply_along_axis(rankdata, 1, a), np.apply_along_axis(rankdata, 1, b)
    ra, rb = ra - ra.mean(axis=1, keepdims=True), rb - rb.mean(axis=1, keepdims=True)
    den = np.sqrt((ra ** 2).sum(axis=1) * (rb ** 2).sum(axis=1))
    return np.where(den > 0, (ra * rb).sum(axis=1) / np.where(den > 0, den, 1.0), 0.0)


def _compare(a: np.ndarray, b: np.ndarray) -> dict:
    return {"spearman": float(_row_spearman(a, b).mean()), "top1_agree": float((a.argmax(axis=1) == b.argmax(axis=1)).mean())}


def run(kaggle_csv, panel_csv, seed: int = 0, n_repeats: int = 5, n_rows: int = 6000, n_trees: int = 50, shap_rows: int = 400, n_background: int = 20, tasks=("kaggle", "yield")) -> dict:
    raw: dict = {}

    def put(path, v):
        raw.setdefault(path, []).append(v)

    for rep in range(n_repeats):
        s = seed + rep
        for task in tasks:
            Xtr, ytr, Xte, yte, classify, names = (_task_kaggle(kaggle_csv, s, n_rows) if task == "kaggle" else _task_yield(panel_csv, s, n_rows))
            Xte, yte = Xte[:shap_rows], yte[:shap_rows]
            rng = np.random.default_rng(930_000 + s)
            Model = RandomForestClassifier if classify else RandomForestRegressor
            bg = Xtr[rng.choice(len(Xtr), size=min(n_background, len(Xtr)), replace=False)]
            models = {"real": Model(n_estimators=n_trees, random_state=s, n_jobs=-1).fit(Xtr, ytr),
                      "real2": Model(n_estimators=n_trees, random_state=s + 1000, n_jobs=-1).fit(Xtr, ytr),
                      "shuffled": Model(n_estimators=n_trees, random_state=s, n_jobs=-1).fit(Xtr, rng.permutation(ytr))}
            cls = models["real"].predict(Xte).astype(int) if classify else None
            phi = {k: _shap_abs(m, Xte, bg, classify, cls) for k, m in models.items()}
            for k, m in models.items():
                put(f"{task}/score_{k}", _score(m, Xte, yte, classify))
            for pair in (("real", "real2"), ("real", "shuffled")):
                r = _compare(phi[pair[0]], phi[pair[1]])
                put(f"{task}/{pair[0]}_vs_{pair[1]}/spearman", r["spearman"])
                put(f"{task}/{pair[0]}_vs_{pair[1]}/top1_agree", r["top1_agree"])
            put(f"{task}/random_floor/top1_agree", 1.0 / Xte.shape[1])
    summary = {k: stats.mean_ci(v) for k, v in raw.items()}
    return {"protocol": {"test": "data randomisation (Adebayo et al. 2018): TreeSHAP |phi| of a model trained on real labels vs on shuffled labels vs a second real-label seed",
                         "tasks": list(tasks), "repeats": n_repeats, "n_trees": n_trees, "test_rows": shap_rows, "background": n_background,
                         "note": "classification tasks use the class predicted by the real model; shuffled-label score should be near chance"},
            "results": summary}


__all__ = ["run"]
