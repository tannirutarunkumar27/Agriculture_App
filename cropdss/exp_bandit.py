"""Synthetic study of continual learning from realised returns, with and without conformal-set restriction.

World = ``exp_economics.make_world`` (agronomic suitability s_c(x); price/yield noise; cost). A classifier trained on an initial
labelled batch gives probabilities p(x); the conformal set S(x) is calibrated once. Then T field-seasons arrive in batches of
``season`` (one price draw per season shared by all fields in it; feedback committed at the season's end). Per arm c the learner
sees phi_c(x) = [1, sqrt(s_hat_c), s_hat_c] with s_hat = p / max p and observes ONLY the return of the crop it chose
(bandit feedback), scaled by ``scale``. Policies:
  static_top1   classifier argmax forever (no learning)           linucb_menu / ts_menu   learn, choose among ALL crops
  linucb_set / ts_set   learn, choose only inside the conformal set (safe exploration)
Metrics per policy (mean over repeats, t-intervals): cumulative expected-return regret over T rounds, regret over the last
quarter (post-learning), share of rounds with a realised LOSS (return < 0), share of choices outside the agronomically
feasible set {c: s_c >= tau * max s}.
"""

from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression

from . import stats
from .bandit import LinTS, LinUCB
from .conformal import SplitConformal
from .exp_economics import draw_labels, make_world, price_seasons, suitability

POLICIES = ("static_top1", "linucb_menu", "linucb_set", "ts_menu", "ts_set")


def _features(shat: np.ndarray) -> np.ndarray:
    return np.stack([np.ones_like(shat), np.sqrt(shat), shat], axis=-1)       # (K, 3)


def run(seed: int = 0, n_repeats: int = 10, k: int = 8, d: int = 6, horizon: int = 2000, season: int = 50, n_train: int = 800,
        n_cal: int = 400, alpha: float = 0.1, beta: float = 1.0, ts_v: float = 0.3, tau: float = 0.3, scale: float = 100.0,
        rho: float = 0.5) -> dict:
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        world = make_world(k, d, rho, s)
        rng = np.random.default_rng(70_000 + s)
        Xtr, Xc = rng.normal(size=(n_train, d)), rng.normal(size=(n_cal, d))
        clf = LogisticRegression(max_iter=2000).fit(Xtr, draw_labels(world, Xtr, rng))
        cp = SplitConformal("lac", ensure_nonempty=True).calibrate(clf.predict_proba(Xc), draw_labels(world, Xc, rng))
        X = rng.normal(size=(horizon, d))
        P = clf.predict_proba(X)
        sets = cp.predict_sets(P, alpha)
        supp = suitability(world, X)                                                  # true suitability (hidden from learners)
        true_mean = world["ymax"] * supp ** world["kappa"] * world["pbar"] - world["cost"]
        feasible = supp >= tau * supp.max(axis=1, keepdims=True)
        shat = P / P.max(axis=1, keepdims=True)
        n_seasons = int(np.ceil(horizon / season))
        prices = price_seasons(world, n_seasons, rng)                                 # one market draw per season
        eps_y = np.exp(world["sig_y"] * rng.normal(size=(horizon, k)) - 0.5 * world["sig_y"] ** 2)
        realised = world["ymax"] * supp ** world["kappa"] * eps_y * prices[np.arange(horizon) // season] - world["cost"]
        learners = {"linucb_menu": (LinUCB(k, 3, beta), False), "linucb_set": (LinUCB(k, 3, beta), True),
                    "ts_menu": (LinTS(k, 3, ts_v), False), "ts_set": (LinTS(k, 3, ts_v), True)}
        choice = {p: np.empty(horizon, dtype=int) for p in POLICIES}
        choice["static_top1"] = P.argmax(axis=1)
        g = np.random.default_rng(80_000 + s)
        for t in range(horizon):
            phi = _features(shat[t])
            for name, (lrn, use_set) in learners.items():
                a = lrn.choose(phi, sets[t] if use_set else None, g)
                choice[name][t] = a
                lrn.model.observe(a, phi[a], realised[t, a] / scale)
            if (t + 1) % season == 0:
                for lrn, _ in learners.values():
                    lrn.model.flush()
        best = true_mean.max(axis=1)
        q = horizon * 3 // 4
        for name in POLICIES:
            ch = choice[name]
            reg = best - true_mean[np.arange(horizon), ch]
            raw.setdefault(name, []).append({
                "cum_regret": float(reg.sum()), "regret_last_quarter": float(reg[q:].mean()), "regret_first_quarter": float(reg[:horizon // 4].mean()),
                "loss_share": float((realised[np.arange(horizon), ch] < 0).mean()),
                "infeasible_share": float((~feasible[np.arange(horizon), ch]).mean()), "set_coverage_of_feasible_best": float(sets[np.arange(horizon), supp.argmax(axis=1)].mean())})
    summary = {p: {m: stats.mean_ci([r[m] for r in rs]) for m in rs[0]} for p, rs in raw.items()}
    paired = {p: {m: stats.mean_ci([a[m] - b[m] for a, b in zip(raw[p], raw["static_top1"], strict=True)])
                  for m in ("cum_regret", "regret_last_quarter", "loss_share")} for p in POLICIES if p != "static_top1"}
    return {"protocol": {"world": "synthetic (exp_economics.make_world)", "horizon": horizon, "season": season, "k": k, "d": d, "alpha": alpha,
                         "beta": beta, "ts_v": ts_v, "tau": tau, "scale": scale, "repeats": n_repeats, "policies": list(POLICIES),
                         "feedback": "bandit (chosen arm only), delayed to the end of each season"},
            "results": summary, "paired_vs_static_top1": paired}
