"""Paper 6: one-shot client-level DP release of ridge sufficient statistics vs multi-round DP-FedAvg (DES national panel, ~600 district clients).

Each client k (a district) computes A_k = X_k' X_k and b_k = X_k' y_k on its standardised rows (intercept included), the vector v_k = [vec(A_k), b_k] is clipped to
norm C, the server adds N(0, sigma^2 C^2) to the SUM of the clipped vectors ONCE, symmetrises and PSD-repairs the matrix and solves the ridge normal equations.
One Gaussian release under add/remove-one-client adjacency: sigma comes from the RDP accountant of ``dp`` with a single round (``sigma_for_epsilon(eps, 1, delta)``),
a plain (non-subsampled) Gaussian mechanism. A noise-aware ridge tau = m*sigma*C*sqrt(p) is added (m = 2 fixed a priori from the spectral edge of the noise matrix), and every private arm has a NOISELESS control with the same tau so that regularisation is not mistaken for privacy-free signal. There are no rounds, no sampling and no learning rate, but the model must be linear in the released statistics.
Uncharged choices, as in the DP-FedAvg experiments: the clip norm C is a quantile of the clients' vector norms (a data-dependent pilot; sensitivity to
x0.5 / x2 reported), the feature standardisation is pooled over training clients, the shrinkage factor toward persistence is a public constant (0.7).
Same target and protocol as ``exp_yield_baselines`` (log yield minus last year's, persistence predicts 0, no calendar-year feature).
"""

from __future__ import annotations

import warnings

import numpy as np

from . import dp, real_apy, stats
from . import federated as fl
from .exp_federated import CAT, build_matrix

N_NUM = 5                       # numeric columns once the calendar year is dropped


def _prep(csv_path, era, min_crop_rows):
    df = real_apy.encode(real_apy.add_lag_features(real_apy.clean_panel(real_apy.load_panel(csv_path, None))))
    df = df[(df["year0"] >= era[0]) & (df["year0"] <= era[1])]
    keep = df["crop"].value_counts()
    df = df[df["crop"].isin(keep[keep >= min_crop_rows].index)].reset_index(drop=True)
    cols = {c: sorted(df[c].unique()) for c in CAT}
    X0, y = build_matrix(df, cols)
    return df, np.delete(X0, 5, axis=1), y


def _client_vectors(clients):
    return np.array([np.concatenate([(X.T @ X).ravel(), X.T @ y]) for X, y in clients])


def _solve(v_sum: np.ndarray, p: int, n_total: int, lam: float, tau: float = 0.0, repair: bool = True) -> np.ndarray:
    """Ridge normal equations from released sums. ``tau`` is an extra ridge added on top of lam * n_total (noise-aware ridge); ``repair`` clips negative eigenvalues of the noisy matrix at 0."""
    A = v_sum[: p * p].reshape(p, p)
    b = v_sum[p * p:]
    A = (A + A.T) / 2
    if repair:
        w, V = np.linalg.eigh(A)
        A = (V * np.maximum(w, 0.0)) @ V.T
    return np.linalg.solve(A + (lam * n_total + tau) * np.eye(p), b)


