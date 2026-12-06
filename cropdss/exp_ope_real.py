"""Paper 4, real-reward replay: off-policy evaluation of crop-advice policies when the REWARDS are real district yields and only the logging is simulated.

This is a semi-synthetic benchmark in the usual "supervised data to bandit" sense, and it is NOT a field trial: the data contain no farmer decisions, prices or costs.
What is real: the reward of every crop that a district actually grew in a season. What is simulated: which of those crops the logged adviser picked.

Data: UPAg district-wise crop area, production and yield (``data/external/upag-cropwise-area-production-yield.csv``, 2013-14 to 2024-25).
Unit = (district, season, year). Actions = the K most frequent crops. The allowed set of a unit = the top-K crops grown there (at least ``min_allowed``).
Reward of crop a in unit u = yield(u, a) divided by the crop's median yield over the training years, clipped to [0, ``clip_rel``]: a dimensionless "relative yield".
It ignores price and cost. Because every allowed crop's reward is observed, the true value of ANY policy is known exactly:
    V(pi) = mean over test units of sum_a pi(a | u) r(u, a).

Time split: the reward model that defines the evaluated policies is fitted on the training years (up to ``train_last``); evaluation and logging use later years only.
Context features of a unit: the same district-season's relative yield of each crop in the previous year (missing -> 1, with an indicator), its mean relative yield over the
training years, the share of training years in which each crop was grown there, and a season one-hot.

Logging policy ("current practice"): with probability 1 - eps a softmax of ``beta`` x log(share of training years in which the crop was grown there) over the allowed crops, with
probability eps uniform over the allowed crops. Its propensities are known exactly.
Evaluated policies: ``greedy`` = softmax(q / 0.05) of a ridge reward model fitted on the training years (near-deterministic, low overlap), ``soft`` = softmax(q / 0.5) (high overlap),
``hist_best`` = the crop with the highest training-year mean in the district-season (deterministic).
Estimators: DM, IPS, SNIPS, clipped IPS, DR, Switch-DR, DR with shrinkage, with propensities ``true``, ``logit`` and ``gbt`` (cross-fitted by district folds). The reward model for DR/DM is
an arm-wise ridge fitted on the other district fold of the log. Reported over repeats (a new random log each time): bias, RMSE, effective sample size, and whether the estimated ordering
of ``greedy`` against ``hist_best`` matches the true ordering.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

from . import ope, stats

ESTS = ("dm", "ips", "snips", "ips_clip", "dr", "switch_dr", "dr_os")
TARGETS = ("greedy", "soft", "hist_best")
PROPS = ("true", "logit", "gbt")
SEASONS = ("Kharif", "Rabi", "Summer")


def load_units(csv_path, k: int = 8, min_allowed: int = 3, train_last: str = "2018-2019", clip_rel: float = 3.0) -> dict:
    d = pd.read_csv(csv_path)
    d = d[(d["yield"] > 0) & d["yield"].notna() & d["season"].isin(SEASONS)].copy()
    crops = list(d["crop_name"].value_counts().head(k).index)
    d = d[d["crop_name"].isin(crops)]
    d["y0"] = d["year"].str[:4].astype(int)
    train_year = int(train_last[:4])
    med = d[d["y0"] <= train_year].groupby("crop_name")["yield"].median()
    d["rel"] = np.clip(d["yield"] / d["crop_name"].map(med), 0.0, clip_rel)
    # one value per (district, season, year, crop): mean if a crop is listed twice
    g = d.groupby(["district_code", "season", "y0", "crop_name"])["rel"].mean().unstack("crop_name").reindex(columns=crops)
    R = g.to_numpy()
    idx = g.index.to_frame(index=False)
    keep = (~np.isnan(R)).sum(axis=1) >= min_allowed
    R, idx = R[keep], idx[keep].reset_index(drop=True)
    key = {(int(r.district_code), r.season, int(r.y0)): i for i, r in idx.iterrows()}
    prev = np.full_like(R, np.nan)
    for i, r in idx.iterrows():
        j = key.get((int(r.district_code), r.season, int(r.y0) - 1))
        if j is not None:
            prev[i] = R[j]
    train = (idx["y0"] <= train_year).to_numpy()
    # district-season history over the training years: mean relative yield and share of years grown
    hist_mean = np.full_like(R, np.nan)
    hist_share = np.zeros_like(R)
    grp = idx.assign(i=np.arange(len(idx)))[train].groupby(["district_code", "season"])["i"].apply(list)
    gm = {k_: v for k_, v in grp.items()}
    for i, r in idx.iterrows():
        rows = gm.get((r.district_code, r.season))
        if rows:
            blk = R[rows]
            with np.errstate(all="ignore"):
                hist_mean[i] = np.nanmean(blk, axis=0)
            hist_share[i] = (~np.isnan(blk)).mean(axis=0)
    allowed = ~np.isnan(R)
    pf = np.where(np.isnan(prev), 1.0, prev)
    hm = np.where(np.isnan(hist_mean), 1.0, hist_mean)
    season_oh = np.stack([(idx["season"] == s).to_numpy().astype(float) for s in SEASONS], axis=1)
    X = np.concatenate([pf, (~np.isnan(prev)).astype(float), hm, hist_share, season_oh], axis=1)
    return {"X": X, "R": np.where(allowed, R, 0.0), "allowed": allowed, "train": train, "district": idx["district_code"].to_numpy(), "year": idx["y0"].to_numpy(),
            "hist_share": hist_share, "hist_mean": hm, "crops": crops, "n_units": len(idx)}


def _softmax(s: np.ndarray, allowed: np.ndarray, temp: float) -> np.ndarray:
    z = np.where(allowed, s / temp, -np.inf)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def _fit_arms(X, R, allowed, rows, alpha: float = 10.0):
    """Arm-wise ridge for the relative yield of each crop, on the rows where that crop is allowed (here: observed)."""
    k = R.shape[1]
    mu = np.array([R[rows][allowed[rows, a], a].mean() if allowed[rows, a].any() else 1.0 for a in range(k)])
    models = []
    for a in range(k):
        m = rows[allowed[rows, a]]
        models.append(Ridge(alpha=alpha).fit(X[m], R[m, a]) if len(m) >= 5 else None)
    return models, mu


def _predict(models, mu, X):
    return np.stack([models[a].predict(X) if models[a] is not None else np.full(len(X), mu[a]) for a in range(len(mu))], axis=1)


def run(csv_path, seed: int = 0, n_repeats: int = 20, k: int = 8, min_allowed: int = 3, train_last: str = "2018-2019", clip_rel: float = 3.0,
        log_sizes=(500, 2000, 6000), eps: float = 0.1, beta: float = 1.0, clip: float = 20.0, switch_tau: float = 10.0, shrink_lam: float = 10.0) -> dict:
    D = load_units(csv_path, k, min_allowed, train_last, clip_rel)
    X, R, A, train = D["X"], D["R"], D["allowed"], D["train"]
    test = np.where(~train)[0]
    tr = np.where(train)[0]
    models, mu = _fit_arms(X, R, A, tr)
    q_all = _predict(models, mu, X)
    pi_all = {"greedy": _softmax(q_all, A, 0.05), "soft": _softmax(q_all, A, 0.5)}
    hb = np.where(A, D["hist_mean"], -np.inf).argmax(axis=1)
    pi_all["hist_best"] = np.eye(k)[hb]
    b_all = (1 - eps) * _softmax(np.log(D["hist_share"] + 0.05) * beta, A, 1.0) + eps * (A / A.sum(axis=1, keepdims=True))
    b_all = b_all / b_all.sum(axis=1, keepdims=True)
    truth = {t: float((pi_all[t][test] * R[test]).sum(axis=1).mean()) for t in TARGETS}
    logging_value = float((b_all[test] * R[test]).sum(axis=1).mean())
    raw: dict = {}
    for rep in range(n_repeats):
        g = np.random.default_rng(910_000 + seed + rep)
        for n_log in log_sizes:
            pick = g.choice(test, size=min(n_log, len(test)), replace=False)
            b = b_all[pick]
            actions = np.array([g.choice(k, p=b[i]) for i in range(len(pick))])
            r = R[pick, actions]
            dist = D["district"][pick]
            ud = np.unique(dist)
            half = set(g.permutation(ud)[: len(ud) // 2].tolist())
            fold_a = np.array([d_ in half for d_ in dist])
            folds = [(np.where(fold_a)[0], np.where(~fold_a)[0]), (np.where(~fold_a)[0], np.where(fold_a)[0])]
            res = {(t, p): {e: [] for e in (*ESTS, "ess")} for t in TARGETS for p in PROPS}
            for fit, ev in folds:
                # reward model on the fit half of the log (logged action only)
                qh = np.zeros((len(ev), k))
                for a in range(k):
                    m = fit[actions[fit] == a]
                    qh[:, a] = Ridge(alpha=10.0).fit(X[pick][m], r[m]).predict(X[pick][ev]) if len(m) >= 5 else (r[fit].mean() if len(fit) else 1.0)
                for p in PROPS:
                    if p == "true":
                        bl = b[ev, actions[ev]]
                    else:
                        bh = ope.estimate_propensities(X[pick][fit], actions[fit], X[pick][ev], A[pick][ev], k, model="logit" if p == "logit" else "gbt")
                        bl = bh[np.arange(len(ev)), actions[ev]]
                    for t in TARGETS:
                        pi = pi_all[t][pick][ev]
                        w = ope.importance_weights(pi, bl, actions[ev])
                        base = ope.estimate_all(pi, qh, r[ev], actions[ev], bl, clip=clip)
                        for e in ("dm", "ips", "snips", "ips_clip", "dr"):
                            res[(t, p)][e].append(base[e])
                        res[(t, p)]["switch_dr"].append(ope.switch_dr(pi, qh, r[ev], actions[ev], w, tau=switch_tau))
                        res[(t, p)]["dr_os"].append(ope.dr_os(pi, qh, r[ev], actions[ev], w, lam=shrink_lam))
                        res[(t, p)]["ess"].append(base["ess"])
            for (t, p), v in res.items():
                est = {e: float(np.mean(v[e])) for e in ESTS}
                raw.setdefault((n_log, p, t), []).append({**est, "ess": float(np.mean(v["ess"]))})
    out: dict = {}
    for (n_log, p, t), recs in raw.items():
        cell = {"true_value": truth[t], "ess": stats.mean_ci([r_["ess"] for r_ in recs])}
        for e in ESTS:
            err = np.array([r_[e] - truth[t] for r_ in recs])
            cell[e] = {"bias": stats.mean_ci(err), "rmse": float(np.sqrt(np.mean(err ** 2))), "rel_rmse": float(np.sqrt(np.mean(err ** 2)) / abs(truth[t]))}
        out[f"{n_log}/{p}/{t}"] = cell
    # decision check: does each estimator order greedy against hist_best correctly?
    order = {}
    for n_log in log_sizes:
        for p in PROPS:
            gr, hbs = raw[(n_log, p, "greedy")], raw[(n_log, p, "hist_best")]
            true_sign = np.sign(truth["greedy"] - truth["hist_best"])
            order[f"{n_log}/{p}"] = {e: float(np.mean([np.sign(a[e] - b_[e]) == true_sign for a, b_ in zip(gr, hbs, strict=True)])) for e in ESTS}
    return {"protocol": {"data": "UPAg district-wise crop area, production, yield; real rewards, simulated logging", "reward": "relative yield (yield / crop median over training years), clipped",
                         "crops": D["crops"], "n_units": D["n_units"], "n_train_units": int(train.sum()), "n_test_units": int(len(test)), "train_last": train_last,
                         "log_sizes": list(log_sizes), "eps": eps, "beta": beta, "clip": clip, "switch_tau": switch_tau, "shrink_lam": shrink_lam, "repeats": n_repeats,
                         "caveat": "semi-synthetic: real rewards, simulated logging; no prices, costs or farmer decisions"},
            "truth": truth, "logging_value": logging_value, "results": out, "order_correct": order}


__all__ = ["run", "load_units", "ESTS", "TARGETS", "PROPS"]
