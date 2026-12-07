"""Blind expert-review package for the crop advisor, and the agreement statistics to analyse it.

Why: no expert has reviewed the advisor's suitability tiers, the EcoCrop species mapping, the class-to-range mappings or the irrigation defaults. This module builds
the instrument for that review; it does NOT supply expert opinions. The workflow:

  1. ``advisor_tiers``       run the advisor on a set of field scenarios (real or constructed) and record its tier per (scenario, crop).
  2. ``make_review_package`` stratify by advisor tier, hide the advisor's answer, add a share of repeated items, and write one shuffled sheet per rater plus a private key.
  3. Experts fill ``rating`` with unfit / marginal / good / unsure (and optionally a comment).
  4. ``analyse``             agreement among experts (Krippendorff's alpha, ordinal), expert self-consistency on the repeats, advisor-vs-consensus agreement
                             (quadratic-weighted kappa, confusion matrix, over-optimistic and harmful-error rates with scenario-cluster bootstrap intervals) and a
                             per-crop disagreement list.

Everything is reported with intervals; there is no pass/fail threshold here because any threshold would be an assumption the reviewing body should set in advance.
Nothing in the repository's tests uses real expert opinions: tests use constructed ratings to check the arithmetic.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd

LABELS = ("unfit", "marginal", "good")                    # ordered, worst to best
UNSURE = "unsure"
VALID = (*LABELS, UNSURE)
RANK = {k: i for i, k in enumerate(LABELS)}
SCENARIO_FIELDS = ("season", "irrigation", "temperature", "ph", "rainfall", "texture", "drainage", "salinity", "previous_crop")


def advisor_tiers(advisor, scenarios: pd.DataFrame, crops: Sequence[str] | None = None) -> pd.DataFrame:
    """Advisor tier for every (scenario, crop). ``scenarios`` needs a ``scenario_id`` column and any of ``SCENARIO_FIELDS`` (missing / NaN = not supplied; temperature, ph and
    rainfall are numbers). Scenarios on which the advisor abstains are dropped and listed in ``attrs['abstained']``."""
    rows, abstained = [], []
    for rec in scenarios.to_dict("records"):
        numeric = {k: rec[k] for k in ("temperature", "ph", "rainfall") if k in rec and pd.notna(rec[k])}
        kw = {k: rec[k] for k in ("season", "irrigation", "previous_crop") if k in rec and pd.notna(rec[k])}
        soil = {k: rec[k] for k in ("texture", "drainage", "salinity") if k in rec and pd.notna(rec[k])}
        res = advisor.advise(numeric, soil=soil or None, **kw)
        if res.abstained:
            abstained.append(rec["scenario_id"])
            continue
        for a in res.advice:
            if crops is None or a.crop in crops:
                rows.append({"scenario_id": rec["scenario_id"], "crop": a.crop, "advisor_tier": a.tier})
    out = pd.DataFrame(rows, columns=["scenario_id", "crop", "advisor_tier"])
    out.attrs["abstained"] = abstained
    return out


def make_review_package(scenarios: pd.DataFrame, tiers: pd.DataFrame, n_raters: int, per_tier: int = 30, repeat_frac: float = 0.1, seed: int = 0):
    """Return (sheets, key). ``sheets`` maps rater name -> DataFrame to give that rater (scenario description, crop, blank ``rating`` and ``comment``; the advisor's tier is NOT
    included); ``key`` is the private table linking item ids to the advisor tier and to the original item of a repeat. Items are drawn with equal allocation over the advisor's
    tiers (so the rare 'good' and 'marginal' calls are examined as much as the common 'unfit'); repeats are re-asked in a different position to measure self-consistency."""
    if n_raters < 2:
        raise ValueError("at least two raters are needed to measure agreement")
    rng = np.random.default_rng(seed)
    t = tiers.merge(scenarios, on="scenario_id", how="left")
    picked = []
    for tier in LABELS:
        pool = t[t["advisor_tier"] == tier]
        if len(pool):
            picked.append(pool.iloc[rng.choice(len(pool), size=min(per_tier, len(pool)), replace=False)])
    base = pd.concat(picked, ignore_index=True)
    base["item_id"] = [f"i{j:04d}" for j in rng.permutation(len(base))]
    n_rep = int(round(repeat_frac * len(base)))
    rep = base.iloc[rng.choice(len(base), size=n_rep, replace=False)].copy() if n_rep else base.iloc[0:0].copy()
    rep["repeat_of"] = rep["item_id"]
    rep["item_id"] = [f"r{j:04d}" for j in range(len(rep))]
    base["repeat_of"] = ""
    items = pd.concat([base, rep], ignore_index=True)
    key = items[["item_id", "repeat_of", "scenario_id", "crop", "advisor_tier"]].copy()
    shown = [c for c in ("item_id", *SCENARIO_FIELDS, "crop") if c in items.columns]
    sheets = {}
    for r in range(n_raters):
        order = np.random.default_rng([seed, r + 1]).permutation(len(items))
        sh = items.iloc[order][shown].reset_index(drop=True).copy()
        sh["rating"] = ""
        sh["comment"] = ""
        sheets[f"rater_{r + 1}"] = sh
    return sheets, key


def read_ratings(sheets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Stack the returned sheets into long form (rater, item_id, rating, comment); blank ratings are dropped; labels are lower-cased and checked."""
    parts = []
    for rater, sh in sheets.items():
        d = sh[["item_id", "rating"]].copy()
        d["rating"] = d["rating"].astype(str).str.strip().str.lower()
        bad = sorted(set(d["rating"]) - set(VALID) - {"", "nan"})
        if bad:
            raise ValueError(f"{rater}: invalid rating labels {bad}; allowed {list(VALID)}")
        d = d[d["rating"].isin(VALID)]
        d.insert(0, "rater", rater)
        parts.append(d)
    return pd.concat(parts, ignore_index=True)


