"""Paper 4, second batch (SYNTHETIC economy, ``exp_economics.make_world``). Three parts, each a gap listed in docs/33:

  drift        Non-stationary prices handled by (a) geometric discounting, (b) a SLIDING WINDOW of the last W seasons (SW-LinUCB style), (c) an oracle that resets
               at the true change point, against the static classifier; run on the drifting economy (mean prices permuted at mid-horizon) AND on a stationary
               control so that the price of forgetting is reported, not only its benefit. Set-restricted throughout.
  confounded   Compliance with a HIDDEN confounder. A hidden farmer factor z_i shifts the realised return of crop c by hid * gamma_c * z_i, and farmers who ignore the advice plant
               argmax_c(Gumbel + sel * gamma_c * z_i): the crop they take is correlated with the unobserved reward shifter. 'taken' learning (the arm planted)
               is selection-biased; 'itt' learning (attribute the realised return to the RECOMMENDED arm, i.e. an intention-to-treat estimate) is not biased in
               its ranking but dilutes the signal by the compliance rate. hid = 0 is the unconfounded control (random deviation: taken learning is then
               unbiased). Regret is always measured on the recommendation, against the agronomic expected return.
  ope_more     More off-policy evaluators on the logged data of ``exp_paper4_extras``: Switch-DR and DR with optimistic shrinkage next to IPS / SNIPS / DR under the
               true, a logistic and a boosted-tree propensity, AND off-policy evaluation of the lower-tail CVaR of the per-decision return
               (self-normalised importance-weighted quantile; truth by Monte Carlo on a large fresh sample), against the naive 'CVaR of the logged rewards'.
  detector     (docs/41) A change detector instead of a fixed forgetting rate: CUSUM on the standardised season-mean absolute prediction error of the set-restricted LinUCB;
               on an alarm the learner is reset. Run on the drifting and the stationary economy (false alarms, detection delay, regret) next to no forgetting, discount 0.95 and
               the oracle reset. Thresholds are fixed a priori (h = 4, 8; slack 0.5; 8 seasons of burn-in, 10 of calibration after every reset), not tuned.
  cvar_ci      (docs/41) Season-clustered bootstrap percentile intervals for the importance-weighted lower-tail CVaR: coverage of the Monte-Carlo truth and mean width.
"""

from __future__ import annotations

import numpy as np

from . import ope, stats
from .bandit import ArmwiseRidge, LinUCB, SlidingWindowRidge
from .exp_bandit import _features
from .exp_economics import price_seasons, suitability
from .exp_ope import _contexts, _logging_probs, _phi, _policies
from .exp_paper4_extras import _price_path, _setup

TARGETS = ("top1", "set_belief", "uniform_set")


def _learner(spec, k: int, beta: float):
    kind, val = spec
    lrn = LinUCB(k, 3, beta)
    if kind == "window":
        lrn.model = SlidingWindowRidge(k, 3, 1.0, window=val)
    elif kind == "discount":
        lrn.model.discount = val
    return lrn


def _bandit_world(s: int, cfg: dict, drift: bool) -> dict:
    k, d, season, horizon = cfg["k"], cfg["d"], cfg["season"], cfg["horizon"]
    world, clf, cp, rng = _setup(s, k, d, cfg["rho"], 800, 400)
    X = rng.normal(size=(horizon, d))
    P = clf.predict_proba(X)
    sets = cp.predict_sets(P, cfg["alpha"])
    supp = suitability(world, X)
    n_seasons = int(np.ceil(horizon / season))
    switch = n_seasons // 2
    if drift:
        prices, pbar_after = _price_path(world, n_seasons, switch, rng)
    else:
        prices, pbar_after = price_seasons(world, n_seasons, rng), world["pbar"]
    sid = np.arange(horizon) // season
    pbar_t = np.where((sid >= switch)[:, None], pbar_after[None, :], world["pbar"][None, :])
    true_mean = world["ymax"] * supp ** world["kappa"] * pbar_t - world["cost"]
    eps_y = np.exp(world["sig_y"] * rng.normal(size=(horizon, k)) - 0.5 * world["sig_y"] ** 2)
    realised = world["ymax"] * supp ** world["kappa"] * eps_y * prices[sid] - world["cost"]
    return {"world": world, "P": P, "sets": sets, "shat": P / P.max(axis=1, keepdims=True), "true_mean": true_mean, "realised": realised,
            "best": true_mean.max(axis=1), "switch": switch, "rng": rng}


