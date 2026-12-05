"""Paper 6: can anything beat persistence on district yield CHANGE at every rolling origin? A baseline-and-fixes ladder on the national DES panel.

Context (docs/23): the linear model on log-yield change loses to persistence at three of four rolling origins and only a shrunk blend wins. The literature
notes (docs/research/reports/Beating baselines and sharpening novelty.md; snippet-level evidence) suggest the usual remedies: drop copied labels, remove the
linear-trend feature, a robust loss, shrinking the prediction toward persistence with a factor fixed on validation years, and simple district/state mean-change
baselines. This module tests them under one protocol, centrally trained (a linear ridge is what FedAvg approximates; the federated version of a winning linear arm
is a separate check).

Protocol per origin T in ``origins``: train on years <= T, validate on T+1..T+2 (used ONLY to pick the shrinkage factor), test on T+3..T+4. Clients are districts
with enough train and test rows. Metrics are client-averaged MAE of log yield (the target is log yield minus last year's, persistence predicts 0), on all rows and on
ex-ante rows (last year's yield was not itself a copy), plus the paired per-client difference to persistence with a t interval and the share of clients that beat it.
"""

from __future__ import annotations

import warnings

import numpy as np

from . import federated as fl
from . import real_apy, stats
from .exp_federated import CAT, build_matrix

N_NUM = 6                                                # numeric columns of build_matrix: lag2-lag1, hist_mean-lag1, last3-lag1, peer-lag1, area_lag1, year0
YEAR_COL = 5


def _design(X0: np.ndarray, train: np.ndarray, drop_year: bool) -> np.ndarray:
    """Standardise the numeric columns with training statistics; optionally drop the calendar-year column (a linear trend that cannot extrapolate)."""
    Z = X0.copy()
    mu, sd = Z[train, :N_NUM].mean(0), Z[train, :N_NUM].std(0)
    sd[sd == 0] = 1.0
    Z[:, :N_NUM] = (Z[:, :N_NUM] - mu) / sd
    if drop_year:
        Z = np.delete(Z, YEAR_COL, axis=1)
    return Z