def krippendorff_alpha(data: np.ndarray, metric: str = "ordinal", n_levels: int | None = None) -> float:
    """Krippendorff's alpha for a (raters x units) array of integer levels 0..L-1 with NaN for a missing rating. Units with fewer than two ratings are ignored.
    ``metric``: 'nominal', 'interval' or 'ordinal'. Returns NaN when the expected disagreement is zero (everyone used one level)."""
    data = np.asarray(data, dtype=float)
    L = int(np.nanmax(data)) + 1 if n_levels is None else n_levels
    o = np.zeros((L, L))
    for u in range(data.shape[1]):
        v = data[:, u]
        v = v[~np.isnan(v)].astype(int)
        m = len(v)
        if m < 2:
            continue
        for i in range(m):
            for j in range(m):
                if i != j:
                    o[v[i], v[j]] += 1.0 / (m - 1)
    n_c = o.sum(axis=1)
    n = n_c.sum()
    if n <= 1:
        return float("nan")
    idx = np.arange(L)
    if metric == "nominal":
        delta = (idx[:, None] != idx[None, :]).astype(float)
    elif metric == "interval":
        delta = (idx[:, None] - idx[None, :]).astype(float) ** 2
    elif metric == "ordinal":
        cum = np.cumsum(n_c)
        delta = np.zeros((L, L))
        for c in range(L):
            for k in range(L):
                if c != k:
                    lo, hi = min(c, k), max(c, k)
                    delta[c, k] = (cum[hi] - (cum[lo - 1] if lo > 0 else 0) - (n_c[c] + n_c[k]) / 2) ** 2
    else:
        raise ValueError(metric)
    d_o = (o * delta).sum() / n
    d_e = (n_c[:, None] * n_c[None, :] * delta).sum() / (n * (n - 1))
    return float("nan") if d_e == 0 else float(1 - d_o / d_e)


def weighted_kappa(a, b, n_levels: int = 3, weights: str = "quadratic") -> float:
    """Cohen's kappa with linear or quadratic weights for two integer rating vectors; NaN when chance disagreement is zero."""
    a, b = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    obs = np.zeros((n_levels, n_levels))
    for x, y in zip(a, b, strict=True):
        obs[x, y] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    i = np.arange(n_levels)
    w = np.abs(i[:, None] - i[None, :]) / (n_levels - 1)
    w = w ** 2 if weights == "quadratic" else w
    d_e = (w * exp).sum()
    return float("nan") if d_e == 0 else float(1 - (w * obs).sum() / d_e)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return float((c - h) / den), float((c + h) / den)


def n_for_proportion(p: float, half_width: float, z: float = 1.96) -> int:
    """Independent scenarios needed to estimate a proportion near ``p`` to +- ``half_width`` (normal approximation; use it to size the review, e.g. the harmful-error rate)."""
    return int(np.ceil(z * z * p * (1 - p) / half_width ** 2))


