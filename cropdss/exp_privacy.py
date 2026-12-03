"""Privacy cost and leakage audit for federated yield-change forecasting on the REAL Manipur panel (nine districts as clients).

Setting = ``exp_federated`` temporal_late (train <= 2014, test 2017-18). Arms: central ridge, FedAvg, DP-FedAvg at target epsilons (client-level,
delta = 1e-5, all nine clients every round: no sampling amplification) and a POSITIVE CONTROL (unpruned decision tree, known to memorise).
Utility: MAE of log yield on the test years (all rows and fresh rows) against persistence. Leakage: loss-threshold membership AUC. Members and
non-members are an EXCHANGEABLE random split of the same districts' rows of years <= train_end (``member_share`` of them train, the rest are held out):
a model that learned nothing (persistence) must then give AUC 0.5, which the experiment checks. (A first version used later years as non-members;
the shift in difficulty alone gave a null AUC of 0.34, so that design was discarded.)
"""

from __future__ import annotations

import warnings

import numpy as np
from sklearn.tree import DecisionTreeRegressor

from . import dp, real_apy, stats
from . import federated as fl
from .exp_federated import CAT, _standardise, build_matrix


def run(csv_path, state: str = "Manipur", seed: int = 0, n_repeats: int = 10, era=(2008, 2018), train_end: int = 2014, member_share: float = 0.5,
        test_years=(2017, 2018), rounds: int = 30, epochs: int = 2, lr: float = 0.05, lam: float = 0.01, batch: int = 32, delta: float = 1e-5,
        epsilons=(2.0, 8.0, 32.0), clip_quantile: float = 0.9) -> dict:
    warnings.filterwarnings("ignore")
    df = real_apy.encode(real_apy.add_lag_features(real_apy.clean_panel(real_apy.load_panel(csv_path, state))))
    df = df[(df["year0"] >= era[0]) & (df["year0"] <= era[1])].reset_index(drop=True)
    cols = {c: sorted(df[c].unique()) for c in CAT}
    X0, y0 = build_matrix(df, cols)
    fresh = ~df["carry"].to_numpy(bool)
    yr, dist = df["year0"].to_numpy(), df["district"].to_numpy()
    districts = sorted(df["district"].unique())
    pool = np.flatnonzero(yr <= train_end)
    te = np.isin(yr, test_years)
    out: dict = {}
    clips, sig = [], {}
    for rep in range(n_repeats):
        s = seed + rep
        g = np.random.default_rng(1000 + s)
        mem_mask = np.zeros(len(df), dtype=bool)
        for d in districts:
            idx = pool[dist[pool] == d]
            mem_mask[g.choice(idx, size=int(round(member_share * len(idx))), replace=False)] = True
        nm_mask = np.zeros(len(df), dtype=bool)
        nm_mask[pool] = ~mem_mask[pool]
        Xs_mem, (Xs_all,) = _standardise(X0[mem_mask], [X0])
        cl = [(Xs_all[mem_mask & (dist == d)], y0[mem_mask & (dist == d)]) for d in districts]
        n_params = Xs_all.shape[1]

        def metrics(pred_fn, tag, mem_mask=mem_mask, nm_mask=nm_mask, Xs_all=Xs_all, rep=rep):
            e_te = np.abs(pred_fn(Xs_all[te]) - y0[te])
            l_mem = np.abs(pred_fn(Xs_all[mem_mask]) - y0[mem_mask])
            l_non = np.abs(pred_fn(Xs_all[nm_mask]) - y0[nm_mask])
            mia = dp.membership_auc(l_mem, l_non, n_boot=100, seed=seed + rep)
            return {"mae": float(e_te.mean()), "mae_fresh": float(e_te[fresh[te]].mean()), "auc": mia["auc"], "advantage": mia["advantage"],
                    "train_mae": float(l_mem.mean()), "nonmember_mae": float(l_non.mean())}

        out.setdefault("persistence", []).append(metrics(lambda X: np.zeros(len(X)), "persistence"))
        wc = fl.ridge_fit(Xs_mem, y0[mem_mask], lam)
        out.setdefault("central", []).append(metrics(lambda X, w=wc: fl.predict(X, w), "central"))
        tree = DecisionTreeRegressor(random_state=s).fit(Xs_all[mem_mask], y0[mem_mask])
        out.setdefault("positive_control_tree", []).append(metrics(tree.predict, "tree"))
        norms, w = [], np.zeros(n_params)
        rng = np.random.default_rng(s)
        for _ in range(rounds):                                                  # clipping norm from a non-private pilot run
            loc = [fl.local_sgd(w, X, y, epochs, lr, lam, batch, rng) for X, y in cl]
            norms += [float(np.linalg.norm(wk - w)) for wk in loc]
            w = np.mean(loc, axis=0)
        clip = float(np.quantile(norms, clip_quantile))
        clips.append(clip)
        sig = {e: dp.sigma_for_epsilon(e, rounds, delta) for e in epsilons}
        w = fl.fedavg(cl, rounds, epochs, lr, lam, batch, seed=s)
        out.setdefault("fedavg", []).append(metrics(lambda X, w=w: fl.predict(X, w), "fedavg"))
        w = dp.dp_fedavg(cl, rounds, epochs, lr, lam, batch, clip=clip, sigma=0.0, seed=s)
        out.setdefault("fedavg_clipped_no_noise", []).append(metrics(lambda X, w=w: fl.predict(X, w), "clipped"))
        for e, sg in sig.items():
            w = dp.dp_fedavg(cl, rounds, epochs, lr, lam, batch, clip=clip, sigma=sg, seed=s)
            out.setdefault(f"dp_fedavg_eps{e:g}", []).append(metrics(lambda X, w=w: fl.predict(X, w), f"dp{e}"))
    keys = ("mae", "mae_fresh", "auc", "advantage", "train_mae", "nonmember_mae")
    summary = {a: {k: stats.mean_ci([r[k] for r in rs]) for k in keys} for a, rs in out.items()}
    clip_mean = float(np.mean(clips))
    for e, sg in sig.items():
        summary[f"dp_fedavg_eps{e:g}"].update({"epsilon": float(dp.epsilon(sg, rounds, delta)), "sigma": float(sg),
                                              "noise_std_on_average_update": float(sg * clip_mean / len(districts))})
    return {"protocol": {"state": state, "clients": districts, "rounds": rounds, "epochs": epochs, "lr": lr, "lam": lam, "batch": batch, "delta": delta,
                         "target_epsilons": list(epsilons), "mean_clip_norm": clip_mean, "clip_quantile": clip_quantile, "train_end": train_end,
                         "member_share": member_share, "test_years": list(test_years), "repeats": n_repeats,
                         "guarantee": "client-level (epsilon, delta)-DP, all clients every round, no sampling amplification; simulation only",
                         "attack": "loss-threshold membership inference; members/non-members = exchangeable random split of the training-period rows"},
            "results": summary}
