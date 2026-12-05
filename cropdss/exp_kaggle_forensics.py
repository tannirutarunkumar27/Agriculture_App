"""Papers 1-2: is the Kaggle crop table consistent with independent per-class sampling of each feature (a generator, not field data)?

Tests (all on the 2 200 x 7 table; no external data):
1. ``permutation_null``  Permute every feature INDEPENDENTLY within each class (keeps all per-class marginals, destroys all within-class dependence) and compare
   cross-validated accuracy of random forest and Gaussian naive Bayes on the real table and on the null. If the real table carries no extra joint structure the
   two are equal, and naive Bayes (which assumes within-class independence) matches the forest.
2. ``within_class_correlation``  Pearson correlation of every feature pair within every class (22 x 21 = 462 tests, Holm-corrected) and the mean |r| against its
   value under independence (permutation distribution).
3. ``marginal_shape``  Per class and feature, Kolmogorov-Smirnov distance of the sample to a uniform on its own range and to a normal with its own mean and sd (a
   rough shape census; ranges and moments are fitted on the same sample, so distances favour neither model strongly), and the mean excess kurtosis (uniform -1.2,
   normal 0).
4. ``generator_nulls``  Accuracy of the same classifiers on data SIMULATED from the per-class marginal ranges (independent uniform) and from per-class means/sds
   (independent normal), 100 rows per class like the original, to see which generator reproduces a 99.5 % ceiling.
Reading rule: agreement of real and null accuracy, mean |r| close to its null value and a naive-Bayes ceiling equal to the forest's say the table is
saturated because its classes are separated by per-class feature ranges, not because a model learned agronomy; they do NOT say who generated it (provenance is
unverified: the uploader's description could not be read in this sandbox).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats as sps
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score
from sklearn.naive_bayes import GaussianNB

from . import stats
from .constants import FEATURES


def _cv(model, X, y, seed: int, n_repeats: int) -> np.ndarray:
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=n_repeats, random_state=seed)
    return cross_val_score(model, X, y, cv=cv)


def _within_class_permuted(X: np.ndarray, y: np.ndarray, rng) -> np.ndarray:
    Z = X.copy()
    for c in np.unique(y):
        idx = np.flatnonzero(y == c)
        for j in range(X.shape[1]):
            Z[idx, j] = X[rng.permutation(idx), j]
    return Z


def _simulate(X: np.ndarray, y: np.ndarray, kind: str, rng) -> np.ndarray:
    Z = np.empty_like(X)
    for c in np.unique(y):
        idx = np.flatnonzero(y == c)
        for j in range(X.shape[1]):
            v = X[idx, j]
            Z[idx, j] = rng.uniform(v.min(), v.max(), len(idx)) if kind == "uniform" else rng.normal(v.mean(), v.std(ddof=1), len(idx))
    return Z


def _mean_abs_corr(X: np.ndarray, y: np.ndarray) -> tuple[float, np.ndarray]:
    iu = np.triu_indices(X.shape[1], 1)
    rs = np.array([np.corrcoef(X[y == c].T)[iu] for c in np.unique(y)])
    return float(np.abs(rs).mean()), rs


def run(csv_path, seed: int = 0, n_repeats: int = 5, n_null: int = 200) -> dict:
    df = pd.read_csv(csv_path)
    X, y = df[FEATURES].to_numpy(float), df["label"].to_numpy()
    rng = np.random.default_rng(seed)
    rf = lambda: RandomForestClassifier(300, random_state=seed, n_jobs=-1)  # noqa: E731
    out: dict = {"rows": int(len(df)), "classes": int(len(np.unique(y))), "duplicates": int(df.duplicated().sum())}

    real = {"rf": _cv(rf(), X, y, seed, n_repeats), "gnb": _cv(GaussianNB(), X, y, seed, n_repeats)}
    Xn = _within_class_permuted(X, y, rng)
    null = {"rf": _cv(rf(), Xn, y, seed, n_repeats), "gnb": _cv(GaussianNB(), Xn, y, seed, n_repeats)}
    out["permutation_null"] = {m: {"real": stats.mean_ci(real[m]), "null": stats.mean_ci(null[m]), "diff_real_minus_null": stats.mean_ci(real[m] - null[m])} for m in real}
    out["naive_bayes_minus_forest"] = stats.mean_ci(real["gnb"] - real["rf"])

    r_obs, rs = _mean_abs_corr(X, y)
    r_null = np.array([_mean_abs_corr(_within_class_permuted(X, y, rng), y)[0] for _ in range(n_null)])
    n_per = np.bincount(pd.factorize(y)[0]).min()
    z = np.arctanh(np.clip(rs, -0.999999, 0.999999)) * np.sqrt(n_per - 3)
    p = 2 * (1 - sps.norm.cdf(np.abs(z))).ravel()
    order = np.argsort(p)
    holm = np.minimum(1.0, p[order] * (len(p) - np.arange(len(p))))
    holm = np.maximum.accumulate(holm)
    out["within_class_correlation"] = {"mean_abs_r": r_obs, "mean_abs_r_under_independence": {"mean": float(r_null.mean()), "p95": float(np.quantile(r_null, 0.95))},
                                       "tests": int(len(p)), "share_p_below_0.05": float((p < 0.05).mean()), "holm_significant": int((holm < 0.05).sum()),
                                       "largest_abs_r": float(np.abs(rs).max())}

    uni_better, kurt, tot = 0, [], 0
    per_feature = {}
    for j, f in enumerate(FEATURES):
        ub = 0
        for c in np.unique(y):
            v = X[y == c, j]
            ku = sps.kstest(v, sps.uniform(v.min(), v.max() - v.min()).cdf).statistic
            kn = sps.kstest(v, sps.norm(v.mean(), v.std(ddof=1)).cdf).statistic
            ub += int(ku < kn)
            kurt.append(float(sps.kurtosis(v)))
            tot += 1
        uni_better += ub
        per_feature[f] = {"classes_closer_to_uniform": ub, "of": int(len(np.unique(y)))}
    out["marginal_shape"] = {"closer_to_uniform": uni_better, "of": tot, "mean_excess_kurtosis": float(np.mean(kurt)), "per_feature": per_feature}

    sims = {}
    for kind in ("uniform", "normal"):
        Xs = _simulate(X, y, kind, rng)
        sims[kind] = {"rf": stats.mean_ci(_cv(rf(), Xs, y, seed, n_repeats)), "gnb": stats.mean_ci(_cv(GaussianNB(), Xs, y, seed, n_repeats))}
    out["generator_nulls"] = {"note": "independent per-class draws, same ranges / moments as the real table, 100 rows per class", **sims}
    return out


__all__ = ["run"]
