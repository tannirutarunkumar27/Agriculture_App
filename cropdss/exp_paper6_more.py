"""Paper 6, second batch (DES national panel, district clients; the CSV is not committed). Four parts, each a gap listed in docs/33:

  public_clip   Charge or remove the data-dependent clip norm of the one-shot DP release (docs/34 used an uncharged pilot quantile). Arms at equal total epsilon: ``oracle``
                (uncharged 0.9-quantile of the clients' vector norms, as before), ``private_quantile`` (the quantile is found by a noisy bisection whose Gaussian count
                releases and the final release are composed in RDP, a fraction ``f`` of the precision spent on the quantile), and ``public_analytic`` (a clip derived only
                from public rules: features clipped to +-B, targets to +-Yc, at most ``cap`` most recent rows per client). Each has a noiseless control with the same ridge.
  canary        Empirical privacy audit of the release code: a canary client with a vector of norm exactly C (or, in a deliberately broken variant, an UNCLIPPED vector of norm 5C,
                or a release with half the calibrated noise) is inserted or not; the adversary knows every other client (the worst case of add/remove adjacency) and projects the
                release on the canary direction. A one-sided Clopper-Pearson lower bound on epsilon (threshold chosen on one half of the trials, evaluated on the other) is
                compared with the claimed epsilon and with the exact Gaussian-DP epsilon of a single Gaussian release. It checks the implementation, it does not prove privacy.
  pooling       State-level partial pooling: w_s = w_G + (A_s + lam_s I)^-1 (b_s - A_s w_G), i.e. a ridge of each state toward the pooled solution, non-private and from a
                private release of the global and per-state sums (each client's clipped vector enters both, so the L2 sensitivity is sqrt(2) C).
  fixed_size    DP-FedAvg with FIXED-SIZE cohorts instead of Poisson sampling, accounted WITHOUT any amplification credit (valid for any cohort rule), against the Poisson
                accountant of docs/23, plus the noise multipliers each accounting needs. Shows what the Poisson assumption buys.
Metrics, panel preparation and standardisation follow ``exp_oneshot_dp`` (log yield change; persistence predicts 0; no calendar year).
"""

from __future__ import annotations

import math
import warnings

import numpy as np
from scipy.stats import beta, norm

from . import dp, stats
from . import federated as fl
from .exp_oneshot_dp import N_NUM, _client_vectors, _prep, _solve


# ---------------------------------------------------------------- shared setup
def _setup(df, X0, y, T: int, min_client_rows: int, min_test_rows: int) -> dict:
    yr = df["year0"].to_numpy()
    key = (df["state"] + "|" + df["district"]).to_numpy()
    ante = ~df["prev_carry"].to_numpy(bool)
    tr, te = yr <= T, np.isin(yr, (T + 3, T + 4))
    n_tr = {k: int((tr & (key == k)).sum()) for k in set(key)}
    n_te = {k: int((te & (key == k)).sum()) for k in set(key)}
    ids = sorted(k for k in n_tr if n_tr[k] >= min_client_rows and n_te[k] >= min_test_rows)
    inn = np.isin(key, ids)
    mu, sd = X0[tr & inn, :N_NUM].mean(0), X0[tr & inn, :N_NUM].std(0)
    sd[sd == 0] = 1.0
    Xs = X0.copy()
    Xs[:, :N_NUM] = (Xs[:, :N_NUM] - mu) / sd
    Xs = fl.add_intercept(Xs)
    train_idx = {k: np.flatnonzero(tr & (key == k)) for k in ids}
    test_idx = {k: np.flatnonzero(te & (key == k)) for k in ids}
    val_idx = {k: np.flatnonzero((yr > T) & (yr < T + 3) & (key == k)) for k in ids}
    state_of = [k.split("|")[0] for k in ids]
    return {"ids": ids, "Xs": Xs, "y": y, "p": Xs.shape[1], "train_idx": train_idx, "test_idx": test_idx, "val_idx": val_idx, "ante": ante, "state_of": state_of, "yr": yr,
            "clients": [(Xs[train_idx[k]], y[train_idx[k]]) for k in ids]}


