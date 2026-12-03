"""Synthetic off-policy-evaluation study on the economics world (``exp_economics``): how well can the value of new
recommendation policies be estimated from data logged under a different policy?

Logging policy ("advisory as deployed"): inside the conformal set S(x), with probability 1-eps pick by a softmax (temperature
``temp``) over the adviser's *believed* net return (classifier-normalised suitability, ``H`` price seasons of history); with
probability eps pick uniformly in S(x). Propensities are known exactly. Rewards are realised net returns (scaled by ``scale``).

Evaluated policies (probability matrices over the K crops):
  top1          classifier argmax (deterministic; in the set)
  set_belief    best believed return inside the set (deterministic; in the set)
  menu_belief   best believed return over ALL crops (deterministic; may leave the set -> positivity violation)
  uniform_set   uniform inside the set
  price_only    best believed price*yield-potential minus cost IGNORING agronomic suitability (often outside the set: a large positivity gap,
                the case in which off-policy estimates silently miss the unlogged mass)
Ground truth = analytic expected return of the policy on a large fresh context sample. The reward model qhat is fitted on a
separate half of the log (cross-fitting): "ridge" = arm-wise ridge on phi_c(x) = [1, sqrt(s_hat_c), s_hat_c] (well specified), "constant" =
arm-wise mean reward ignoring the context (deliberately misspecified: DM is biased, DR must still be correct because the propensities are
exact). The logging temperature controls overlap (low temperature = near-deterministic logging = few effective samples for policies that
disagree). Reported over repeats: bias, RMSE, 95 % interval coverage (clustered by season) for ips/dr, effective sample size, positivity gap.
"""

from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression

from . import ope, stats
from .bandit import ArmwiseRidge
from .conformal import SplitConformal
from .exp_economics import draw_labels, make_world, price_seasons, suitability

ESTIMATORS = ("dm", "ips", "snips", "ips_clip", "dr")
TARGETS = ("top1", "set_belief", "menu_belief", "uniform_set", "price_only")


def _phi(shat: np.ndarray) -> np.ndarray:
    return np.stack([np.ones_like(shat), np.sqrt(shat), shat], axis=-1)       # (n, K, 3)


def _onehot(idx: np.ndarray, k: int) -> np.ndarray:
    out = np.zeros((len(idx), k))
    out[np.arange(len(idx)), idx] = 1.0
    return out


def _contexts(world, clf, cp, pbar_hat, n, g, d, alpha, scale):
    X = g.normal(size=(n, d))
    P = clf.predict_proba(X)
    shat = P / P.max(axis=1, keepdims=True)
    belief = (world["ymax"] * shat ** world["kappa"] * pbar_hat - world["cost"]) / scale          # believed expected return
    sets = cp.predict_sets(P, alpha)
    supp = suitability(world, X)
    truth = (world["ymax"] * supp ** world["kappa"] * world["pbar"] - world["cost"]) / scale      # true expected return (n, K)
    return X, P, shat, belief, sets, truth, supp


def _policies(world, pbar_hat, P, belief, sets, k):
    return {"top1": _onehot(P.argmax(axis=1), k), "set_belief": _onehot(np.where(sets, belief, -np.inf).argmax(axis=1), k),
            "menu_belief": _onehot(belief.argmax(axis=1), k), "uniform_set": sets / sets.sum(axis=1, keepdims=True),
            "price_only": _onehot(np.broadcast_to((world["ymax"] * pbar_hat - world["cost"]).argmax(), len(P)).copy(), k)}


def _logging_probs(belief, sets, temp, eps):
    z = np.where(sets, belief / temp, -np.inf)
    z = z - z.max(axis=1, keepdims=True)
    soft = np.exp(z)
    soft = soft / soft.sum(axis=1, keepdims=True)
    return (1 - eps) * soft + eps * sets / sets.sum(axis=1, keepdims=True)


