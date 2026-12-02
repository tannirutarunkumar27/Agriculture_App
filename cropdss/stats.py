"""Statistics for comparing classifiers on small test sets (ADR-005).

* ``mean_ci``             t-interval over repeated runs
* ``paired_bootstrap``    CI/p for accuracy difference on one shared test set
* ``mcnemar_exact``       exact McNemar on discordant pairs
* ``nadeau_bengio``       corrected resampled t-test for repeated CV (Nadeau & Bengio 2003)
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def mean_ci(x, level: float = 0.95) -> dict:
    x = np.asarray(x, dtype=float)
    n = x.size
    m = float(x.mean())
    if n < 2:
        return {"mean": m, "lo": m, "hi": m, "n": n}
    half = float(stats.t.ppf((1 + level) / 2, n - 1) * x.std(ddof=1) / np.sqrt(n))
    return {"mean": m, "lo": m - half, "hi": m + half, "n": n}


def paired_bootstrap(correct_a, correct_b, n_boot: int = 10_000, seed: int = 0, level: float = 0.95) -> dict:
    """Bootstrap the accuracy difference (a - b) over test items. Inputs are 0/1 correctness vectors."""
    a = np.asarray(correct_a, dtype=float)
    b = np.asarray(correct_b, dtype=float)
    if a.shape != b.shape:
        raise ValueError("correctness vectors must align")
    d = a - b
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, d.size, size=(n_boot, d.size))
    boots = d[idx].mean(axis=1)
    lo, hi = np.quantile(boots, [(1 - level) / 2, (1 + level) / 2])
    p = 2 * min((boots <= 0).mean(), (boots >= 0).mean())
    return {"diff": float(d.mean()), "lo": float(lo), "hi": float(hi), "p": float(min(p, 1.0)), "n": int(d.size)}


def mcnemar_exact(correct_a, correct_b) -> dict:
    a = np.asarray(correct_a, dtype=bool)
    b = np.asarray(correct_b, dtype=bool)
    only_a = int((a & ~b).sum())   # a right, b wrong
    only_b = int((~a & b).sum())
    n = only_a + only_b
    p = 1.0 if n == 0 else float(stats.binomtest(min(only_a, only_b), n, 0.5).pvalue)
    return {"only_a_correct": only_a, "only_b_correct": only_b, "p": p}


def nadeau_bengio(diffs, n_train: int, n_test: int) -> dict:
    """Corrected resampled t-test. ``diffs`` = per-fold score differences (a - b) over J runs."""
    d = np.asarray(diffs, dtype=float)
    j = d.size
    if j < 2:
        raise ValueError("need >= 2 folds")
    var = d.var(ddof=1)
    if var == 0:
        return {"mean_diff": float(d.mean()), "t": 0.0 if d.mean() == 0 else float("inf"),
                "p": 1.0 if d.mean() == 0 else 0.0, "df": j - 1}
    se = np.sqrt((1.0 / j + n_test / n_train) * var)
    t = float(d.mean() / se)
    p = float(2 * stats.t.sf(abs(t), j - 1))
    return {"mean_diff": float(d.mean()), "t": t, "p": p, "df": j - 1}


def se_from_ci(d: dict, level: float = 0.95) -> float:
    """Standard error of the mean recovered from a ``mean_ci`` dict (t-interval over ``n`` repeats)."""
    n = int(d["n"])
    if n < 2:
        return float("nan")
    return float((d["hi"] - d["lo"]) / (2 * stats.t.ppf((1 + level) / 2, n - 1)))


def p_value_from_ci(d: dict, level: float = 0.95) -> float:
    """Two-sided one-sample t-test p-value of H0: mean = 0, from a ``mean_ci`` dict of paired differences."""
    se = se_from_ci(d, level)
    if not np.isfinite(se):
        return float("nan")
    if se == 0.0:
        return 0.0 if d["mean"] != 0 else 1.0
    return float(2 * stats.t.sf(abs(d["mean"] / se), int(d["n"]) - 1))


def holm_adjust(pvals) -> np.ndarray:
    """Holm-Bonferroni step-down adjusted p-values (monotone, capped at 1); NaN inputs stay NaN."""
    p = np.asarray(pvals, dtype=float)
    out = np.full(p.shape, np.nan)
    ok = np.flatnonzero(np.isfinite(p))
    order = ok[np.argsort(p[ok])]
    m = len(order)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        out[i] = min(1.0, running)
    return out


def widen_interval(d: dict, m: int, level: float = 0.95) -> dict:
    """Bonferroni-widened interval: the ``level`` t-interval for each of ``m`` simultaneous contrasts."""
    se = se_from_ci(d, level)
    n = int(d["n"])
    half = float(stats.t.ppf(1 - (1 - level) / (2 * m), n - 1) * se)
    return {"mean": d["mean"], "lo": d["mean"] - half, "hi": d["mean"] + half, "n": n, "m": m}