def _summariser(S: dict):
    Xs, y, ante = S["Xs"], S["y"], S["ante"]
    idx = [S["test_idx"][k] for k in S["ids"]]
    pa = np.array([np.abs(y[i]).mean() for i in idx])
    px = np.array([np.abs(y[i][ante[i]]).mean() if ante[i].any() else np.nan for i in idx])

    def summarise(w, shrink: float = 1.0) -> dict:
        ws = [shrink * w] * len(idx) if np.ndim(w) == 1 else [shrink * wi for wi in w]
        e = [np.abs(Xs[i] @ wi - y[i]) for i, wi in zip(idx, ws, strict=True)]
        ma = np.array([v.mean() for v in e])
        mx = np.array([v[ante[i]].mean() if ante[i].any() else np.nan for v, i in zip(e, idx, strict=True)])
        return {"gain_pct": float(100 * (1 - ma.mean() / pa.mean())), "gain_exante_pct": float(100 * (1 - np.nanmean(mx) / np.nanmean(px))), "mae": float(ma.mean())}
    return summarise


def _clip(V: np.ndarray, C: float) -> np.ndarray:
    n = np.linalg.norm(V, axis=1)
    return V * np.minimum(1.0, C / np.maximum(n, 1e-12))[:, None]


def _mats(vsum: np.ndarray, p: int):
    return vsum[: p * p].reshape(p, p), vsum[p * p:]


def _tau(mult: float, sigma: float, C: float, p: int) -> float:
    """Noise-aware ridge m * sigma * C * sqrt(p): the spectral edge of the p x p noise matrix is about 2 sigma C sqrt(p)."""
    return mult * sigma * C * math.sqrt(p)


def _release(vsum: np.ndarray, sg: float, C: float, g) -> np.ndarray:
    """The one Gaussian release: sum of clipped client vectors + N(0, (sg*C)^2 I)."""
    return vsum + g.normal(0.0, sg * C, size=vsum.shape)


# ---------------------------------------------------------------- part 1: charged / public clip
def private_norm_quantile(norms: np.ndarray, q: float, sigma_count: float, g, lo: float = 1.0, hi: float = 1e7, steps: int = 14) -> float:
    """Noisy bisection on log(norm): each step releases count(norm <= mid) + N(0, sigma_count^2) (sensitivity 1 under add/remove-one-client); one more count at the upper
    end estimates the number of clients. steps + 1 Gaussian releases in total."""
    m_hat = len(norms) + g.normal(0.0, sigma_count)
    a, b = math.log(lo), math.log(hi)
    for _ in range(steps):
        mid = (a + b) / 2
        if (norms <= math.exp(mid)).sum() + g.normal(0.0, sigma_count) < q * m_hat:
            a = mid
        else:
            b = mid
    return math.exp(b)


def _public_vectors(S: dict, B: float, Yc: float, cap: int) -> tuple[np.ndarray, float]:
    """Client vectors from rows clipped by PUBLIC rules (numeric features to +-B, target to +-Yc, the ``cap`` most recent rows) and the worst-case vector norm they allow."""
    Xs, y = S["Xs"].copy(), np.clip(S["y"], -Yc, Yc)
    Xs[:, :N_NUM] = np.clip(Xs[:, :N_NUM], -B, B)
    cl = []
    for k in S["ids"]:
        ix = S["train_idx"][k]
        ix = ix[np.argsort(S["yr"][ix])][-cap:]
        cl.append((Xs[ix], y[ix]))
    xmax2 = N_NUM * B * B + 1.0 + 2.0                                           # numeric block + intercept + one crop and one season indicator
    return _client_vectors(cl), cap * math.sqrt(xmax2 ** 2 + xmax2 * Yc ** 2)