def _part_drift(raw: dict, s: int, cfg: dict) -> None:
    horizon, season, k, scale = cfg["horizon"], cfg["season"], cfg["k"], cfg["scale"]
    specs = {f"discount{dc:g}": ("discount", dc) for dc in cfg["discounts"]}
    specs.update({f"window{w}": ("window", w) for w in cfg["windows"]})
    specs["oracle_reset"] = ("oracle_reset", None)
    specs["static_top1"] = None
    for mode, drift in (("drift", True), ("stationary", False)):
        W = _bandit_world(s, cfg, drift)
        rows = np.arange(horizon)
        for name, spec in specs.items():
            if spec is None:
                rec = W["P"].argmax(axis=1)
            else:
                lrn = _learner(("discount", 1.0) if spec[0] == "oracle_reset" else spec, k, cfg["beta"])
                rec = np.empty(horizon, dtype=int)
                for t in range(horizon):
                    if spec[0] == "oracle_reset" and drift and t == W["switch"] * season:
                        lrn = _learner(("discount", 1.0), k, cfg["beta"])
                    phi = _features(W["shat"][t])
                    a = lrn.choose(phi, W["sets"][t])
                    rec[t] = a
                    lrn.model.observe(a, phi[a], W["realised"][t, a] / scale)
                    if (t + 1) % season == 0:
                        lrn.model.flush()
            reg = W["best"] - W["true_mean"][rows, rec]
            post = slice(W["switch"] * season, W["switch"] * season + horizon // 4)
            raw.setdefault(f"drift/{mode}/{name}", []).append({"regret_last_quarter": float(reg[horizon * 3 // 4:].mean()),
                                                               "regret_post_change_quarter": float(reg[post].mean()), "cum_regret": float(reg.sum())})


def _part_confounded(raw: dict, s: int, cfg: dict) -> None:
    horizon, season, k, scale = cfg["horizon"], cfg["season"], cfg["k"], cfg["scale"]
    W = _bandit_world(s, cfg, False)
    g = np.random.default_rng(175_000 + s)
    gamma = g.normal(size=k)
    gamma = gamma / gamma.std()
    z = g.normal(size=horizon)
    gumbel = g.gumbel(size=(horizon, k))
    follow = g.random(horizon)
    unit = float(W["true_mean"].std())
    rows = np.arange(horizon)
    zg = np.outer(z, gamma)
    dev = np.argmax(gumbel + cfg["select"] * zg, axis=1)
    for hid in cfg["hid"]:
        realised = W["realised"] + hid * unit * zg
        for c in cfg["compliances"]:
            for name, attr in (("taken", "taken"), ("itt", "recommended"), ("static_top1", None)):
                if attr is None:
                    rec = W["P"].argmax(axis=1)
                else:
                    lrn = LinUCB(k, 3, cfg["beta"])
                    rec = np.empty(horizon, dtype=int)
                    for t in range(horizon):
                        phi = _features(W["shat"][t])
                        a = lrn.choose(phi, W["sets"][t])
                        rec[t] = a
                        taken = a if follow[t] < c else int(dev[t])
                        arm = a if attr == "recommended" else taken
                        lrn.model.observe(arm, phi[arm], realised[t, taken] / scale)
                        if (t + 1) % season == 0:
                            lrn.model.flush()
                reg = W["best"] - W["true_mean"][rows, rec]
                raw.setdefault(f"confounded/hid{hid:g}/c{c:g}/{name}", []).append(
                    {"regret_last_quarter": float(reg[horizon * 3 // 4:].mean()), "cum_regret": float(reg.sum())})


def _sample_actions(pi: np.ndarray, u: np.ndarray) -> np.ndarray:
    return np.minimum((pi.cumsum(axis=1) < u[:, None]).sum(axis=1), pi.shape[1] - 1)


def _part_ope_more(raw: dict, s: int, cfg: dict) -> None:
    k, d, alpha, scale, tau_c = cfg["k"], cfg["d"], cfg["alpha"], cfg["scale"], cfg["cvar_level"]
    world, clf, cp, _ = _setup(s, k, d, cfg["rho"], 800, 400)
    pbar_hat = price_seasons(world, 20, np.random.default_rng(160_000 + s)).mean(axis=0)
    n_eval = cfg["n_eval"]
    _, Pe, _, be, se, te, suppe = _contexts(world, clf, cp, pbar_hat, n_eval, np.random.default_rng(161_000 + s), d, alpha, scale)
    pol_e = _policies(world, pbar_hat, Pe, be, se, k)
    ge = np.random.default_rng(181_000 + s)
    sid_e = np.arange(n_eval) // cfg["season"]
    prices_e = price_seasons(world, int(sid_e.max()) + 1, ge)[sid_e]
    eps_e = np.exp(world["sig_y"] * ge.normal(size=(n_eval, k)) - 0.5 * world["sig_y"] ** 2)
    full = (world["ymax"] * suppe ** world["kappa"] * eps_e * prices_e - world["cost"]) / scale
    u = ge.random(n_eval)
    truth_mean = {t: float((pol_e[t] * te).sum(axis=1).mean()) for t in TARGETS}
    truth_cvar = {t: ope.weighted_cvar(full[np.arange(n_eval), _sample_actions(pol_e[t], u)], np.ones(n_eval), tau_c) for t in TARGETS}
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
            mean_est: dict = {}
            cvar_est: dict = {}
            for fit_idx, ev_idx in folds:
                model = ArmwiseRidge(k, ph.shape[-1], 1.0)
                for i in fit_idx:
                    model.observe(int(actions[i]), ph[i, actions[i]], float(r[i]))
                model.flush()
                qhat = np.einsum("nkd,kd->nk", ph[ev_idx], model.theta())
                rows = np.arange(len(ev_idx))
                a_ev, r_ev = actions[ev_idx], r[ev_idx]
                props = {"true": b_true[ev_idx],
                         "logit": ope.estimate_propensities(belief[fit_idx], actions[fit_idx], belief[ev_idx], sets[ev_idx], k, min_prob=cfg["min_prob"]),
                         "gbt": ope.estimate_propensities(belief[fit_idx], actions[fit_idx], belief[ev_idx], sets[ev_idx], k, min_prob=cfg["min_prob"], model="gbt")}
                for pm, B in props.items():
                    bl = B[rows, a_ev]
                    for t in TARGETS:
                        pi = pol[t][ev_idx]
                        w = ope.importance_weights(pi, bl, a_ev)
                        ok = bool(np.isfinite(w).all())
                        nan = float("nan")
                        vals = {"ips": ope.ips(r_ev, w) if ok else nan, "snips": ope.snips(r_ev, w) if ok else nan,
                                "dr": ope.doubly_robust(pi, qhat, r_ev, a_ev, w) if ok else nan}
                        for tau in cfg["switch_taus"]:
                            vals[f"switch_dr{tau:g}"] = ope.switch_dr(pi, qhat, r_ev, a_ev, w, tau) if ok else nan
                        for lam in cfg["os_lams"]:
                            vals[f"dr_os{lam:g}"] = ope.dr_os(pi, qhat, r_ev, a_ev, w, lam) if ok else nan
                        for e, v in vals.items():
                            mean_est.setdefault((t, e, pm), []).append(v)
                        cv = {"cvar_snips": ope.weighted_cvar(r_ev, w, tau_c) if ok else nan,
                              "cvar_clip": ope.weighted_cvar(r_ev, np.minimum(w, cfg["clip"]), tau_c) if ok and w.sum() > 0 else nan}
                        for e, v in cv.items():
                            cvar_est.setdefault((t, e, pm), []).append(v)
            for (t, e, pm), v in mean_est.items():
                raw.setdefault(f"ope_more/temp{temp}/n{n_log}/{t}/{e}/{pm}", []).append({"err": float(np.mean(v) - truth_mean[t]) if np.isfinite(v).all() else float("nan")})
            for (t, e, pm), v in cvar_est.items():
                raw.setdefault(f"cvar_ope/temp{temp}/n{n_log}/{t}/{e}/{pm}", []).append({"err": float(np.mean(v) - truth_cvar[t]) if np.isfinite(v).all() else float("nan")})
            for t in TARGETS:                                              # naive baseline: ignore the policy, take the CVaR of the logged rewards
                raw.setdefault(f"cvar_ope/temp{temp}/n{n_log}/{t}/cvar_logged_naive/none", []).append({"err": float(ope.weighted_cvar(r, np.ones(len(r)), tau_c) - truth_cvar[t])})
            for t in TARGETS:
                raw.setdefault(f"cvar_truth/{t}", []).append({"value": float(truth_cvar[t])})


def _part_detector(raw: dict, s: int, cfg: dict) -> None:
    horizon, season, k, scale = cfg["horizon"], cfg["season"], cfg["k"], cfg["scale"]
    burn, calib, slack = cfg["det_burn"], cfg["det_calib"], cfg["det_slack"]
    specs = {f"detector_h{h:g}": ("detector", h) for h in cfg["det_h"]}
    specs.update({"discount0.95": ("discount", 0.95), "no_forgetting": ("discount", 1.0), "oracle_reset": ("oracle_reset", None)})
    for mode, drift in (("drift", True), ("stationary", False)):
        W = _bandit_world(s, cfg, drift)
        rows = np.arange(horizon)
        for name, spec in specs.items():
            lrn = _learner(("discount", 1.0) if spec[0] in ("detector", "oracle_reset") else spec, k, cfg["beta"])
            rec = np.empty(horizon, dtype=int)
            errs, ref, cusum, since, alarms = [], [], 0.0, 0, []
            mu = sd = 0.0
            for t in range(horizon):
                if spec[0] == "oracle_reset" and drift and t == W["switch"] * season:
                    lrn = _learner(("discount", 1.0), k, cfg["beta"])
                phi = _features(W["shat"][t])
                a = lrn.choose(phi, W["sets"][t])
                rec[t] = a
                if spec[0] == "detector":
                    errs.append(abs(W["realised"][t, a] / scale - float(lrn.model.mean_and_var(phi)[0][a])))
                lrn.model.observe(a, phi[a], W["realised"][t, a] / scale)
                if (t + 1) % season == 0:
                    lrn.model.flush()
                    if spec[0] == "detector":
                        e_s, errs, since = float(np.mean(errs)), [], since + 1
                        if since > burn + calib:
                            cusum = max(0.0, cusum + (e_s - mu) / sd - slack)
                            if cusum > spec[1]:
                                lrn = _learner(("discount", 1.0), k, cfg["beta"])
                                alarms.append(t // season)
                                ref, cusum, since = [], 0.0, 0
                        elif since > burn:
                            ref.append(e_s)
                            if since == burn + calib:
                                mu, sd = float(np.mean(ref)), max(float(np.std(ref, ddof=1)), 1e-6)
            reg = W["best"] - W["true_mean"][rows, rec]
            post = slice(W["switch"] * season, W["switch"] * season + horizon // 4)
            r = {"regret_last_quarter": float(reg[horizon * 3 // 4:].mean()), "regret_post_change_quarter": float(reg[post].mean()), "cum_regret": float(reg.sum())}
            if spec[0] == "detector":
                after = [a for a in alarms if a >= W["switch"]]
                r["n_alarms"] = float(len(alarms))
                r["false_alarms_before_change"] = float(sum(a < W["switch"] for a in alarms)) if drift else float(len(alarms))
                if drift:
                    r["detected_after_change"] = float(bool(after))
                    r["detection_delay_seasons"] = float(after[0] - W["switch"]) if after else float("nan")
            raw.setdefault(f"detector/{mode}/{name}", []).append(r)


def _part_cvar_ci(raw: dict, s: int, cfg: dict) -> None:
    k, d, alpha, scale, tau_c = cfg["k"], cfg["d"], cfg["alpha"], cfg["scale"], cfg["cvar_level"]
    world, clf, cp, _ = _setup(s, k, d, cfg["rho"], 800, 400)
    pbar_hat = price_seasons(world, 20, np.random.default_rng(160_000 + s)).mean(axis=0)
    n_eval = cfg["n_eval"]
    _, Pe, _, be, se, _, suppe = _contexts(world, clf, cp, pbar_hat, n_eval, np.random.default_rng(161_000 + s), d, alpha, scale)
    pol_e = _policies(world, pbar_hat, Pe, be, se, k)
    ge = np.random.default_rng(181_000 + s)
    sid_e = np.arange(n_eval) // cfg["season"]
    prices_e = price_seasons(world, int(sid_e.max()) + 1, ge)[sid_e]
    eps_e = np.exp(world["sig_y"] * ge.normal(size=(n_eval, k)) - 0.5 * world["sig_y"] ** 2)
    full = (world["ymax"] * suppe ** world["kappa"] * eps_e * prices_e - world["cost"]) / scale
    u = ge.random(n_eval)
    truth = {t: ope.weighted_cvar(full[np.arange(n_eval), _sample_actions(pol_e[t], u)], np.ones(n_eval), tau_c) for t in TARGETS}
    temp = cfg["temps"][0]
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
        b_logit = np.zeros_like(b_true)
        for fit_idx, ev_idx in folds:
            b_logit[ev_idx] = ope.estimate_propensities(belief[fit_idx], actions[fit_idx], belief[ev_idx], sets[ev_idx], k, min_prob=cfg["min_prob"])
        pol = _policies(world, pbar_hat, P, belief, sets, k)
        rows = np.arange(n_log)
        seasons = np.unique(sid)
        members = [np.flatnonzero(sid == q) for q in seasons]
        gb = np.random.default_rng(190_000 + s)
        for pm, B in (("true", b_true), ("logit", b_logit)):
            bl = B[rows, actions]
            for t in TARGETS:
                w = ope.importance_weights(pol[t], bl, actions)
                if not np.isfinite(w).all():
                    continue
                est = ope.weighted_cvar(r, w, tau_c)
                boots = []
                for _ in range(cfg["n_boot"]):
                    idx = np.concatenate([members[j] for j in gb.integers(0, len(members), len(members))])
                    boots.append(ope.weighted_cvar(r[idx], w[idx], tau_c))
                lo, hi = np.quantile(boots, [0.025, 0.975])
                raw.setdefault(f"cvar_ci/n{n_log}/{t}/{pm}", []).append({"covered": float(lo <= truth[t] <= hi), "width": float(hi - lo), "error": float(est - truth[t])})


def run(seed: int = 0, n_repeats: int = 20, parts=("drift", "confounded", "ope_more"), k: int = 8, d: int = 6, alpha: float = 0.1, rho: float = 0.5,
        scale: float = 100.0, horizon: int = 3000, season: int = 50, beta: float = 1.0, discounts=(1.0, 0.95, 0.9, 0.8, 0.7), windows=(5, 10, 20),
        hid=(0.0, 0.5, 1.0), select: float = 2.0, compliances=(1.0, 0.6, 0.3), eps: float = 0.1, temps=(0.05,), log_sizes=(2000, 8000),
        min_prob: float = 0.02, clip: float = 20.0, switch_taus=(5.0, 20.0), os_lams=(5.0, 20.0), cvar_level: float = 0.1, n_eval: int = 20_000, det_h=(4.0, 8.0), det_burn: int = 8, det_calib: int = 10, det_slack: float = 0.5, n_boot: int = 200) -> dict:
    cfg = dict(k=k, d=d, alpha=alpha, rho=rho, scale=scale, horizon=horizon, season=season, beta=beta, discounts=tuple(discounts), windows=tuple(windows),
               hid=tuple(hid), select=select, compliances=tuple(compliances), eps=eps, temps=tuple(temps), log_sizes=tuple(log_sizes), min_prob=min_prob,
               clip=clip, switch_taus=tuple(switch_taus), os_lams=tuple(os_lams), cvar_level=cvar_level, n_eval=n_eval, det_h=tuple(det_h), det_burn=det_burn, det_calib=det_calib, det_slack=det_slack, n_boot=n_boot)
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        if "drift" in parts:
            _part_drift(raw, s, cfg)
        if "confounded" in parts:
            _part_confounded(raw, s, cfg)
        if "ope_more" in parts:
            _part_ope_more(raw, s, cfg)
        if "detector" in parts:
            _part_detector(raw, s, cfg)
        if "cvar_ci" in parts:
            _part_cvar_ci(raw, s, cfg)
    results: dict = {}
    for key, vals in raw.items():
        if key.startswith(("ope_more", "cvar_ope")):
            errs = np.array([v["err"] for v in vals], dtype=float)
            ok = errs[np.isfinite(errs)]
            results[key] = {"bias": stats.mean_ci(ok) if len(ok) >= 2 else None, "rmse": float(np.sqrt(np.mean(ok ** 2))) if len(ok) else float("nan"), "n_defined": int(len(ok))}
        else:
            results[key] = {m: stats.mean_ci([v[m] for v in vals]) for m in vals[0]}
    return {"protocol": {"world": "synthetic (exp_economics.make_world)", "parts": list(parts), "repeats": n_repeats, "horizon": horizon, "season": season,
                         "discounts": list(discounts), "windows_in_seasons": list(windows), "hidden_confounder_strength": list(hid), "deviation_selection": select,
                         "compliances": list(compliances), "temps": list(temps), "log_sizes": list(log_sizes), "switch_taus": list(switch_taus), "os_lams": list(os_lams),
                         "cvar_level": cvar_level, "min_prob": min_prob, "clip": clip, "detector": {"h": list(det_h), "burn": det_burn, "calibration": det_calib, "slack": det_slack}, "bootstrap_resamples": n_boot,
                         "note": ("regret is measured on the recommendation against the agronomic expected return; confounded: hidden return shifter hid*gamma_c*z_i with deviation "
                                  "argmax(Gumbel+sel*gamma_c*z_i); ope bias = estimate - truth (mean: analytic policy value; CVaR: Monte-Carlo on a fresh sample), returns scaled")},
            "results": results}
