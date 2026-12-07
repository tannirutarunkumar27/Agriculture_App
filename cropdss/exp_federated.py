"""Federated yield-change forecasting on the REAL Manipur panel with the nine districts as natural clients.

Target: log yield minus last year's log yield (persistence predicts 0). Features (linear model): last-year deviations of the 2-year lag, history mean,
3-year mean and the other districts' last-year level from last year's own value, last-year area (z-scored), a trend term, and crop / season one-hots.
Rows: complete-panel era (2008-2018), same cleaning as ``exp_apy_forecast``. Two protocols, both with all arms using the same features and rows:
  temporal_late   every district trains on years <= train_end (2014) and is tested on 2017-18 (all clients participate; carry-forward era)
  temporal_early  the same with train <= 2011, test 2012-13 (before the carry-forward artefact)
  cold_start   one district is held out entirely (never participates, never fine-tunes) and tested on all its rows; the other eight train on all years
Arms: persistence (predict 0), local (ridge on one client only; centrally solved), central (ridge on pooled rows = the upper reference), fedavg, fedprox,
and fedavg + local fine-tuning (personalised; temporal protocol only). Reported: client-averaged and worst-client MAE of log yield, on all rows and on
FRESH rows (yield differs from last year's: administrative carry-forward flatters persistence), rounds-to-within-5%-of-central, communication bytes.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from . import federated as fl
from . import real_apy, stats, weather

CAT = ("crop", "season")
SOIL_FEATURES = ["ph_h2o", "total_n_g_kg", "soc_g_kg", "clay_pct", "sand_pct"]


def build_matrix(df, cols, extra=()):
    """Design matrix + target + metadata from the lag-feature frame (before standardisation). ``extra`` = names of additional numeric columns (weather, soil)."""
    num = np.column_stack([df["lag2"] - df["lag1"], df["hist_mean"] - df["lag1"], df["last3_mean"] - df["lag1"], df["peer_lag1"] - df["lag1"],
                           df["area_lag1"], df["year0"].to_numpy(float)] + [df[c].to_numpy(float) for c in extra])
    dummies = np.column_stack([(df[c].to_numpy() == v).astype(float) for c in CAT for v in cols[c]])
    return np.hstack([num, dummies]), (df["log_y"] - df["lag1"]).to_numpy(float)


def _standardise(Xtr, Xte_list, n_num: int = 6):
    mu, sd = Xtr[:, :n_num].mean(0), Xtr[:, :n_num].std(0)
    sd[sd == 0] = 1.0

    def f(X):
        Z = X.copy()
        Z[:, :n_num] = (Z[:, :n_num] - mu) / sd
        return fl.add_intercept(Z)
    return f(Xtr), [f(X) for X in Xte_list]


def _mae(w, X, y, fresh):
    e = np.abs(fl.predict(X, w) - y)
    return float(e.mean()), (float(e[fresh].mean()) if fresh.any() else float("nan"))


def run(csv_path, state: str = "Manipur", seed: int = 0, n_repeats: int = 10, era=(2008, 2018), train_end: int = 2014, test_years=(2017, 2018),
        early_train_end: int = 2011, early_test_years=(2012, 2013), rounds: int = 60, epochs: int = 2, lr: float = 0.05, lam: float = 0.01, mu: float = 0.1, batch: int = 32, finetune_epochs: int = 3, weather_csv=None, soil_csv=None, screen_implausible: bool = False) -> dict:
    warnings.filterwarnings("ignore")
    df = real_apy.clean_panel(real_apy.load_panel(csv_path, state))
    if screen_implausible:
        df = real_apy.screen_implausible(df)
    df = real_apy.encode(real_apy.add_lag_features(df))                      # fills missing 2nd lag / peer signal with the last observation
    df = df[(df["year0"] >= era[0]) & (df["year0"] <= era[1])].reset_index(drop=True)
    extras = {"lags": []}
    if weather_csv is not None:
        df = weather.join_weather(df, pd.read_csv(weather_csv)).reset_index(drop=True)
        wf = [f for f in weather.WEATHER_FEATURES if f in df.columns and df[f].notna().all()]
    else:
        wf = []
    if soil_csv is not None:
        sdf = pd.read_csv(soil_csv)
        sdf = sdf[sdf["state"] == state].drop(columns=["state", "lat", "lon", "sample_note"], errors="ignore")
        df = df.merge(sdf, on="district", how="left").reset_index(drop=True)
        sf = [f for f in SOIL_FEATURES if f in df.columns and df[f].notna().all()]
    else:
        sf = []
    if wf:
        extras["lags_weather"] = wf
    if sf:
        extras["lags_soil"] = sf
    if wf and sf:
        extras["lags_weather_soil"] = wf + sf
    kw = dict(state=state, era=era, seed=seed, n_repeats=n_repeats, train_end=train_end, test_years=test_years, early_train_end=early_train_end,
              early_test_years=early_test_years, rounds=rounds, epochs=epochs, lr=lr, lam=lam, mu=mu, batch=batch, finetune_epochs=finetune_epochs)
    runs = {name: _arms(df, ex, **kw) for name, ex in extras.items()}
    out = runs["lags"]
    if len(runs) > 1:
        out["extra_feature_sets"] = {n: {"features": extras[n], "n_params": r["protocol"]["n_params"], "results": r["results"]} for n, r in runs.items() if n != "lags"}
        out["protocol"]["note"] += "; extra feature sets are scored on the SAME rows (after the weather join drops seasons with missing days)"
    return out


def _arms(df, extra, state, era, seed, n_repeats, train_end, test_years, early_train_end, early_test_years, rounds, epochs, lr, lam, mu, batch, finetune_epochs) -> dict:
    """The full set of federated arms and protocols on one frame and one feature set (``extra`` = additional numeric columns)."""
    cols = {c: sorted(df[c].unique()) for c in CAT}
    X0, y0 = build_matrix(df, cols, extra)
    fresh_all = ~df["carry"].to_numpy(bool)
    districts = sorted(df["district"].unique())
    yr = df["year0"].to_numpy()
    dist = df["district"].to_numpy()
    n_params = X0.shape[1] + 1
    out: dict = {"cold_start": {}}
    n_tr_rows: dict = {}
    n_te_rows: dict = {}
    splits = (("temporal_late", train_end, tuple(test_years)), ("temporal_early", early_train_end, tuple(early_test_years)))

    def add(proto, arm, rep, per_client, fresh_per_client, extra=None):
        out[proto].setdefault(arm, []).append({"mae": float(np.mean(per_client)), "worst": float(np.max(per_client)), "mae_fresh": float(np.nanmean(fresh_per_client)),
                                               "worst_fresh": float(np.nanmax(fresh_per_client)), **(extra or {})})

    # ---------------- temporal protocols: all clients train on years <= train_end, test on the given years
    for pname, t_end, t_years in splits:
        out.setdefault(pname, {})
        tr_mask = yr <= t_end
        te_mask = np.isin(yr, t_years)
        Xs_tr, (Xs_all,) = _standardise(X0[tr_mask], [X0], 6 + len(extra))
        ytr = y0[tr_mask]
        client_idx = {d: np.flatnonzero(tr_mask & (dist == d)) for d in districts}
        test_idx = {d: np.flatnonzero(te_mask & (dist == d)) for d in districts}
        cl = [(Xs_all[client_idx[d]], y0[client_idx[d]]) for d in districts]
        w_central = fl.ridge_fit(Xs_tr, ytr, lam)
        n_tr_rows[pname] = {d: int(len(client_idx[d])) for d in districts}
        n_te_rows[pname] = {d: int(len(test_idx[d])) for d in districts}

        def eval_clients(w_of, test_idx=test_idx, Xs_all=Xs_all):
            res, fr = [], []
            for d in districts:
                i = test_idx[d]
                m, mf = _mae(w_of(d), Xs_all[i], y0[i], fresh_all[i])
                res.append(m)
                fr.append(mf)
            return res, fr

        add(pname, "persistence", 0, *eval_clients(lambda d: np.zeros(n_params)))
        add(pname, "central", 0, *eval_clients(lambda d, w=w_central: w))
        local_w = {d: (fl.ridge_fit(Xs_all[client_idx[d]], y0[client_idx[d]], lam * 20) if len(client_idx[d]) >= 10 else np.zeros(n_params)) for d in districts}
        add(pname, "local", 0, *eval_clients(lambda d, lw=local_w: lw[d]))
        central_mae = float(np.mean(eval_clients(lambda d, w=w_central: w)[0]))
        for rep in range(n_repeats):
            s = seed + rep
            for arm, mu_ in (("fedavg", 0.0), ("fedprox", mu)):
                def curve_fn(w, ev=eval_clients):
                    return float(np.mean(ev(lambda d: w)[0]))
                w, hist = fl.fedavg(cl, rounds, epochs, lr, lam, batch, mu=mu_, seed=s, track=curve_fn)
                within = next((r + 1 for r, h in enumerate(hist) if h <= 1.05 * central_mae), None)
                add(pname, arm, rep, *eval_clients(lambda d, w=w: w),
                    extra={"rounds_to_5pct_of_central": within if within is not None else float("nan"), "comm_bytes": fl.communication_cost(rounds, len(cl), n_params)})
                if arm == "fedavg":
                    pw = {d: fl.personalise(w, *cl[k], finetune_epochs, lr, lam, batch, s) for k, d in enumerate(districts)}
                    add(pname, "fedavg_personalised", rep, *eval_clients(lambda d, pw=pw: pw[d]))
    # ---------------- cold start: one district never takes part
    for rep in range(n_repeats):
        s = seed + rep
        res = {a: ([], []) for a in ("persistence", "central", "fedavg", "fedprox")}
        for held in districts:
            tr = dist != held
            Xs_tr2, (Xs_te,) = _standardise(X0[tr], [X0[~tr]], 6 + len(extra))
            ytr2, yte = y0[tr], y0[~tr]
            fr = fresh_all[~tr]
            cl2 = [(Xs_tr2[dist[tr] == d], ytr2[dist[tr] == d]) for d in districts if d != held]
            ws = {"persistence": np.zeros(n_params), "central": fl.ridge_fit(Xs_tr2, ytr2, lam),
                  "fedavg": fl.fedavg(cl2, rounds, epochs, lr, lam, batch, mu=0.0, seed=s), "fedprox": fl.fedavg(cl2, rounds, epochs, lr, lam, batch, mu=mu, seed=s)}
            for a, w in ws.items():
                m, mf = _mae(w, Xs_te, yte, fr)
                res[a][0].append(m)
                res[a][1].append(mf)
        for a, (m, mf) in res.items():
            if a in ("persistence", "central") and rep > 0:
                continue                                                   # deterministic arms: one repeat is enough
            add("cold_start", a, rep, m, mf)
    keys = ("mae", "worst", "mae_fresh", "worst_fresh")
    summary = {p: {a: {k: stats.mean_ci([r[k] for r in rs]) for k in keys} for a, rs in arms.items()} for p, arms in out.items()}
    for pn in ("temporal_late", "temporal_early"):
        for a in ("fedavg", "fedprox"):
            r2 = [r["rounds_to_5pct_of_central"] for r in out[pn][a]]
            summary[pn][a]["rounds_to_5pct_of_central_median"] = float(np.nanmedian(r2)) if not np.all(np.isnan(r2)) else float("nan")
            summary[pn][a]["comm_bytes"] = int(out[pn][a][0]["comm_bytes"])
    return {"protocol": {"state": state, "clients": districts, "n_rows": int(len(df)), "n_params": int(n_params), "era": list(era), "train_end": train_end,
                         "test_years": list(test_years), "rounds": rounds, "epochs": epochs, "lr": lr, "lam": lam, "mu": mu, "batch": batch,
                         "finetune_epochs": finetune_epochs, "repeats": n_repeats,
                         "early_split": {"train_end": early_train_end, "test_years": list(early_test_years)},
                         "n_train_rows_per_client": n_tr_rows, "n_test_rows_per_client": n_te_rows,
                         "target": "log yield minus last year's log yield",
                         "note": "simulation: no secure aggregation, no differential privacy; pooled standardisation"},
            "results": summary}