def _part_public_clip(out: dict, df, X0, y, cfg: dict) -> None:
    for T in cfg["origins"]:
        S = _setup(df, X0, y, T, cfg["min_client_rows"], cfg["min_test_rows"])
        summ = _summariser(S)
        p, n_total = S["p"], int(sum(len(c[1]) for c in S["clients"]))
        V = _client_vectors(S["clients"])
        norms = np.linalg.norm(V, axis=1)
        C0 = float(np.quantile(norms, cfg["clip_quantile"]))
        Vp, C_pub = _public_vectors(S, cfg["B"], cfg["Yc"], cfg["cap"])
        n_total_pub = int(sum(len(c[1]) for c in S["clients"]))
        out.setdefault(f"public_clip/origin_{T}", {})["_info"] = [{"C_oracle": C0, "C_public": C_pub, "public_over_oracle": C_pub / C0, "clients": len(S["ids"]), "p": p,
                                                       "public_vector_norm_q90": float(np.quantile(np.linalg.norm(Vp, axis=1), 0.9))}]
        for e in cfg["epsilons"]:
            sg = dp.sigma_for_epsilon(e, 1, cfg["delta"])
            f = cfg["quantile_share"]
            steps = cfg["quantile_steps"]
            sg_r = sg / math.sqrt(1.0 - f)                                      # RDP of the sum of Gaussians: 1/sg^2 = 1/sg_r^2 + (steps+1)/sg_c^2
            sg_c = sg * math.sqrt((steps + 1) / f)
            Vc0 = _clip(V, C0)
            both = lambda w, _summ=summ: {**_summ(w), **{f"{k}_shrunk": v for k, v in _summ(w, cfg["alpha_shrink"]).items()}}  # noqa: E731
            out[f"public_clip/origin_{T}"].setdefault(f"oracle_noiseless_control_eps{e:g}", []).append(both(_solve(Vc0.sum(0), p, n_total, cfg["lam"], _tau(cfg["tau_mult"], sg, C0, p))))
            Vcp = _clip(Vp, C_pub)
            out[f"public_clip/origin_{T}"].setdefault(f"public_noiseless_control_eps{e:g}", []).append(both(_solve(Vcp.sum(0), p, n_total_pub, cfg["lam"], _tau(cfg["tau_mult"], sg, C_pub, p))))
            C_rc = float(np.quantile(np.linalg.norm(Vp, axis=1), cfg["clip_quantile"]))                  # public ROW rules, oracle quantile for C: isolates the row rules from the clip norm
            Vcr = _clip(Vp, C_rc)
            out[f"public_clip/origin_{T}"].setdefault(f"oracle_rowclip_noiseless_control_eps{e:g}", []).append(both(_solve(Vcr.sum(0), p, n_total_pub, cfg["lam"], _tau(cfg["tau_mult"], sg, C_rc, p))))
            for r in range(cfg["n_repeats"]):
                g = np.random.default_rng(cfg["seed"] * 1000 + r)
                wo = _solve(_release(Vc0.sum(0), sg, C0, g), p, n_total, cfg["lam"], _tau(cfg["tau_mult"], sg, C0, p))
                gq = np.random.default_rng(cfg["seed"] * 1000 + 500 + r)
                Cq = private_norm_quantile(norms, cfg["clip_quantile"], sg_c, gq, steps=steps)
                Vcq = _clip(V, Cq)
                wq = _solve(_release(Vcq.sum(0), sg_r, Cq, g), p, n_total, cfg["lam"], _tau(cfg["tau_mult"], sg_r, Cq, p))
                wp = _solve(_release(Vcp.sum(0), sg, C_pub, g), p, n_total_pub, cfg["lam"], _tau(cfg["tau_mult"], sg, C_pub, p))
                wr = _solve(_release(Vcr.sum(0), sg, C_rc, g), p, n_total_pub, cfg["lam"], _tau(cfg["tau_mult"], sg, C_rc, p))
                for tag, w, C_ in (("oracle", wo, C0), ("private_quantile", wq, Cq), ("public_analytic", wp, C_pub), ("oracle_rowclip", wr, C_rc)):
                    out[f"public_clip/origin_{T}"].setdefault(f"{tag}_eps{e:g}", []).append({**summ(w), **{f"{k}_shrunk": v for k, v in summ(w, cfg["alpha_shrink"]).items()},
                                                                                   "clip": C_, "clip_over_oracle": C_ / C0})


