"""Federated yield-change forecasting with ~700 NATURAL clients (all Indian districts of the DES panel) and client-level DP with client sampling.

Same target and features as ``exp_federated`` (log yield minus last year's log yield; persistence predicts 0; linear model), era 2008-2018, crops with at
least ``min_crop_rows`` rows, clients = districts with at least ``min_client_rows`` training rows. Two protocols:
  national_temporal   every client trains on years <= train_end (2014) and is tested on 2017-18. Arms: persistence, central ridge, local ridge (own rows only),
                      FedAvg (all clients), FedAvg with client sampling (``client_frac`` per round), FedAvg + local fine-tuning, DP-FedAvg with Poisson client
                      sampling q = ``client_frac`` at target epsilons (subsampled-Gaussian RDP accountant, delta fixed).
  transfer            the target state (Manipur) takes part in nothing: models are trained on all OTHER states' districts (<= train_end) and tested on the target
                      state's 2017-18 rows. Arms: persistence, target-local ridge (the target's own history), others-only central, others-only FedAvg,
                      others-only FedAvg + target fine-tuning, all-data central (others + target history).
Metrics: client-averaged MAE of log yield on all test rows and on FRESH rows (yield differs from last year's; administrative carry-forward flatters
persistence), the 90th-percentile client MAE, and the share of clients whose fresh MAE beats persistence. The clipping norm of DP-FedAvg is taken from a
non-private pilot run and is NOT charged to the privacy budget (a standard shortcut in simulations; a deployment needs a private clipping rule).
"""

from __future__ import annotations

import warnings

import numpy as np

from . import dp, real_apy, stats
from . import federated as fl
from .exp_federated import CAT, _standardise, build_matrix


def _client_metrics(w_of, Xs, y, fresh, test_idx, ante=None):
    """Per-client MAE for the test rows of each client, aligned to ``test_idx`` keys: all rows, ex-post fresh rows (target differs from last year's; SELECTED ON THE
    OUTCOME, so it penalises persistence by construction: reported only as a sensitivity) and ex-ante rows (last year's reported yield was not itself a copy:
    knowable at forecast time, so unbiased)."""
    ma, mf, mx = [], [], []
    for c, i in test_idx.items():
        e = np.abs(fl.predict(Xs[i], w_of(c)) - y[i])
        ma.append(float(e.mean()))
        mf.append(float(e[fresh[i]].mean()) if fresh[i].any() else float("nan"))
        mx.append(float(e[ante[i]].mean()) if ante is not None and ante[i].any() else float("nan"))
    return np.array(ma), np.array(mf), np.array(mx)


def _summary(ma, mf, mx, pers):
    """``pers`` = (all, fresh, ante) per-client persistence MAEs. beats_persistence_share is computed on ALL rows (the unbiased comparison)."""
    ok = np.isfinite(ma) & np.isfinite(pers[0])
    return {"mae": float(ma.mean()), "mae_exante": float(np.nanmean(mx)), "mae_fresh_expost": float(np.nanmean(mf)), "p90_all": float(np.nanquantile(ma, 0.9)),
            "beats_persistence_share": float((ma[ok] < pers[0][ok]).mean()) if ok.any() else float("nan"),
            "gain_over_persistence_all_pct": float(100 * (1 - ma.mean() / pers[0].mean())),
            "gain_over_persistence_exante_pct": float(100 * (1 - np.nanmean(mx) / np.nanmean(pers[2])))}


