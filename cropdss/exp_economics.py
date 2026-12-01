"""Paper 4 synthetic study: does mean-CVaR ranking INSIDE a conformal set lower regret versus accuracy-only advice?

The world is synthetic on purpose (no Manipur cost/price series exists; docs/research/reports):
* K crops, d covariates; agronomic suitability a_c(x) = w_c.x + b_c, normalised s_c(x) = exp(a_c - max a) in (0, 1].
* The classification label is the agronomically best crop y = argmax_c (a_c + Gumbel noise)  (what a Kaggle-style label means).
* Per-hectare economics per season: yield_c = Ymax_c * s_c^kappa * LogN(mean 1); price_c = Pbar_c * LogN(mean 1) with a market
  factor shared across crops (corr rho); cost_c fixed. Return R_c = yield_c * price_c - cost_c. High-value crops are given
  narrower agronomic niches, so "agronomically best" and "most profitable" disagree -- the premise of Paper 4.
The adviser sees only the classifier's probabilities, a conformal set, a *history* of H past price seasons and a (possibly wrong,
multiplier ``cost_error``) cost; true values are the analytic expected return and a Monte-Carlo CVaR with ``n_scen`` seasons.

Policies: top1 (classifier argmax), set_mean (best expected return inside the set), set_cvar (best mean-CVaR inside the set),
menu_cvar (best mean-CVaR over ALL crops, no set), oracle (true best by the same objective).
Regret_mean = max_c E[R_c] - E[R_chosen];  regret_obj = max_c score_c - score_chosen with score = (1-lam) E + lam CVaR.
This establishes MECHANICS on synthetic data; it makes no claim about any real region.
"""

from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression

from . import stats
from .conformal import SplitConformal, evaluate
from .economics import choose_in_set, cvar, mean_cvar_score, net_return, regret

POLICIES = ("top1", "set_mean", "set_cvar", "menu_cvar", "oracle")


def make_world(k: int = 8, d: int = 6, rho: float = 0.5, seed: int = 0) -> dict:
    g = np.random.default_rng(10_000 + seed)
    W = g.normal(0, 1.2, (k, d))
    b = g.normal(0, 0.3, k)
    order = np.arange(k)
    value_rank = g.permutation(k)                                    # which crops are high value is independent of agronomy
    ymax = 3.0 + 3.0 * g.random(k)                                   # t/ha
    pbar = 10.0 + 25.0 * (value_rank / (k - 1))                      # price units per t
    sig = 0.15 + 0.35 * (value_rank / (k - 1)) ** 1.5 * g.uniform(0.7, 1.3, k)   # high-value crops are riskier
    cost = 0.35 * ymax * pbar * g.uniform(0.7, 1.1, k)
    W = W * (1.0 + 0.8 * (value_rank / (k - 1)))[:, None]            # high-value crops: narrower niches (sharper in x)
    return {"k": k, "d": d, "W": W, "b": b, "ymax": ymax, "pbar": pbar, "sig_p": sig, "sig_y": np.full(k, 0.15), "cost": cost,
            "rho": rho, "kappa": 0.5, "order": order}


def suitability(world: dict, x: np.ndarray) -> np.ndarray:
    a = x @ world["W"].T + world["b"]
    return np.exp(a - a.max(axis=1, keepdims=True))


def draw_labels(world: dict, x: np.ndarray, rng) -> np.ndarray:
    a = x @ world["W"].T + world["b"]
    return (a + rng.gumbel(size=a.shape)).argmax(axis=1)


def price_seasons(world: dict, n: int, rng) -> np.ndarray:
    """(n, K) price multipliers-times-mean: a shared market factor plus crop-specific noise, mean-corrected."""
    k, rho, s = world["k"], world["rho"], world["sig_p"]
    m = rng.normal(size=(n, 1))
    e = rng.normal(size=(n, k))
    z = np.sqrt(rho) * m + np.sqrt(1 - rho) * e
    return world["pbar"] * np.exp(s * z - 0.5 * s ** 2)


def true_return_scenarios(world: dict, supp: np.ndarray, n_scen: int, rng) -> np.ndarray:
    """(n_scen, n_units, K) realised net returns: SHARED price seasons across units, yield noise per unit."""
    P = price_seasons(world, n_scen, rng)                                          # (S, K)
    ey = np.exp(world["sig_y"] * rng.normal(size=(n_scen, *supp.shape)) - 0.5 * world["sig_y"] ** 2)
    y = world["ymax"] * supp ** world["kappa"] * ey                                 # (S, n, K)
    return net_return(y, P[:, None, :], world["cost"])