# ---------------------------------------------------------------- part 2: canary audit
def epsilon_gaussian_exact(sigma: float, delta: float) -> float:
    """Smallest eps with delta(eps) <= delta for ONE Gaussian mechanism with sensitivity 1 and noise std sigma (Balle & Wang 2018: delta = Phi(-eps*s + 1/(2s)) - e^eps Phi(-eps*s - 1/(2s)), s = sigma)."""
    mu = 1.0 / sigma

    def d(eps):
        return norm.cdf(-eps / mu + mu / 2) - math.exp(eps) * norm.cdf(-eps / mu - mu / 2)
    lo, hi = 0.0, 200.0
    if d(0.0) <= delta:
        return 0.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if d(mid) > delta:
            lo = mid
        else:
            hi = mid
    return hi


def empirical_epsilon_lower(stat_in: np.ndarray, stat_out: np.ndarray, delta: float, alpha: float = 0.05, n_thresholds: int = 200) -> float:
    """One-sided lower bound on epsilon from a threshold test 'canary present if stat > t': t is chosen on the first half of the trials (largest empirical log-ratio with at least
    10 false positives), the bound is evaluated with Clopper-Pearson limits on the second half, log((TPR_lo - delta)/FPR_hi). 0 if the numerator is not positive.
    ``alpha`` is the JOINT miscoverage: each of the two limits is one-sided at ``alpha / 2`` (a union bound), so the lower bound holds with probability >= 1 - alpha.
    (Records made before 2026-12-05 used ``alpha`` on each limit, i.e. only >= 1 - 2 alpha jointly: see docs/26 E1.)"""
    n = len(stat_in) // 2
    thr = np.quantile(np.concatenate([stat_in[:n], stat_out[:n]]), np.linspace(0.5, 0.99999, n_thresholds))
    best_t, best = thr[0], -np.inf
    for t in thr:
        fp, tp = (stat_out[:n] > t).sum(), (stat_in[:n] > t).sum()
        if fp >= 10 and tp > 0:
            v = math.log(tp / fp)
            if v > best:
                best, best_t = v, t
    k_in, k_out, m = int((stat_in[n:] > best_t).sum()), int((stat_out[n:] > best_t).sum()), len(stat_in) - n
    tpr_lo = beta.ppf(alpha / 2, k_in, m - k_in + 1) if k_in > 0 else 0.0
    fpr_hi = beta.ppf(1 - alpha / 2, k_out + 1, m - k_out) if k_out < m else 1.0
    num = tpr_lo - delta
    return float(max(0.0, math.log(num / fpr_hi))) if num > 0 and fpr_hi > 0 else 0.0


def _part_canary(out: dict, df, X0, y, cfg: dict) -> None:
    T = cfg["origins"][-1]
    S = _setup(df, X0, y, T, cfg["min_client_rows"], cfg["min_test_rows"])
    V = _client_vectors(S["clients"])
    C = float(np.quantile(np.linalg.norm(V, axis=1), cfg["clip_quantile"]))
    others = _clip(V, C).sum(0)
    g0 = np.random.default_rng(cfg["seed"] + 4242)
    u = g0.normal(size=V.shape[1])
    u /= np.linalg.norm(u)
    n_tr = cfg["canary_trials"]
    for e in cfg["epsilons"]:
        sg = dp.sigma_for_epsilon(e, 1, cfg["delta"])
        eps_exact = epsilon_gaussian_exact(sg, cfg["delta"])
        arms = {"correct": (u * C, sg), "unclipped_canary_5C": (u * 5 * C, sg), "half_noise": (u * C, sg / 2)}
        for name, (raw, sg_used) in arms.items():
            sens = 5.0 if name == "unclipped_canary_5C" else 1.0                                  # the canary's real sensitivity in units of C
            eps_actual = epsilon_gaussian_exact(sg_used / sens, cfg["delta"])
            can = _clip(raw[None], C)[0] if name != "unclipped_canary_5C" else raw                 # the 'bug' arm skips the clipping step
            if name == "correct":
                assert np.linalg.norm(can) <= C * (1 + 1e-9)
            g = np.random.default_rng(cfg["seed"] + 77)
            s_in = np.array([(_release(others + can, sg_used, C, g) - others) @ u for _ in range(n_tr)])
            s_out = np.array([(_release(others, sg_used, C, g) - others) @ u for _ in range(n_tr)])
            lo = empirical_epsilon_lower(s_in, s_out, cfg["delta"])
            out.setdefault("canary", {}).setdefault(f"eps{e:g}/{name}", []).append({"eps_claimed": e, "eps_exact_gaussian_of_claim": eps_exact, "eps_actual_of_this_arm": eps_actual,
                                                                                       "eps_empirical_lower": lo, "exceeds_claim": float(lo > e), "exceeds_exact_of_claim": float(lo > eps_exact)})