def run(csv_path, seed: int = 0, n_repeats: int = 20, era=(2008, 2018), origins=(2012, 2014), min_crop_rows: int = 1500, min_client_rows: int = 30, min_test_rows: int = 5,
        lam: float = 0.01, tau_mults=(0.0, 1.0, 2.0, 4.0), epsilons=(1.0, 4.0, 16.0), delta: float = 1e-5, clip_quantile: float = 0.9, clip_multipliers=(0.5, 1.0, 2.0), alpha_shrink: float = 0.7) -> dict:
    warnings.filterwarnings("ignore")
    df, X0, y = _prep(csv_path, era, min_crop_rows)
    yr, dist = df["year0"].to_numpy(), df["district"].to_numpy()
    ante = ~df["prev_carry"].to_numpy(bool)
    out: dict = {}
    info: dict = {}

    def add(origin, arm, d):
        out.setdefault(f"origin_{origin}", {}).setdefault(arm, []).append(d)

    for T in origins:
        tr, te = yr <= T, np.isin(yr, (T + 3, T + 4))
        n_tr = {d: int((tr & (dist == d)).sum()) for d in set(dist)}
        n_te = {d: int((te & (dist == d)).sum()) for d in set(dist)}
        ids = sorted(d for d in n_tr if n_tr[d] >= min_client_rows and n_te[d] >= min_test_rows)
        idset = set(ids)
        inn = np.array([d in idset for d in dist])
        mu, sd = X0[tr & inn, :N_NUM].mean(0), X0[tr & inn, :N_NUM].std(0)
        sd[sd == 0] = 1.0
        Xs = X0.copy()
        Xs[:, :N_NUM] = (Xs[:, :N_NUM] - mu) / sd
        Xs = fl.add_intercept(Xs)
        p = Xs.shape[1]
        clients = [(Xs[tr & (dist == d)], y[tr & (dist == d)]) for d in ids]
        V = _client_vectors(clients)
        norms = np.linalg.norm(V, axis=1)
        n_total = int(sum(len(c[1]) for c in clients))
        idx = {d: np.flatnonzero(te & (dist == d)) for d in ids}
        info[f"origin_{T}"] = {"clients": len(ids), "train_rows": n_total, "params": int(p), "client_vector_norm_quantiles": {q: float(np.quantile(norms, q)) for q in (0.5, 0.9, 0.99)}}

        def gain(w, _idx=idx, _Xs=Xs):
            e = np.abs(_Xs @ w - y)
            ma = np.array([e[i].mean() for i in _idx.values()])
            mx = np.array([e[i][ante[i]].mean() if ante[i].any() else np.nan for i in _idx.values()])
            return ma, mx

        pa = np.array([np.abs(y[i]).mean() for i in idx.values()])
        px = np.array([np.abs(y[i][ante[i]]).mean() if ante[i].any() else np.nan for i in idx.values()])

        def summarise(w, _pa=pa, _px=px, _gain=gain):
            ma, mx = _gain(w)
            return {"gain_pct": float(100 * (1 - ma.mean() / _pa.mean())), "gain_exante_pct": float(100 * (1 - np.nanmean(mx) / np.nanmean(_px))), "mae": float(ma.mean())}

        w_central = _solve(V.sum(axis=0), p, n_total, lam, repair=False)
        add(T, "ridge_central_nonprivate", summarise(w_central))
        add(T, "ridge_central_shrunk", summarise(alpha_shrink * w_central))
        c0 = float(np.quantile(norms, clip_quantile))
        for mult in clip_multipliers:
            C = c0 * mult
            Vc = V * np.minimum(1.0, C / np.maximum(norms, 1e-12))[:, None]
            Vsum = Vc.sum(axis=0)
            tag = f"clip_x{mult:g}"
            add(T, f"oneshot_clipped_no_noise_{tag}", summarise(_solve(Vsum, p, n_total, lam)))
            for e in epsilons:
                sg = dp.sigma_for_epsilon(e, 1, delta)
                for tm in tau_mults:
                    tau = tm * sg * C * np.sqrt(p)                  # spectral edge of a p x p symmetric Gaussian matrix with entry std sg*C is about 2*sg*C*sqrt(p)
                    ttag = f"{tag}_tau{tm:g}"
                    # control: the same extra ridge with NO noise, so the difference to the private arm is the cost of privacy and not of regularisation
                    w_ctl = _solve(Vsum, p, n_total, lam, tau)
                    add(T, f"control_noiseless_eps{e:g}_{ttag}", summarise(w_ctl))
                    add(T, f"control_noiseless_eps{e:g}_{ttag}_shrunk", summarise(alpha_shrink * w_ctl))
                    for r in range(n_repeats):
                        g = np.random.default_rng(seed * 1000 + r)
                        w_dp = _solve(Vsum + g.normal(0, sg * C, size=Vc.shape[1]), p, n_total, lam, tau)
                        add(T, f"oneshot_dp_eps{e:g}_{ttag}", {**summarise(w_dp), "sigma": sg})
                        add(T, f"oneshot_dp_eps{e:g}_{ttag}_shrunk", summarise(alpha_shrink * w_dp))
    summary = {o: {a: {k: stats.mean_ci([v[k] for v in vals]) for k in vals[0]} for a, vals in arms.items()} for o, arms in out.items()}
    return {"protocol": {"panel": "DES national panel, era 2008-2018", "features": "no calendar year", "release": "one Gaussian release of clipped client vectors [vec(X'X), X'y]",
                         "delta": delta, "epsilons": list(epsilons), "clip": f"{clip_quantile} quantile of client vector norms x {list(clip_multipliers)} (uncharged pilot)",
                         "shrink": alpha_shrink, "ridge_lambda": lam, "noise_aware_ridge": f"tau = m * sigma * C * sqrt(p), m in {list(tau_mults)}; m = 2 is the a-priori default (spectral edge of the noise matrix), the others are a sensitivity grid, not selected on test data", "repeats": n_repeats, "origins": list(origins),
                         "adjacency": "add/remove one client"}, "info": info, "results": summary}


__all__ = ["run"]
