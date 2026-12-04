"""User-study toolkit for the Paper 5 evaluation of explanations and uncertainty displays (NO human data has been collected: this module scores and analyses
data once a study has been run under ethics approval, and supports planning it).

Design assumed (see docs/23): within-subject, K display conditions (e.g. A recommendation only, B + conformal set, C + explanation), counterbalanced with a Williams
Latin square, each participant solving several scenario trials per condition; a share of trials carry a seeded WRONG recommendation so that reliance can be judged
as appropriate or not. Instruments: System Usability Scale (SUS, Brooke 1996) and raw NASA-TLX (Hart & Staveland 1988; unweighted mean of six subscales).
"""

from __future__ import annotations

import math

import numpy as np
from scipy import stats as sps

from .stats import holm_adjust, mean_ci


def sus_score(responses) -> float:
    """SUS 0-100 from ten 1-5 answers (odd items: answer - 1; even items: 5 - answer; sum * 2.5)."""
    r = np.asarray(responses, dtype=float)
    if r.shape != (10,) or r.min() < 1 or r.max() > 5:
        raise ValueError("SUS needs ten answers in 1..5")
    return float((np.where(np.arange(10) % 2 == 0, r - 1, 5 - r)).sum() * 2.5)


def tlx_raw(subscales) -> float:
    """Raw NASA-TLX: mean of the six subscale ratings (each 0-100)."""
    r = np.asarray(subscales, dtype=float)
    if r.shape != (6,) or r.min() < 0 or r.max() > 100:
        raise ValueError("raw TLX needs six ratings in 0..100")
    return float(r.mean())


def williams_square(k: int) -> np.ndarray:
    """Williams design: for even k a k x k Latin square balanced for first-order carry-over; for odd k the 2k-row version (square + its reverse).
    Row = sequence of condition indices 0..k-1."""
    if k < 2:
        raise ValueError("k >= 2")
    first = [0]
    lo, hi = 1, k - 1
    for i in range(1, k):
        first.append(lo if i % 2 == 1 else hi)
        if i % 2 == 1:
            lo += 1
        else:
            hi -= 1
    sq = np.array([[(c + r) % k for c in first] for r in range(k)])
    return sq if k % 2 == 0 else np.vstack([sq, sq[:, ::-1]])


def assign_sequences(n_participants: int, k: int, seed: int = 0) -> np.ndarray:
    """Sequence (row of the Williams square) per participant: balanced blocks, randomly ordered within each block."""
    sq = williams_square(k)
    g = np.random.default_rng(seed)
    reps = math.ceil(n_participants / len(sq))
    idx = np.concatenate([g.permutation(len(sq)) for _ in range(reps)])[:n_participants]
    return sq[idx]


def seed_faulty_trials(n_trials: int, fault_rate: float, seed: int = 0) -> np.ndarray:
    """Boolean mask of trials whose displayed recommendation is deliberately WRONG (exactly round(fault_rate * n_trials), randomly placed)."""
    n_bad = int(round(fault_rate * n_trials))
    g = np.random.default_rng(seed)
    m = np.zeros(n_trials, dtype=bool)
    m[g.choice(n_trials, n_bad, replace=False)] = True
    return m


def reliance_metrics(ai_correct, followed, final_correct=None, human_alone_correct=None) -> dict:
    """Per participant x condition trial vectors -> reliance measures.
    ``ai_correct``: the displayed recommendation was right; ``followed``: the participant's final choice equals the recommendation.
      follow_when_correct (appropriate acceptance), follow_when_wrong (OVER-reliance), override_when_correct (under-reliance), override_when_wrong (appropriate rejection),
      reliance_gap = P(follow | correct) - P(follow | wrong) (0 = indiscriminate; 1 = perfectly calibrated), appropriate_reliance = share of trials followed iff correct.
    With ``final_correct`` (and optionally ``human_alone_correct`` from a no-AI baseline) also accuracy, and complementarity = accuracy beating the better of AI and human alone."""
    a, f = np.asarray(ai_correct, dtype=bool), np.asarray(followed, dtype=bool)
    nan = float("nan")

    def rate(mask, x):
        return float(x[mask].mean()) if mask.any() else nan
    out = {"follow_when_correct": rate(a, f), "follow_when_wrong": rate(~a, f), "override_when_correct": rate(a, ~f), "override_when_wrong": rate(~a, ~f),
           "appropriate_reliance": float((f == a).mean())}
    out["reliance_gap"] = out["follow_when_correct"] - out["follow_when_wrong"]
    if final_correct is not None:
        fc = np.asarray(final_correct, dtype=bool)
        out["accuracy"] = float(fc.mean())
        out["ai_accuracy"] = float(a.mean())
        if human_alone_correct is not None:
            h = float(np.asarray(human_alone_correct, dtype=bool).mean())
            out["human_alone_accuracy"] = h
            out["complementary_gain"] = out["accuracy"] - max(h, out["ai_accuracy"])
    return out


def cohens_dz(diff) -> float:
    d = np.asarray(diff, dtype=float)
    return float(d.mean() / d.std(ddof=1)) if len(d) > 1 and d.std(ddof=1) > 0 else float("nan")


def paired_analysis(a, b, label: str = "") -> dict:
    """B minus A for paired participants: mean difference with 95 % t-interval, dz, paired t and Wilcoxon signed-rank p-values."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    d = b - a
    ci = mean_ci(d)
    wil = sps.wilcoxon(d) if np.any(d != 0) else None
    return {"label": label, "n": int(len(d)), "mean_diff": ci["mean"], "lo": ci["lo"], "hi": ci["hi"], "dz": cohens_dz(d),
            "p_t": float(sps.ttest_1samp(d, 0.0).pvalue) if len(d) > 1 else float("nan"), "p_wilcoxon": float(wil.pvalue) if wil is not None else float("nan")}


def analyse_outcomes(data: dict, cond_a: str, cond_b: str) -> list[dict]:
    """``data[outcome][condition]`` = per-participant values (same participant order). Paired analysis of every outcome with Holm-adjusted t-test p-values."""
    rows = [paired_analysis(data[o][cond_a], data[o][cond_b], o) for o in data]
    adj = holm_adjust([r["p_t"] for r in rows])
    for r, p in zip(rows, adj, strict=True):
        r["p_t_holm"] = float(p)
    return rows


def paired_power(dz: float, n: int, alpha: float = 0.05) -> float:
    """Two-sided power of a paired t-test with effect size dz and n pairs (noncentral t)."""
    df = n - 1
    nc = dz * math.sqrt(n)
    tcrit = sps.t.ppf(1 - alpha / 2, df)
    return float(1 - sps.nct.cdf(tcrit, df, nc) + sps.nct.cdf(-tcrit, df, nc))


def n_for_power(dz: float, power: float = 0.8, alpha: float = 0.05, n_max: int = 2000) -> int:
    """Smallest number of pairs reaching ``power`` for effect size ``dz`` (use a conservative, smallest-effect-of-interest dz, not a hoped-for one)."""
    for n in range(3, n_max + 1):
        if paired_power(dz, n, alpha) >= power:
            return n
    raise ValueError("n_max too small")