# ---------------------------------------------------------------- part 3: state-level partial pooling
def _pooled_state_solution(A_s, b_s, w_G, lam_s: float) -> np.ndarray:
    p = len(w_G)
    return w_G + np.linalg.solve(A_s + lam_s * np.eye(p), b_s - A_s @ w_G)


def _psd(A: np.ndarray) -> np.ndarray:
    A = (A + A.T) / 2
    w, V = np.linalg.eigh(A)
    return (V * np.maximum(w, 0.0)) @ V.T


def _part_pooling(out: dict, df, X0, y, cfg: dict) -> None:
    for T in cfg["origins"]:
        S = _setup(df, X0, y, T, cfg["min_client_rows"], cfg["min_test_rows"])
        summ = _summariser(S)
        p, ids = S["p"], S["ids"]
        n_total = int(sum(len(c[1]) for c in S["clients"]))
        V = _client_vectors(S["clients"])
        states = sorted(set(S["state_of"]))
        sidx = {s: [i for i, st in enumerate(S["state_of"]) if st == s] for s in states}
        tag = f"pooling/origin_{T}"

        state_of = S["state_of"]
        A_all = [_mats(V[sidx[s]].sum(0), p)[0] for s in states]
        scale = float(np.mean([np.trace(A) / p for A in A_all]))                  # typical per-direction curvature of a state's X'X
        # non-private
        vG = V.sum(0)
        wG = _solve(vG, p, n_total, cfg["lam"], repair=False)
        out.setdefault(tag, {}).setdefault("nonprivate_global", []).append({**summ(wG), **{f"{k}_shrunk": v for k, v in summ(wG, cfg["alpha_shrink"]).items()}})
        for kap in cfg["kappas"]:
            Wm = {}
            for s in states:
                A_s, b_s = _mats(V[sidx[s]].sum(0), p)
                Wm[s] = _pooled_state_solution(A_s, b_s, wG, kap * scale)
            out[tag].setdefault(f"nonprivate_partial_kappa{kap:g}", []).append({**summ([Wm[st] for st in state_of]), **{f"{k}_shrunk": v for k, v in summ([Wm[st] for st in state_of], cfg["alpha_shrink"]).items()}})
        val_scores = {}
        for kap in cfg["kappas"]:
            Wm = {}
            for s_ in states:
                A_s, b_s = _mats(V[sidx[s_]].sum(0), p)
                Wm[s_] = _pooled_state_solution(A_s, b_s, wG, kap * scale)
            errs = []
            for i, k in enumerate(ids):
                vi = S["val_idx"][k]
                if len(vi):
                    errs.append(np.abs(S["Xs"][vi] @ Wm[state_of[i]] - S["y"][vi]).mean())
            val_scores[kap] = float(np.mean(errs))
        kap_sel = min(val_scores, key=val_scores.get)
        out[tag].setdefault("nonprivate_partial_selected_on_validation", []).append({**out[tag][f"nonprivate_partial_kappa{kap_sel:g}"][-1], "kappa_selected": kap_sel})
        # private: one release of [global sum, per-state sums]; the clipped vector of a client enters two blocks, so the L2 sensitivity is sqrt(2) C
        c0 = float(np.quantile(np.linalg.norm(V, axis=1), cfg["clip_quantile"]))
        Vc = _clip(V, c0)
        for e in cfg["epsilons"]:
            sg = dp.sigma_for_epsilon(e, 1, cfg["delta"])
            sg2 = sg * math.sqrt(2.0)
            tau = _tau(cfg["tau_mult"], sg2, c0, p)
            for r in range(cfg["n_repeats"]):
                g = np.random.default_rng(cfg["seed"] * 1000 + r)
                vG_n = _release(Vc.sum(0), sg2, c0, g)
                wG_n = _solve(vG_n, p, n_total, cfg["lam"], tau)
                w_only = _solve(_release(Vc.sum(0), sg, c0, np.random.default_rng(cfg["seed"] * 1000 + r)), p, n_total, cfg["lam"], _tau(cfg["tau_mult"], sg, c0, p))
                out[tag].setdefault(f"private_global_only_eps{e:g}", []).append({**summ(w_only), **{f"{k}_shrunk": v for k, v in summ(w_only, cfg["alpha_shrink"]).items()}})
                out[tag].setdefault(f"private_global_same_release_eps{e:g}", []).append({**summ(wG_n), **{f"{k}_shrunk": v for k, v in summ(wG_n, cfg["alpha_shrink"]).items()}})
                Sn = {s: _release(Vc[sidx[s]].sum(0), sg2, c0, g) for s in states}
                for kap in cfg["kappas"]:
                    Wm = {}
                    for s in states:
                        A_s, b_s = _mats(Sn[s], p)
                        Wm[s] = _pooled_state_solution(_psd(A_s), b_s, wG_n, tau + kap * scale)
                    out[tag].setdefault(f"private_partial_kappa{kap:g}_eps{e:g}", []).append(
                        {**summ([Wm[st] for st in state_of]), **{f"{k}_shrunk": v for k, v in summ([Wm[st] for st in state_of], cfg["alpha_shrink"]).items()}})
        out[tag].setdefault("_info", []).append({"states": len(states), "clients": len(ids), "clients_per_state_median": float(np.median([len(v) for v in sidx.values()])), "scale": scale})