def _client_mae(pred: np.ndarray, y: np.ndarray, dist: np.ndarray, idx: dict, ante: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    e = np.abs(pred - y)
    a = np.array([e[i].mean() for i in idx.values()])
    x = np.array([e[i][ante[i]].mean() if ante[i].any() else np.nan for i in idx.values()])
    return a, x


def _fit_models(Z, y, tr_all, tr_clean, lam: float, models: tuple, seed: int = 0) -> dict:
    """Return {name: callable(Z_rows) -> predicted change}."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import HuberRegressor

    out = {}
    if "ridge" in models:
        w = fl.ridge_fit(fl.add_intercept(Z[tr_all]), y[tr_all], lam)
        out["ridge"] = lambda R, w=w: fl.predict(fl.add_intercept(R), w)
    if "ridge_clean" in models:
        w = fl.ridge_fit(fl.add_intercept(Z[tr_clean]), y[tr_clean], lam)
        out["ridge_clean"] = lambda R, w=w: fl.predict(fl.add_intercept(R), w)
    if "huber_clean" in models:
        h = HuberRegressor(epsilon=1.35, alpha=lam, max_iter=300).fit(Z[tr_clean], y[tr_clean])
        out["huber_clean"] = h.predict
    if "hgb_l1_clean" in models:
        g = HistGradientBoostingRegressor(loss="absolute_error", max_iter=200, max_depth=4, learning_rate=0.05, random_state=seed).fit(Z[tr_clean], y[tr_clean])
        out["hgb_l1_clean"] = g.predict
    return out


def run(csv_path, seed: int = 0, origins=(2010, 2011, 2012, 2013, 2014), era=(2008, 2018), min_crop_rows: int = 1500, min_client_rows: int = 30, min_test_rows: int = 5,
        lam: float = 0.01) -> dict:
    warnings.filterwarnings("ignore")
    df = real_apy.encode(real_apy.add_lag_features(real_apy.clean_panel(real_apy.load_panel(csv_path, None))))
    df = df[(df["year0"] >= era[0]) & (df["year0"] <= era[1])]
    keep = df["crop"].value_counts()
    df = df[df["crop"].isin(keep[keep >= min_crop_rows].index)].reset_index(drop=True)
    cols = {c: sorted(df[c].unique()) for c in CAT}
    X0, y = build_matrix(df, cols)
    yr, dist, state = df["year0"].to_numpy(), df["district"].to_numpy(), df["state"].to_numpy()
    carry, prev_carry = df["carry"].to_numpy(bool), df["prev_carry"].to_numpy(bool)
    ante = ~prev_carry
    out: dict = {}
    info = {"rows": int(len(df)), "districts": int(len(set(dist))), "origins": list(origins)}

    for T in origins:
        tr, va, te = yr <= T, np.isin(yr, (T + 1, T + 2)), np.isin(yr, (T + 3, T + 4))
        n_tr = {d: int((tr & (dist == d)).sum()) for d in set(dist)}
        n_te = {d: int((te & (dist == d)).sum()) for d in set(dist)}
        ids = sorted(d for d in n_tr if n_tr[d] >= min_client_rows and n_te[d] >= min_test_rows)
        idset = set(ids)
        inn = np.array([d in idset for d in dist])
        tr_all, va_all = tr & inn, va & inn
        tr_clean = tr_all & ~carry & ~prev_carry                           # copied labels (and rows whose last-year value was a copy) removed from TRAINING only
        idx = {d: np.flatnonzero(te & (dist == d)) for d in ids}
        pers_all, pers_ante = _client_mae(np.zeros(len(y)), y, dist, idx, ante)
        key = f"origin_{T}"
        out.setdefault(key, {})["persistence"] = {"mae": float(pers_all.mean()), "mae_exante": float(np.nanmean(pers_ante)), "gain_pct": 0.0, "gain_exante_pct": 0.0,
                                                  "beats_persistence_share": float("nan"), "paired_diff_mean": 0.0, "paired_diff_lo": 0.0, "paired_diff_hi": 0.0}
        info.setdefault("clients", {})[key] = len(ids)
        info.setdefault("train_rows", {})[key] = {"all": int(tr_all.sum()), "clean": int(tr_clean.sum())}

        def record(name, pred, _key=key, _pa=pers_all, _px=pers_ante, _idx=idx):
            ma, mx = _client_mae(pred, y, dist, _idx, ante)
            diff = _pa - ma                                                  # positive = model better than persistence, per client
            ci = stats.mean_ci(diff)
            out[_key][name] = {"mae": float(ma.mean()), "mae_exante": float(np.nanmean(mx)), "gain_pct": float(100 * (1 - ma.mean() / _pa.mean())),
                               "gain_exante_pct": float(100 * (1 - np.nanmean(mx) / np.nanmean(_px))), "beats_persistence_share": float((ma < _pa).mean()),
                               "paired_diff_mean": ci["mean"], "paired_diff_lo": ci["lo"], "paired_diff_hi": ci["hi"]}

        # simple mean-change baselines from training rows only
        g_mean = float(y[tr_all].mean())
        d_mean = {d: float(y[tr_all & (dist == d)].mean()) for d in ids}
        s_mean = {s: float(y[tr_all & (state == s)].mean()) for s in set(state[inn])}
        record("global_mean_change", np.full(len(y), g_mean))
        record("state_mean_change", np.array([s_mean.get(s, g_mean) for s in state]))
        record("district_mean_change", np.array([d_mean.get(d, g_mean) for d in dist]))
        for drop_year, tag in ((False, ""), (True, "_noyear")):
            Z = _design(X0, tr_all, drop_year)
            fitted = _fit_models(Z, y, tr_all, tr_clean, lam, ("ridge", "ridge_clean", "huber_clean", "hgb_l1_clean"), seed)
            for name, f in fitted.items():
                if name in ("ridge", "ridge_clean") or drop_year:          # robust / boosted arms only in the no-year setting
                    record(name + tag, f(Z))
                    if va_all.any():                                         # shrinkage toward persistence, factor chosen on validation years only
                        pv = f(Z[va_all])
                        grid = np.linspace(0.0, 1.0, 21)
                        a = float(grid[int(np.argmin([np.abs(g * pv - y[va_all]).mean() for g in grid]))])
                        record(name + tag + "_shrunk", a * f(Z))
                        out[key][name + tag + "_shrunk"]["alpha"] = a
    return {"protocol": {"panel": "DES district yields (national), era 2008-2018, crops with >= 1500 rows", "target": "log yield minus last year's log yield (persistence predicts 0)",
                         "origins": list(origins), "train": "years <= T", "validate": "T+1..T+2 (shrinkage factor only)", "test": "T+3..T+4", "lambda": lam,
                         "clean": "training rows with carry-forward labels / carry-forward last-year values removed (test rows unchanged)"},
            "info": info, "results": out}


__all__ = ["run"]