def _consensus(ratings: pd.DataFrame, min_raters: int) -> pd.Series:
    """Lower median of the ordinal ratings of each item (ties go to the more cautious label); 'unsure' is excluded; items with fewer than ``min_raters`` ratings are dropped."""
    r = ratings[ratings["rating"].isin(LABELS)].copy()
    r["rank"] = r["rating"].map(RANK)
    g = r.groupby("item_id")["rank"]
    cons = g.apply(lambda s: float(np.sort(s.to_numpy())[(len(s) - 1) // 2]))
    return cons[g.size() >= min_raters].astype(int)


#: Acceptance criteria to FIX BEFORE the sheets go out (docs/50). alpha 0.667 is the "tentative conclusions" convention of Krippendorff (Hayes & Krippendorff 2007, secondary-source
#: level here); the other three are planning defaults chosen by us, not literature values. They exist so that a result cannot be declared a pass after it has been seen.
DEFAULT_CRITERIA = {"min_raters": 3, "alpha_min": 0.667, "kappa_w_ci_lower_min": 0.4, "harmful_ci_upper_max": 0.05}


def analyse(key: pd.DataFrame, ratings: pd.DataFrame, min_raters: int = 2, n_boot: int = 2000, seed: int = 0, criteria: dict | None = None) -> dict:
    """Agreement statistics from a private ``key`` and long-form ``ratings``. Repeated items are used only for self-consistency, never for the headline comparison.

    Besides the headline comparison it reports (i) leave-one-expert-out sensitivity of the advisor-vs-consensus rates (needs >= 3 experts), (ii) a worst-case bound that treats every
    'unsure' rating as the most adverse label, and (iii) a pass/fail read-out against ``criteria`` (default ``DEFAULT_CRITERIA``). Nothing here says the advisor is correct: with fewer
    experts or scenarios than the criteria need, the read-out says the study is not informative rather than failing it."""
    unknown = sorted(set(ratings["item_id"]) - set(key["item_id"]))
    if unknown:
        raise ValueError(f"ratings reference unknown item ids: {unknown[:5]}")
    originals = key[key["repeat_of"] == ""]
    rat = ratings[ratings["item_id"].isin(originals["item_id"])]
    out: dict = {"n_items": int(len(originals)), "n_raters": int(ratings["rater"].nunique()), "unsure_share": float((ratings["rating"] == UNSURE).mean())}

    # inter-rater agreement among the experts (ordinal alpha), on original items
    items = list(originals["item_id"])
    raters = sorted(rat["rater"].unique())
    mat = np.full((len(raters), len(items)), np.nan)
    pos = {i: j for j, i in enumerate(items)}
    for rr in rat[rat["rating"].isin(LABELS)].itertuples():
        mat[raters.index(rr.rater), pos[rr.item_id]] = RANK[rr.rating]
    out["krippendorff_alpha_ordinal"] = krippendorff_alpha(mat, "ordinal", n_levels=3)

    # each expert's self-consistency on the repeated items
    rep = key[key["repeat_of"] != ""]
    self_k = {}
    for r in raters:
        d = ratings[(ratings["rater"] == r) & ratings["rating"].isin(LABELS)].set_index("item_id")["rating"]
        pairs = [(RANK[d[a]], RANK[d[b]]) for a, b in zip(rep["repeat_of"], rep["item_id"], strict=True) if a in d.index and b in d.index]
        if len(pairs) >= 5:
            x, y = zip(*pairs, strict=True)
            self_k[r] = {"n": len(pairs), "exact": float(np.mean(np.array(x) == np.array(y))), "kappa_w": weighted_kappa(x, y)}
    out["self_consistency"] = self_k

    # advisor vs the experts' consensus
    cons = _consensus(rat, min_raters)
    k2 = originals.set_index("item_id").loc[cons.index]
    adv = k2["advisor_tier"].map(RANK).to_numpy()
    con = cons.to_numpy()
    scen = k2["scenario_id"].to_numpy()

    def stats(ix):
        a, c = adv[ix], con[ix]
        return {"exact": float(np.mean(a == c)), "kappa_w": weighted_kappa(a, c), "optimistic": float(np.mean(a > c)), "conservative": float(np.mean(a < c)),
                "harmful": float(np.mean((a == RANK["good"]) & (c == RANK["unfit"])))}
    full = stats(np.arange(len(adv)))
    rng = np.random.default_rng(seed)
    uniq = np.unique(scen)
    groups = {s: np.flatnonzero(scen == s) for s in uniq}
    boots = {k: [] for k in full}
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        ix = np.concatenate([groups[s] for s in pick])
        for k, v in stats(ix).items():
            boots[k].append(v)
    out["advisor_vs_consensus"] = {"n_items": int(len(adv)), "n_scenarios": int(len(uniq)),
                                   **{k: {"estimate": full[k], "ci95": [float(np.nanpercentile(boots[k], 2.5)), float(np.nanpercentile(boots[k], 97.5))]} for k in full}}
    conf = np.zeros((3, 3), dtype=int)
    for a, c in zip(adv, con, strict=True):
        conf[a, c] += 1
    out["confusion_rows_advisor_cols_consensus"] = {"labels": list(LABELS), "counts": conf.tolist()}

    # each expert against the advisor on their own ratings
    per_rater = {}
    adv_by_item = originals.set_index("item_id")["advisor_tier"]
    for r in raters:
        d = rat[(rat["rater"] == r) & rat["rating"].isin(LABELS)]
        if len(d) >= 10:
            per_rater[r] = {"n": int(len(d)), "kappa_w_vs_advisor": weighted_kappa(d["item_id"].map(adv_by_item).map(RANK), d["rating"].map(RANK))}
    out["per_rater_vs_advisor"] = per_rater

    # sensitivity 1: drop each expert in turn (the lower-median consensus is conservative by design, so check that no single expert drives the result)
    def point(sub):
        c2 = _consensus(sub, min_raters)
        if len(c2) == 0:
            return None
        k3 = originals.set_index("item_id").loc[c2.index]
        a2, cc = k3["advisor_tier"].map(RANK).to_numpy(), c2.to_numpy()
        return {"n_items": int(len(c2)), "exact": float(np.mean(a2 == cc)), "optimistic": float(np.mean(a2 > cc)), "harmful": float(np.mean((a2 == RANK["good"]) & (cc == RANK["unfit"])))}
    if len(raters) >= 3:
        out["leave_one_expert_out"] = {r: point(rat[rat["rater"] != r]) for r in raters}
    # sensitivity 2: every 'unsure' counts as the label most adverse to the advisor (unfit when the advisor said good, else good), as a worst-case bound on the harmful rate
    uns = rat[rat["rating"] == UNSURE]
    if len(uns):
        adv_lab = originals.set_index("item_id")["advisor_tier"]
        worst = rat.copy()
        worst.loc[worst["rating"] == UNSURE, "rating"] = worst.loc[worst["rating"] == UNSURE, "item_id"].map(lambda i: "unfit" if adv_lab[i] == "good" else "good")
        out["unsure_worst_case"] = point(worst)

    # pre-declared read-out
    crit = {**DEFAULT_CRITERIA, **(criteria or {})}
    a = out["krippendorff_alpha_ordinal"]
    hv, kw = out["advisor_vs_consensus"]["harmful"], out["advisor_vs_consensus"]["kappa_w"]
    checks = {"enough_experts": out["n_raters"] >= crit["min_raters"], "alpha_reaches_min": bool(np.isfinite(a) and a >= crit["alpha_min"]),
              "kappa_w_ci_lower_ok": bool(kw["ci95"][0] >= crit["kappa_w_ci_lower_min"]), "harmful_ci_upper_ok": bool(hv["ci95"][1] <= crit["harmful_ci_upper_max"])}
    informative = checks["enough_experts"] and checks["alpha_reaches_min"]
    out["acceptance"] = {"criteria": crit, "checks": checks, "informative": bool(informative),
                         "verdict": ("not informative: too few experts or experts disagree too much for their consensus to serve as a reference" if not informative
                                     else ("meets all pre-declared criteria" if all(checks.values()) else "informative but does not meet every pre-declared criterion"))}

    # where they disagree most
    dis = pd.DataFrame({"item_id": cons.index, "advisor": k2["advisor_tier"].to_numpy(), "consensus": [LABELS[c] for c in con], "crop": k2["crop"].to_numpy()})
    dis["gap"] = (dis["advisor"].map(RANK) - dis["consensus"].map(RANK)).abs()
    out["worst_disagreements"] = dis[dis["gap"] >= 2].head(50).to_dict("records")
    byc = dis.groupby("crop").agg(n=("gap", "size"), mean_gap=("gap", "mean")).sort_values("mean_gap", ascending=False)
    out["per_crop_mean_gap"] = {c: {"n": int(r.n), "mean_gap": float(r.mean_gap)} for c, r in byc.iterrows()}
    return out