# ---------------------------------------------------------------- part 4: fixed-size cohorts
def dp_fedavg_fixed(clients, rounds: int, epochs: int, lr: float, lam: float, batch: int, clip: float, sigma: float, cohort: int, seed: int = 0) -> np.ndarray:
    """DP-FedAvg with a FIXED-SIZE cohort drawn uniformly without replacement each round; clipped updates summed, N(0, (sigma*C)^2 I) added, divided by the (public) cohort size.
    Its privacy accounting here uses NO amplification credit (``dp.sigma_for_epsilon(eps, rounds, delta)``), which holds for any cohort rule."""
    rng = np.random.default_rng(seed)
    noise_rng = np.random.default_rng(seed + 10_000)
    pick_rng = np.random.default_rng(seed + 20_000)
    p = clients[0][0].shape[1]
    w = np.zeros(p)
    for _ in range(rounds):
        total = np.zeros(p)
        for i in pick_rng.choice(len(clients), size=cohort, replace=False):
            X, yy = clients[i]
            total += dp.clip_update(fl.local_sgd(w, X, yy, epochs, lr, lam, batch, rng) - w, clip)
        w = w + (total + noise_rng.normal(0.0, sigma * clip, size=p)) / cohort
    return w


def _part_fixed_size(out: dict, df, X0, y, cfg: dict) -> None:
    T = cfg["fed_origin"]
    S = _setup(df, X0, y, T, cfg["min_client_rows"], cfg["min_test_rows"])
    summ = _summariser(S)
    cl, p = S["clients"], S["p"]
    K, q, rounds = len(cl), cfg["client_frac"], cfg["rounds"]
    cohort = int(round(q * K))
    out.setdefault("fixed_size", {})["_info"] = [{"clients": K, "cohort": cohort, "rounds": rounds, "q": q, "params": p}]
    for e in cfg["epsilons"]:
        out["fixed_size"].setdefault(f"sigma_eps{e:g}", []).append({"sigma_poisson_amplified": dp.sigma_for_epsilon_subsampled(e, q, rounds, cfg["delta"]),
                                                                   "sigma_no_amplification": dp.sigma_for_epsilon(e, rounds, cfg["delta"])})
    for rep in range(cfg["fed_repeats"]):
        s = cfg["seed"] + rep
        norms, w = [], np.zeros(p)
        rng = np.random.default_rng(s)
        for _ in range(min(rounds, 20)):                                       # clipping-norm pilot, uncharged, as in the earlier DP-FedAvg runs
            loc = [fl.local_sgd(w, X, yy, cfg["epochs"], cfg["lr"], cfg["lam"], cfg["batch"], rng) for X, yy in cl]
            norms += [float(np.linalg.norm(wk - w)) for wk in loc]
            w = np.mean(loc, axis=0)
        clip = float(np.quantile(norms, cfg["clip_quantile"]))
        for e in cfg["epsilons"]:
            sg_p = dp.sigma_for_epsilon_subsampled(e, q, rounds, cfg["delta"])
            sg_u = dp.sigma_for_epsilon(e, rounds, cfg["delta"])
            w_p = dp.dp_fedavg_sampled(cl, rounds, cfg["epochs"], cfg["lr"], cfg["lam"], cfg["batch"], clip, sg_p, q, seed=s)
            w_fu = dp_fedavg_fixed(cl, rounds, cfg["epochs"], cfg["lr"], cfg["lam"], cfg["batch"], clip, sg_u, cohort, seed=s)
            w_fp = dp_fedavg_fixed(cl, rounds, cfg["epochs"], cfg["lr"], cfg["lam"], cfg["batch"], clip, sg_p, cohort, seed=s)
            for name, w_ in (("poisson_amplified", w_p), ("fixed_size_no_amplification", w_fu), ("fixed_size_with_poisson_sigma_NOT_VALID", w_fp)):
                out["fixed_size"].setdefault(f"{name}_eps{e:g}", []).append(summ(w_))