def run(seed: int = 0, n_repeats: int = 20, k: int = 8, d: int = 6, log_sizes=(500, 2000, 8000), eps: float = 0.1, temps=(0.05, 0.01),
        reward_models=("ridge", "constant"), history: int = 20, alpha: float = 0.1, n_train: int = 800, n_cal: int = 400, n_eval: int = 20_000,
        scale: float = 100.0, rho: float = 0.5, clip: float = 20.0, season: int = 50) -> dict:
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        world = make_world(k, d, rho, s)
        rng = np.random.default_rng(110_000 + s)
        Xtr, Xc = rng.normal(size=(n_train, d)), rng.normal(size=(n_cal, d))
        clf = LogisticRegression(max_iter=2000).fit(Xtr, draw_labels(world, Xtr, rng))
        cp = SplitConformal("lac", ensure_nonempty=True).calibrate(clf.predict_proba(Xc), draw_labels(world, Xc, rng))
        pbar_hat = price_seasons(world, history, np.random.default_rng(120_000 + s)).mean(axis=0)

        _, Pe, _, be, se, te, _ = _contexts(world, clf, cp, pbar_hat, n_eval, np.random.default_rng(130_000 + s), d, alpha, scale)
        pol_e = _policies(world, pbar_hat, Pe, be, se, k)
        true_val = {t: float((pol_e[t] * te).sum(axis=1).mean()) for t in TARGETS}

        for temp in temps:
            for n_log in log_sizes:
                g = np.random.default_rng(140_000 + s * 31 + n_log + int(temp * 10_000))
                X, P, shat, belief, sets, _, supp = _contexts(world, clf, cp, pbar_hat, n_log, g, d, alpha, scale)
                b = _logging_probs(belief, sets, temp, eps)
                actions = np.array([g.choice(k, p=b[i]) for i in range(n_log)])
                sid = np.arange(n_log) // season                                                           # season of each decision
                prices = price_seasons(world, int(sid.max()) + 1, g)[sid]
                eps_y = np.exp(world["sig_y"] * g.normal(size=(n_log, k)) - 0.5 * world["sig_y"] ** 2)
                r = ((world["ymax"] * supp ** world["kappa"] * eps_y * prices - world["cost"]) / scale)[np.arange(n_log), actions]
                half = (n_log // 2) // season * season                                                    # fold boundary on a season boundary
                folds = [(np.arange(half), np.arange(half, n_log)), (np.arange(half, n_log), np.arange(half))]
                pol = _policies(world, pbar_hat, P, belief, sets, k)
                ph = _phi(shat)
                for qm in reward_models:
                    vals = {t: {e: [] for e in (*ESTIMATORS, "ess")} for t in TARGETS}
                    contrib = {t: {"ips": [], "dr": [], "cl": []} for t in TARGETS}
                    for fit_idx, ev_idx in folds:
                        feats = ph if qm == "ridge" else ph[..., :1]
                        model = ArmwiseRidge(k, feats.shape[-1], ridge=1.0)
                        for i in fit_idx:
                            model.observe(int(actions[i]), feats[i, actions[i]], float(r[i]))
                        model.flush()
                        qhat = np.einsum("nkd,kd->nk", feats[ev_idx], model.theta())
                        for t in TARGETS:
                            pi = pol[t][ev_idx]
                            bl = b[ev_idx, actions[ev_idx]]
                            est = ope.estimate_all(pi, qhat, r[ev_idx], actions[ev_idx], bl, clip=clip)
                            for e in ESTIMATORS:
                                vals[t][e].append(est[e])
                            vals[t]["ess"].append(est["ess"])
                            if np.isfinite(est["ips"]):
                                w = ope.importance_weights(pi, bl, actions[ev_idx])
                                qa = qhat[np.arange(len(ev_idx)), actions[ev_idx]]
                                contrib[t]["ips"].append(w * r[ev_idx])
                                contrib[t]["dr"].append((pi * qhat).sum(axis=1) + w * (r[ev_idx] - qa))
                                contrib[t]["cl"].append(sid[ev_idx])
                    for t in TARGETS:
                        rec = {e: (float(np.mean(vals[t][e])) if np.isfinite(vals[t][e]).all() else float("nan")) for e in ESTIMATORS}
                        rec.update({"ess": float(np.mean(vals[t]["ess"])), "support_gap": ope.support_gap(pol[t], b), "true": true_val[t],
                                    "cover_ips": float("nan"), "cover_dr": float("nan")})
                        if contrib[t]["ips"]:
                            cl = np.concatenate(contrib[t]["cl"])
                            for e in ("ips", "dr"):
                                lo, hi = ope.interval(np.concatenate(contrib[t][e]), clusters=cl)
                                rec["cover_" + e] = float(lo <= true_val[t] <= hi)
                        raw.setdefault((str(temp), str(n_log), qm, t), []).append(rec)
    out: dict = {}
    for (temp, nl, qm, t), recs in raw.items():
        cell = {"true_value": stats.mean_ci([r["true"] for r in recs]), "support_gap": float(np.mean([r["support_gap"] for r in recs])),
                "ess": stats.mean_ci([r["ess"] for r in recs])}
        for e in ESTIMATORS:
            errs = np.array([r[e] - r["true"] for r in recs], dtype=float)
            ok = np.isfinite(errs)
            cell[e] = ({"bias": stats.mean_ci(errs[ok]), "rmse": float(np.sqrt(np.mean(errs[ok] ** 2))), "n_defined": int(ok.sum())}
                       if ok.sum() >= 2 else {"bias": None, "rmse": float("nan"), "n_defined": int(ok.sum())})
        for e in ("ips", "dr"):
            c = [r["cover_" + e] for r in recs if np.isfinite(r["cover_" + e])]
            cell["coverage_" + e] = float(np.mean(c)) if c else float("nan")
        out.setdefault("temp_" + temp, {}).setdefault("n_log_" + nl, {}).setdefault(qm, {})[t] = cell
    return {"protocol": {"world": "synthetic (exp_economics.make_world)", "k": k, "d": d, "log_sizes": list(log_sizes), "eps": eps, "temps": list(temps),
                         "reward_models": list(reward_models), "history": history, "alpha": alpha, "scale": scale, "clip": clip,
                         "season": season, "repeats": n_repeats, "targets": list(TARGETS), "estimators": list(ESTIMATORS),
                         "note": "values are expected net return / scale; bias = estimate - true value; coverage uses season-clustered intervals"},
            "results": out}