def run(seed: int = 0, n_repeats: int = 10, k: int = 8, d: int = 6, n_train: int = 1500, n_cal: int = 500, n_test: int = 400,
        alpha: float = 0.1, lams=(0.0, 0.5, 1.0), tail: float = 0.1, history=(5, 20, 80), cost_errors=(1.0, 0.7, 1.4),
        rho: float = 0.5, n_scen: int = 400) -> dict:
    lam_obj = 0.5                                                   # objective used to define "oracle" and the objective regret
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        world = make_world(k, d, rho, s)
        rng = np.random.default_rng(50_000 + s)
        Xtr, Xc, Xt = (rng.normal(size=(n, d)) for n in (n_train, n_cal, n_test))
        ytr, yc, yt = (draw_labels(world, x, rng) for x in (Xtr, Xc, Xt))
        clf = LogisticRegression(max_iter=2000).fit(Xtr, ytr)
        pc, pt = clf.predict_proba(Xc), clf.predict_proba(Xt)
        sets = SplitConformal("lac", ensure_nonempty=True).calibrate(pc, yc).predict_sets(pt, alpha)
        info = evaluate(sets, yt, k)
        # truth for the test units
        supp = suitability(world, Xt)
        R = true_return_scenarios(world, supp, n_scen, rng)                           # (S, n, K)
        true_mean = world["ymax"] * supp ** world["kappa"] * world["pbar"] - world["cost"]
        true_obj = (1 - lam_obj) * R.mean(axis=0) + lam_obj * cvar(R, tail, axis=0)
        # what the adviser believes: classifier-normalised suitability, H historical price seasons, possibly wrong cost
        shat = pt / pt.max(axis=1, keepdims=True)
        for H in history:
            hist = price_seasons(world, H, np.random.default_rng(60_000 + s * 7 + H))   # (H, K)
            for ce in cost_errors:
                yhat = world["ymax"] * shat ** world["kappa"]                          # (n, K) expected yield belief
                Rhat = yhat[None] * hist[:, None, :] - world["cost"] * ce              # (H, n, K)
                scores = {lam: mean_cvar_score(Rhat, lam, tail, axis=0) for lam in set(lams) | {0.0}}
                oracle = true_obj.argmax(axis=1)
                choices = {"top1": pt.argmax(axis=1), "set_mean": choose_in_set(scores[0.0], sets), "oracle": oracle}
                for lam in lams:
                    if lam == 0.0:
                        continue
                    choices[f"set_cvar@{lam}"] = choose_in_set(scores[lam], sets)
                    choices[f"menu_cvar@{lam}"] = scores[lam].argmax(axis=1)
                for name, ch in choices.items():
                    raw.setdefault(f"H{H}_cost{ce}", {}).setdefault(name, []).append({
                        "regret_mean": float(regret(true_mean, ch).mean()), "regret_obj": float(regret(true_obj, ch).mean()),
                        "mean_return": float(true_mean[np.arange(len(ch)), ch].mean()),
                        "agronomic_hit": float((ch == yt).mean()), "set_size": info["mean_set_size"], "coverage": info["coverage"]})
    summary = {cfg: {name: {m: stats.mean_ci([r[m] for r in rs]) for m in rs[0]} for name, rs in pols.items()} for cfg, pols in raw.items()}
    paired = {}
    for cfg, pols in raw.items():
        for name, rs in pols.items():
            if name == "top1":
                continue
            paired.setdefault(cfg, {})[name] = {
                m: stats.mean_ci([a[m] - b[m] for a, b in zip(rs, pols["top1"], strict=True)]) for m in ("regret_mean", "regret_obj")}
    return {"protocol": {"world": "synthetic (see module docstring)", "k": k, "d": d, "n_train": n_train, "n_cal": n_cal, "n_test": n_test,
                         "alpha": alpha, "lams": list(lams), "tail": tail, "history": list(history), "cost_errors": list(cost_errors),
                         "rho": rho, "n_scen": n_scen, "objective_lam": lam_obj, "repeats": n_repeats, "policies": sorted({p for v in raw.values() for p in v})},
            "results": summary, "paired_vs_top1": paired}