def run(csv_path, seed: int = 0, n_repeats: int = 20, parts=("public_clip", "canary", "pooling", "fixed_size"), era=(2008, 2018), origins=(2012, 2014), min_crop_rows: int = 1500,
        min_client_rows: int = 30, min_test_rows: int = 5, lam: float = 0.01, tau_mult: float = 2.0, epsilons=(1.0, 4.0, 16.0), delta: float = 1e-5, clip_quantile: float = 0.9,
        alpha_shrink: float = 0.7, quantile_share: float = 0.1, quantile_steps: int = 14, B: float = 3.0, Yc: float = 3.0, cap: int = 150, canary_trials: int = 20_000,
        kappas=(0.1, 1.0, 10.0), fed_origin: int = 2014, fed_repeats: int = 3, rounds: int = 60, epochs: int = 2, lr: float = 0.05, batch: int = 32, client_frac: float = 0.1) -> dict:
    warnings.filterwarnings("ignore")
    df, X0, y = _prep(csv_path, era, min_crop_rows)
    cfg = dict(seed=seed, n_repeats=n_repeats, origins=tuple(origins), min_client_rows=min_client_rows, min_test_rows=min_test_rows, lam=lam, tau_mult=tau_mult,
               epsilons=tuple(epsilons), delta=delta, clip_quantile=clip_quantile, alpha_shrink=alpha_shrink, quantile_share=quantile_share, quantile_steps=quantile_steps,
               B=B, Yc=Yc, cap=cap, canary_trials=canary_trials, kappas=tuple(kappas), fed_origin=fed_origin, fed_repeats=fed_repeats, rounds=rounds, epochs=epochs,
               lr=lr, batch=batch, client_frac=client_frac)
    out: dict = {}
    if "public_clip" in parts:
        _part_public_clip(out, df, X0, y, cfg)
    if "canary" in parts:
        _part_canary(out, df, X0, y, cfg)
    if "pooling" in parts:
        _part_pooling(out, df, X0, y, cfg)
    if "fixed_size" in parts:
        _part_fixed_size(out, df, X0, y, cfg)
    summary = {grp: {arm: {k: stats.mean_ci([v[k] for v in vals]) for k in vals[0]} for arm, vals in arms.items()} for grp, arms in out.items()}
    return {"protocol": {"panel": "DES national panel, era 2008-2018, clients = (state, district)", "parts": list(parts), "origins": list(origins), "epsilons": list(epsilons),
                         "delta": delta, "noise_repeats": n_repeats, "quantile_share": quantile_share, "quantile_steps": quantile_steps,
                         "public_rules": {"feature_clip": B, "target_clip": Yc, "row_cap": cap}, "canary_trials": canary_trials, "pooling_kappas": list(kappas),
                         "note": "clip norms of the 'oracle' arm and of the DP-FedAvg pilot are uncharged; the canary audit checks the implementation of the release, it does not prove privacy"},
            "results": summary}


__all__ = ["run"]