def run(csv_path, seed: int = 0, n_repeats: int = 5, era=(2008, 2018), train_end: int = 2014, test_years=(2017, 2018), min_crop_rows: int = 1500,
        min_client_rows: int = 30, min_test_rows: int = 5, rounds: int = 60, epochs: int = 2, lr: float = 0.05, lam: float = 0.01, batch: int = 32,
        client_frac: float = 0.1, finetune_epochs: int = 3, epsilons=(1.0, 4.0, 16.0), delta: float = 1e-5, clip_quantile: float = 0.9,
        target_state: str = "Manipur", clip_multipliers=(0.25, 0.5, 2.0), rolling_origins=(2010, 2011, 2012, 2013),
        parts=("national_temporal", "rolling", "transfer"), drop_year: bool = False) -> dict:
    warnings.filterwarnings("ignore")
    df = real_apy.encode(real_apy.add_lag_features(real_apy.clean_panel(real_apy.load_panel(csv_path, None))))
    df = df[(df["year0"] >= era[0]) & (df["year0"] <= era[1])]
    keep = df["crop"].value_counts()
    df = df[df["crop"].isin(keep[keep >= min_crop_rows].index)].reset_index(drop=True)
    cols = {c: sorted(df[c].unique()) for c in CAT}
    X0, y0 = build_matrix(df, cols)
    n_num = 6
    if drop_year:                                          # the calendar year is a linear trend that cannot extrapolate (docs/30): remove it
        X0, n_num = np.delete(X0, 5, axis=1), 5
    _std = lambda Xtr, lst: _standardise(Xtr, lst, n_num)  # noqa: E731
    fresh_all = ~df["carry"].to_numpy(bool)
    ante_all = ~df["prev_carry"].to_numpy(bool)
    yr, dist, state = df["year0"].to_numpy(), df["district"].to_numpy(), df["state"].to_numpy()
    n_params = X0.shape[1] + 1
    out: dict = {}
    info: dict = {"drop_year": bool(drop_year), "rows": int(len(df)), "districts": int(len(set(dist))), "crops": cols["crop"], "seasons": cols["season"], "n_params": int(n_params)}

    def add(proto, arm, d):
        out.setdefault(proto, {}).setdefault(arm, []).append(d)

    if "national_temporal" in parts:
        tr = yr <= train_end
        te = np.isin(yr, test_years)
        n_tr = {d: int((tr & (dist == d)).sum()) for d in set(dist)}
        n_te = {d: int((te & (dist == d)).sum()) for d in set(dist)}
        clients_ids = sorted(d for d in n_tr if n_tr[d] >= min_client_rows and n_te[d] >= min_test_rows)
        cset = set(clients_ids)
        in_c = np.array([d in cset for d in dist])
        Xs_tr, (Xs,) = _std(X0[tr & in_c], [X0])
        cl_idx = {d: np.flatnonzero(tr & (dist == d)) for d in clients_ids}
        test_idx = {d: np.flatnonzero(te & (dist == d)) for d in clients_ids}
        cl = [(Xs[cl_idx[d]], y0[cl_idx[d]]) for d in clients_ids]
        pos = {d: k for k, d in enumerate(clients_ids)}
        info["national_temporal"] = {"clients": len(clients_ids), "train_rows": int(sum(len(v) for v in cl_idx.values())), "test_rows": int(sum(len(v) for v in test_idx.values()))}
        pers = _client_metrics(lambda c: np.zeros(n_params), Xs, y0, fresh_all, test_idx, ante_all)
        add("national_temporal", "persistence", _summary(*pers, pers))
        w_central = fl.ridge_fit(Xs[np.concatenate(list(cl_idx.values()))], y0[np.concatenate(list(cl_idx.values()))], lam)
        add("national_temporal", "central", _summary(*_client_metrics(lambda c: w_central, Xs, y0, fresh_all, test_idx, ante_all), pers))
        val = (yr > train_end) & (yr < min(test_years)) & in_c                                  # validation years between training and test (never trained on)
        if val.any():
            pv = fl.predict(Xs[val], w_central)
            grid = np.linspace(0, 1, 21)
            alpha = float(grid[int(np.argmin([np.abs(a * pv - y0[val]).mean() for a in grid]))])
            info["shrinkage_alpha_chosen_on_validation"] = alpha
            add("national_temporal", "central_shrunk_to_persistence", _summary(*_client_metrics(lambda c: alpha * w_central, Xs, y0, fresh_all, test_idx, ante_all), pers))
        local_w = {d: fl.ridge_fit(Xs[cl_idx[d]], y0[cl_idx[d]], lam * 20) for d in clients_ids}
        add("national_temporal", "local", _summary(*_client_metrics(lambda c: local_w[c], Xs, y0, fresh_all, test_idx, ante_all), pers))
        if val.any():                                       # local-only baseline with the same public shrinkage factor, so it is comparable with the shrunk private arms
            add("national_temporal", "local_shrunk_to_persistence", _summary(*_client_metrics(lambda c: alpha * local_w[c], Xs, y0, fresh_all, test_idx, ante_all), pers))
        for rep in range(n_repeats):
            s = seed + rep
            w_full = fl.fedavg(cl, rounds, epochs, lr, lam, batch, seed=s)
            add("national_temporal", "fedavg_all_clients", _summary(*_client_metrics(lambda c, w=w_full: w, Xs, y0, fresh_all, test_idx, ante_all), pers))
            w_s = fl.fedavg(cl, rounds, epochs, lr, lam, batch, seed=s, client_frac=client_frac)
            add("national_temporal", f"fedavg_sampled_{client_frac:g}", _summary(*_client_metrics(lambda c, w=w_s: w, Xs, y0, fresh_all, test_idx, ante_all), pers))
            pw = {d: fl.personalise(w_full, *cl[pos[d]], finetune_epochs, lr, lam, batch, s) for d in clients_ids}
            add("national_temporal", "fedavg_personalised", _summary(*_client_metrics(lambda c, pw=pw: pw[c], Xs, y0, fresh_all, test_idx, ante_all), pers))
            norms, w = [], np.zeros(n_params)
            rng = np.random.default_rng(s)
            for _ in range(min(rounds, 20)):                                      # clipping norm from a non-private pilot
                loc = [fl.local_sgd(w, X, y, epochs, lr, lam, batch, rng) for X, y in cl]
                norms += [float(np.linalg.norm(wk - w)) for wk in loc]
                w = np.mean(loc, axis=0)
            clip = float(np.quantile(norms, clip_quantile))
            w_ref = dp.dp_fedavg_sampled(cl, rounds, epochs, lr, lam, batch, clip, 0.0, client_frac, seed=s)          # clipped, sampled, equal-weight, NO noise
            add("national_temporal", "dp_reference_clipped_sampled_no_noise", _summary(*_client_metrics(lambda c, w=w_ref: w, Xs, y0, fresh_all, test_idx, ante_all), pers))
            for mult in clip_multipliers:                                                                              # the clipping norm is a public hyper-parameter: sensitivity
                sg = dp.sigma_for_epsilon_subsampled(4.0, client_frac, rounds, delta)
                w_c = dp.dp_fedavg_sampled(cl, rounds, epochs, lr, lam, batch, clip * mult, sg, client_frac, seed=s)
                add("national_temporal", f"dp_eps4_clip_x{mult:g}", _summary(*_client_metrics(lambda c, w=w_c: w, Xs, y0, fresh_all, test_idx, ante_all), pers))
            for e in epsilons:
                sg = dp.sigma_for_epsilon_subsampled(e, client_frac, rounds, delta)
                w_d = dp.dp_fedavg_sampled(cl, rounds, epochs, lr, lam, batch, clip, sg, client_frac, seed=s)
                rec = _summary(*_client_metrics(lambda c, w=w_d: w, Xs, y0, fresh_all, test_idx, ante_all), pers)
                rec.update({"sigma": sg, "sigma_without_sampling": dp.sigma_for_epsilon(e, rounds, delta), "clip": clip, "epsilon_tight_conversion": dp.epsilon_subsampled(sg, client_frac, rounds, delta, tight=True), "noise_std_per_coordinate": sg * clip / (client_frac * len(cl)), "expected_cohort": client_frac * len(cl)})
                add("national_temporal", f"dp_fedavg_sampled_eps{e:g}", rec)

    if "rolling" in parts:                                                                    # rolling-origin repeat of the closed-form arms (several test windows)
        for t_end in rolling_origins:
            tr_r, te_r = yr <= t_end, np.isin(yr, (t_end + 3, t_end + 4))
            n_tr = {d: int((tr_r & (dist == d)).sum()) for d in set(dist)}
            n_te = {d: int((te_r & (dist == d)).sum()) for d in set(dist)}
            ids = sorted(d for d in n_tr if n_tr[d] >= min_client_rows and n_te[d] >= min_test_rows)
            inn = np.array([d in set(ids) for d in dist])
            Xs_r_tr, (Xs_r,) = _std(X0[tr_r & inn], [X0])
            tidx = {d: np.flatnonzero(te_r & (dist == d)) for d in ids}
            w_r = fl.ridge_fit(Xs_r[tr_r & inn], y0[tr_r & inn], lam)
            pers_r = _client_metrics(lambda c: np.zeros(n_params), Xs_r, y0, fresh_all, tidx, ante_all)
            add(f"rolling_origin_{t_end}", "persistence", _summary(*pers_r, pers_r))
            add(f"rolling_origin_{t_end}", "central", _summary(*_client_metrics(lambda c, w=w_r: w, Xs_r, y0, fresh_all, tidx, ante_all), pers_r))
            val_r = np.isin(yr, (t_end + 1, t_end + 2)) & inn                                 # validation years between training and test: used only to pick the shrinkage factor
            if val_r.any():
                pv_r = fl.predict(Xs_r[val_r], w_r)
                grid = np.linspace(0, 1, 21)
                a_r = float(grid[int(np.argmin([np.abs(a * pv_r - y0[val_r]).mean() for a in grid]))])
                loc_r = {d: fl.ridge_fit(Xs_r[tr_r & (dist == d)], y0[tr_r & (dist == d)], lam * 20) for d in ids}
                add(f"rolling_origin_{t_end}", "central_shrunk_to_persistence", _summary(*_client_metrics(lambda c, w=w_r, a=a_r: a * w, Xs_r, y0, fresh_all, tidx, ante_all), pers_r))
                add(f"rolling_origin_{t_end}", "local_shrunk_to_persistence", _summary(*_client_metrics(lambda c, a=a_r, loc=loc_r: a * loc[c], Xs_r, y0, fresh_all, tidx, ante_all), pers_r))

    if "transfer" in parts:
        tr = yr <= train_end
        te = np.isin(yr, test_years)
        tgt = state == target_state
        oth_mask = tr & ~tgt
        n_by = {d: int((oth_mask & (dist == d)).sum()) for d in set(dist[~tgt])}
        oth_ids = sorted(d for d, n in n_by.items() if n >= min_client_rows)
        oth_set = set(oth_ids)
        oth_in = np.array([d in oth_set for d in dist]) & oth_mask
        tgt_tr, tgt_te = tr & tgt, te & tgt
        Xs_tr, (Xs,) = _std(X0[oth_in | tgt_tr], [X0])
        cl = [(Xs[oth_in & (dist == d)], y0[oth_in & (dist == d)]) for d in oth_ids]
        info["transfer"] = {"target_state": target_state, "other_clients": len(oth_ids), "target_train_rows": int(tgt_tr.sum()), "target_test_rows": int(tgt_te.sum())}
        test_idx = {target_state: np.flatnonzero(tgt_te)}

        def ev(w):
            e = np.abs(fl.predict(Xs[tgt_te], w) - y0[tgt_te])
            fr, an = fresh_all[tgt_te], ante_all[tgt_te]
            return {"mae": float(e.mean()), "mae_exante": float(e[an].mean()) if an.any() else float("nan"),
                    "mae_fresh_expost": float(e[fr].mean()) if fr.any() else float("nan")}
        pers = ev(np.zeros(n_params))
        add("transfer", "persistence", pers)
        add("transfer", "target_local_ridge", ev(fl.ridge_fit(Xs[tgt_tr], y0[tgt_tr], lam * 20)))
        add("transfer", "others_central", ev(fl.ridge_fit(Xs[oth_in], y0[oth_in], lam)))
        add("transfer", "all_data_central", ev(fl.ridge_fit(Xs[oth_in | tgt_tr], y0[oth_in | tgt_tr], lam)))
        for rep in range(n_repeats):
            s = seed + rep
            w_o = fl.fedavg(cl, rounds, epochs, lr, lam, batch, seed=s)
            add("transfer", "others_fedavg", ev(w_o))
            add("transfer", "others_fedavg_finetuned_on_target", ev(fl.personalise(w_o, Xs[tgt_tr], y0[tgt_tr], finetune_epochs, lr, lam, batch, s)))
    keys = ("mae", "mae_exante", "mae_fresh_expost", "p90_all", "gain_over_persistence_all_pct", "gain_over_persistence_exante_pct", "beats_persistence_share", "sigma", "sigma_without_sampling", "epsilon_tight_conversion", "noise_std_per_coordinate")
    summary = {p: {a: {k: stats.mean_ci([r[k] for r in rs]) for k in keys if k in rs[0] and np.isfinite([r[k] for r in rs]).all()} for a, rs in arms.items()}
               for p, arms in out.items()}
    return {"protocol": {**info, "era": list(era), "train_end": train_end, "test_years": list(test_years), "rounds": rounds, "epochs": epochs, "lr": lr, "lam": lam,
                         "batch": batch, "client_frac": client_frac, "epsilons": list(epsilons), "delta": delta, "repeats": n_repeats,
                         "accountant": "Poisson-subsampled Gaussian RDP (integer orders), classical RDP->DP conversion for sigma; tight (Balle et al. 2020) conversion reported alongside; add/remove adjacency, client level",
                         "note": "simulation: no secure aggregation; pooled standardisation; DP clipping norm from a non-private pilot"},
            "results": summary}
