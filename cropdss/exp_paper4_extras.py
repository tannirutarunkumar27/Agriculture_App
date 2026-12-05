"""Paper 4 extras on the SYNTHETIC economy (``exp_economics.make_world``). Three parts:

  propensity   Off-policy evaluation when logging propensities are NOT recorded: IPS / SNIPS / DR with the TRUE propensity, a multinomial-logistic ESTIMATE
               (features: the adviser's believed returns; masked to the conformal set and renormalised, floor ``min_prob``; cross-fitted) and a WRONG
               'uniform inside the set' assumption. Bias / RMSE vs the analytic policy value.
  propensity_ablation  Why does the boosted-tree propensity break IPS? Learner (logit / boosting / regularised boosting / calibrated boosting) x probability floor,
               with E[importance weight] and the log ratio of estimated to true propensity as diagnostics.
  drift        Non-stationary prices: at mid-horizon the crops' mean prices are permuted. Set-restricted LinUCB with per-season discount 1.0 / 0.9 / 0.7
               versus the static classifier. Regret in the post-change quarter and in the last quarter.
  compliance   Farmers follow advice with probability c and otherwise plant a uniformly random crop. LinUCB learns either from the RECOMMENDED arm
               (naive: attributes the realised return to the advice) or from the arm actually TAKEN. Regret is always measured on the recommendation.
  cost_rank    Stability of in-set mean-CVaR advice to a cost multiplier (0.6 ... 1.6): share of contexts whose chosen crop is unchanged vs multiplier 1
               and mean Kendall tau of the in-set crop ranking.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import kendalltau
from sklearn.linear_model import LogisticRegression

from . import ope, stats
from .bandit import ArmwiseRidge, LinUCB
from .conformal import SplitConformal
from .economics import choose_in_set, mean_cvar_score
from .exp_bandit import _features
from .exp_economics import draw_labels, make_world, price_seasons, suitability, true_return_scenarios
from .exp_ope import _contexts, _logging_probs, _phi, _policies


def _setup(seed, k, d, rho, n_train, n_cal):
    world = make_world(k, d, rho, seed)
    rng = np.random.default_rng(150_000 + seed)
    Xtr, Xc = rng.normal(size=(n_train, d)), rng.normal(size=(n_cal, d))
    clf = LogisticRegression(max_iter=2000).fit(Xtr, draw_labels(world, Xtr, rng))
    cp = SplitConformal("lac", ensure_nonempty=True).calibrate(clf.predict_proba(Xc), draw_labels(world, Xc, rng))
    return world, clf, cp, rng


def _part_propensity(raw, s, cfg):
    k, d, alpha, scale = cfg["k"], cfg["d"], cfg["alpha"], cfg["scale"]
    world, clf, cp, _ = _setup(s, k, d, cfg["rho"], 800, 400)
    pbar_hat = price_seasons(world, 20, np.random.default_rng(160_000 + s)).mean(axis=0)
    _, Pe, _, be, se, te, _ = _contexts(world, clf, cp, pbar_hat, 20_000, np.random.default_rng(161_000 + s), d, alpha, scale)
    pol_e = _policies(world, pbar_hat, Pe, be, se, k)
    targets = ("top1", "set_belief", "uniform_set")
    truth = {t: float((pol_e[t] * te).sum(axis=1).mean()) for t in targets}
    for temp in cfg["temps"]:
        for n_log in cfg["log_sizes"]:
            g = np.random.default_rng(162_000 + s * 31 + n_log + int(temp * 10_000))
            X, P, shat, belief, sets, _, supp = _contexts(world, clf, cp, pbar_hat, n_log, g, d, alpha, scale)
            b_true = _logging_probs(belief, sets, temp, cfg["eps"])
            actions = np.array([g.choice(k, p=b_true[i]) for i in range(n_log)])
            sid = np.arange(n_log) // cfg["season"]
            prices = price_seasons(world, int(sid.max()) + 1, g)[sid]
            eps_y = np.exp(world["sig_y"] * g.normal(size=(n_log, k)) - 0.5 * world["sig_y"] ** 2)
            r = ((world["ymax"] * supp ** world["kappa"] * eps_y * prices - world["cost"]) / scale)[np.arange(n_log), actions]
            half = (n_log // 2) // cfg["season"] * cfg["season"]
            folds = [(np.arange(half), np.arange(half, n_log)), (np.arange(half, n_log), np.arange(half))]
            pol = _policies(world, pbar_hat, P, belief, sets, k)
            ph = _phi(shat)
            est = {t: {(e, pm): [] for e in ("ips", "snips", "dr") for pm in ("true", "estimated", "estimated_flexible", "uniform_in_set")} for t in targets}
            for fit_idx, ev_idx in folds:
                model = ArmwiseRidge(k, ph.shape[-1], 1.0)
                for i in fit_idx:
                    model.observe(int(actions[i]), ph[i, actions[i]], float(r[i]))
                model.flush()
                qhat = np.einsum("nkd,kd->nk", ph[ev_idx], model.theta())
                b_est = ope.estimate_propensities(belief[fit_idx], actions[fit_idx], belief[ev_idx], sets[ev_idx], k, min_prob=cfg["min_prob"])
                b_flex = ope.estimate_propensities(belief[fit_idx], actions[fit_idx], belief[ev_idx], sets[ev_idx], k, min_prob=cfg["min_prob"], model="gbt")
                b_uni = sets[ev_idx] / sets[ev_idx].sum(axis=1, keepdims=True)
                for pm, B in (("true", b_true[ev_idx]), ("estimated", b_est), ("estimated_flexible", b_flex), ("uniform_in_set", b_uni)):
                    bl = B[np.arange(len(ev_idx)), actions[ev_idx]]
                    for t in targets:
                        e_ = ope.estimate_all(pol[t][ev_idx], qhat, r[ev_idx], actions[ev_idx], bl, clip=cfg["clip"])
                        for e in ("ips", "snips", "dr"):
                            est[t][(e, pm)].append(e_[e])
            for t in targets:
                for (e, pm), v in est[t].items():
                    raw.setdefault(f"propensity/temp{temp}/n{n_log}/{t}/{e}/{pm}", []).append({"err": float(np.mean(v) - truth[t]) if np.isfinite(v).all() else float("nan")})


def _part_propensity_ablation(raw, s, cfg):
    """Isolate why the boosted-tree propensity breaks IPS: same logs as ``_part_propensity`` (cross-fitted), propensity learner x probability floor, plus
    E[w] (should be 1 under a correct propensity) and the log ratio of estimated to true propensity on the taken action."""
    k, d, alpha, scale = cfg["k"], cfg["d"], cfg["alpha"], cfg["scale"]
    world, clf, cp, _ = _setup(s, k, d, cfg["rho"], 800, 400)
    pbar_hat = price_seasons(world, 20, np.random.default_rng(160_000 + s)).mean(axis=0)
    _, Pe, _, be, se, te, _ = _contexts(world, clf, cp, pbar_hat, 20_000, np.random.default_rng(161_000 + s), d, alpha, scale)
    pol_e = _policies(world, pbar_hat, Pe, be, se, k)
    targets = ("top1", "set_belief", "uniform_set")
    truth = {t: float((pol_e[t] * te).sum(axis=1).mean()) for t in targets}
    n_log = cfg["log_sizes"][-1]
    for temp in cfg["temps"]:
        g = np.random.default_rng(162_000 + s * 31 + n_log + int(temp * 10_000))
        X, P, shat, belief, sets, _, supp = _contexts(world, clf, cp, pbar_hat, n_log, g, d, alpha, scale)
        b_true = _logging_probs(belief, sets, temp, cfg["eps"])
        actions = np.array([g.choice(k, p=b_true[i]) for i in range(n_log)])
        sid = np.arange(n_log) // cfg["season"]
        prices = price_seasons(world, int(sid.max()) + 1, g)[sid]
        eps_y = np.exp(world["sig_y"] * g.normal(size=(n_log, k)) - 0.5 * world["sig_y"] ** 2)
        r = ((world["ymax"] * supp ** world["kappa"] * eps_y * prices - world["cost"]) / scale)[np.arange(n_log), actions]
        half = (n_log // 2) // cfg["season"] * cfg["season"]
        folds = [(np.arange(half), np.arange(half, n_log)), (np.arange(half, n_log), np.arange(half))]
        pol = _policies(world, pbar_hat, P, belief, sets, k)
        ph = _phi(shat)
        arms = [("true", None, None)] + [(f"{m}_floor{f:g}", m, f) for m in ("logit", "gbt", "gbt_reg", "gbt_cal") for f in cfg["floors"]]
        est = {t: {(e, a[0]): [] for e in ("ips", "snips", "dr") for a in arms} for t in targets}
        diag = {(a[0], q): [] for a in arms for q in ("log_ratio", "mean_w_set_belief")}
        for fit_idx, ev_idx in folds:
            model = ArmwiseRidge(k, ph.shape[-1], 1.0)
            for i in fit_idx:
                model.observe(int(actions[i]), ph[i, actions[i]], float(r[i]))
            model.flush()
            qhat = np.einsum("nkd,kd->nk", ph[ev_idx], model.theta())
            rows = np.arange(len(ev_idx))
            for name, m, f in arms:
                B = b_true[ev_idx] if m is None else ope.estimate_propensities(belief[fit_idx], actions[fit_idx], belief[ev_idx], sets[ev_idx], k, min_prob=f, model=m)
                bl = B[rows, actions[ev_idx]]
                if m is not None:
                    diag[(name, "log_ratio")].append(float(np.mean(np.abs(np.log(bl / b_true[ev_idx][rows, actions[ev_idx]])))))
                diag[(name, "mean_w_set_belief")].append(float(np.mean(pol["set_belief"][ev_idx][rows, actions[ev_idx]] / bl)))
                for t in targets:
                    e_ = ope.estimate_all(pol[t][ev_idx], qhat, r[ev_idx], actions[ev_idx], bl, clip=cfg["clip"])
                    for e in ("ips", "snips", "dr"):
                        est[t][(e, name)].append(e_[e])
        for t in targets:
            for (e, name), v in est[t].items():
                raw.setdefault(f"propensity_ablation/temp{temp}/n{n_log}/{t}/{e}/{name}", []).append({"err": float(np.mean(v) - truth[t]) if np.isfinite(v).all() else float("nan")})
        for (name, q), v in diag.items():
            if v:
                raw.setdefault(f"propensity_diag/temp{temp}/n{n_log}/{name}/{q}", []).append({"value": float(np.mean(v))})


def _price_path(world, n_seasons, switch, rng):
    """Season prices; after ``switch`` crop c follows the price process (level and noise) of crop perm[c]: a market regime change."""
    P = price_seasons(world, n_seasons, rng)
    perm = np.random.default_rng(171_000).permutation(world["k"])
    out = P.copy()
    out[switch:] = P[switch:][:, perm]
    return out, world["pbar"][perm]


def _part_bandit(raw, s, cfg, mode):
    k, d, alpha, scale, horizon, season = cfg["k"], cfg["d"], cfg["alpha"], cfg["scale"], cfg["horizon"], cfg["season"]
    world, clf, cp, rng = _setup(s, k, d, cfg["rho"], 800, 400)
    X = rng.normal(size=(horizon, d))
    P = clf.predict_proba(X)
    sets = cp.predict_sets(P, alpha)
    supp = suitability(world, X)
    shat = P / P.max(axis=1, keepdims=True)
    n_seasons = int(np.ceil(horizon / season))
    switch = n_seasons // 2
    if mode == "drift":
        prices, pbar_after = _price_path(world, n_seasons, switch, rng)
    else:
        prices, pbar_after = price_seasons(world, n_seasons, rng), world["pbar"]
    sid = np.arange(horizon) // season
    pbar_t = np.where((sid >= switch)[:, None], pbar_after[None, :], world["pbar"][None, :]) if mode == "drift" else np.tile(world["pbar"], (horizon, 1))
    true_mean = world["ymax"] * supp ** world["kappa"] * pbar_t - world["cost"]
    eps_y = np.exp(world["sig_y"] * rng.normal(size=(horizon, k)) - 0.5 * world["sig_y"] ** 2)
    realised = world["ymax"] * supp ** world["kappa"] * eps_y * prices[sid] - world["cost"]
    best = true_mean.max(axis=1)
    if mode == "drift":
        specs = {f"linucb_set_discount{dc}": (dc, "taken") for dc in cfg["discounts"]}
        specs.update({f"linucb_menu_discount{dc}": (dc, "menu") for dc in cfg["discounts"] if dc < 1.0})              # forgetting WITHOUT the conformal restriction
        specs["static_top1"] = None
        specs["static_price_only"] = "price_only"
        comps = [1.0]
    else:
        specs = {"linucb_set_naive_recommended": (1.0, "recommended"), "linucb_set_taken": (1.0, "taken"), "static_top1": None}
        comps = cfg["compliances"]
    for c in comps:
        for name, spec in specs.items():
            if spec is None:
                rec = P.argmax(axis=1)
            elif spec == "price_only":                                    # a profit-aware recommender that ignores agronomic suitability (price x potential yield - cost)
                rec = np.full(horizon, int(np.argmax(world["ymax"] * world["pbar"] - world["cost"])))
            else:
                dc, attr = spec
                use_set = attr != "menu"
                attr = "taken" if attr == "menu" else attr
                lrn = LinUCB(k, 3, cfg["beta"])
                lrn.model.discount = dc
                rec = np.empty(horizon, dtype=int)
                gl = np.random.default_rng(173_000 + s)
                for t in range(horizon):
                    phi = _features(shat[t])
                    a = lrn.choose(phi, sets[t] if use_set else None)
                    rec[t] = a
                    taken = a if (mode == "drift" or gl.random() < c) else int(gl.integers(k))
                    arm = a if attr == "recommended" else taken
                    lrn.model.observe(arm, phi[arm], realised[t, taken] / scale)
                    if (t + 1) % season == 0:
                        lrn.model.flush()
            reg = best - true_mean[np.arange(horizon), rec]
            q = horizon * 3 // 4
            post = slice(switch * season, switch * season + horizon // 4)
            key = f"{mode}/{name}" if mode == "drift" else f"{mode}/c{c}/{name}"
            raw.setdefault(key, []).append({"regret_last_quarter": float(reg[q:].mean()), "regret_post_change_quarter": float(reg[post].mean()),
                                            "cum_regret": float(reg.sum()), "infeasible_choice_share": float((~sets[np.arange(horizon), rec]).mean())})


def _part_cost_rank(raw, s, cfg):
    k, d, alpha = cfg["k"], cfg["d"], cfg["alpha"]
    world, clf, cp, rng = _setup(s, k, d, cfg["rho"], 1500, 500)
    X = rng.normal(size=(cfg["n_units"], d))
    sets = cp.predict_sets(clf.predict_proba(X), alpha)
    supp = suitability(world, X)
    base_world = dict(world)
    R0 = true_return_scenarios({**base_world, "cost": np.zeros(k)}, supp, 300, rng)                 # revenue scenarios (S, n, K)
    mults = cfg["multipliers"]
    scores = {m: mean_cvar_score(R0 - m * world["cost"], 0.5, 0.1, axis=0) for m in mults}
    choice = {m: choose_in_set(scores[m], sets) for m in mults}
    ref = choice[1.0]
    for m in mults:
        taus = []
        for i in range(0, cfg["n_units"], 4):
            allowed = np.flatnonzero(sets[i])
            if len(allowed) >= 3:
                taus.append(kendalltau(scores[1.0][i, allowed], scores[m][i, allowed])[0])
        raw.setdefault(f"cost_rank/multiplier{m}", []).append({"same_choice_as_multiplier1": float((choice[m] == ref).mean()),
                                                              "mean_kendall_tau_in_set": float(np.nanmean(taus))})


def run(seed: int = 0, n_repeats: int = 10, parts=("propensity", "drift", "compliance", "cost_rank"), k: int = 8, d: int = 6, alpha: float = 0.1,
        rho: float = 0.5, scale: float = 100.0, eps: float = 0.1, temps=(0.05,), log_sizes=(2000, 8000), season: int = 50, min_prob: float = 0.02,
        clip: float = 20.0, horizon: int = 3000, beta: float = 1.0, discounts=(1.0, 0.9, 0.7), compliances=(1.0, 0.6, 0.3),
        multipliers=(0.6, 0.8, 1.0, 1.2, 1.6), n_units: int = 400, floors=(0.02, 0.05, 0.1)) -> dict:
    cfg = dict(k=k, d=d, alpha=alpha, rho=rho, scale=scale, eps=eps, temps=temps, log_sizes=log_sizes, season=season, min_prob=min_prob, clip=clip,
               horizon=horizon, beta=beta, discounts=discounts, compliances=compliances, multipliers=multipliers, n_units=n_units, floors=tuple(floors))
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        if "propensity" in parts:
            _part_propensity(raw, s, cfg)
        if "propensity_ablation" in parts:
            _part_propensity_ablation(raw, s, cfg)
        if "drift" in parts:
            _part_bandit(raw, s, cfg, "drift")
        if "compliance" in parts:
            _part_bandit(raw, s, cfg, "compliance")
        if "cost_rank" in parts:
            _part_cost_rank(raw, s, cfg)
    results: dict = {}
    for key, vals in raw.items():
        if key.startswith("propensity_diag"):
            results[key] = {"value": stats.mean_ci([v["value"] for v in vals])}
        elif key.startswith("propensity"):
            errs = np.array([v["err"] for v in vals], dtype=float)
            ok = errs[np.isfinite(errs)]
            results[key] = {"bias": stats.mean_ci(ok) if len(ok) >= 2 else None, "rmse": float(np.sqrt(np.mean(ok ** 2))) if len(ok) else float("nan"), "n_defined": int(len(ok))}
        else:
            results[key] = {m: stats.mean_ci([v[m] for v in vals]) for m in vals[0]}
    return {"protocol": {"world": "synthetic (exp_economics.make_world)", "parts": list(parts), "repeats": n_repeats, "horizon": horizon, "season": season,
                         "temps": list(temps), "log_sizes": list(log_sizes), "discounts": list(discounts), "compliances": list(compliances),
                         "multipliers": list(multipliers), "min_prob": min_prob,
                         "note": "propensity bias = estimate - analytic policy value (scaled return); drift = mean price levels permuted at mid-horizon; compliance regret measured on the recommendation"},
            "results": results}
