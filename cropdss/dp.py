"""Client-level differentially private FedAvg (Gaussian mechanism) with an exact Renyi-DP accountant, plus a loss-threshold membership audit.

DP-FedAvg (McMahan et al. 2018 style): every round each participating client sends Delta_k = w_k - w; the server clips ||Delta_k|| <= C, adds
N(0, sigma^2 C^2 I) to the SUM and divides by the number of clients K (fixed weights, so the sensitivity of the sum to adding/removing one client is C).
Accountant (all K clients take part every round, i.e. NO client sampling): one round of the Gaussian mechanism with noise multiplier sigma is
(alpha, alpha / (2 sigma^2))-RDP; T rounds compose additively; (alpha, rho)-RDP gives (rho + log(1/delta)/(alpha-1), delta)-DP. Subsampled-Gaussian
accounting for client sampling is ``rdp_subsampled_gaussian`` / ``epsilon_subsampled`` below (Poisson sampling, add/remove adjacency). This protects whole clients (a district's entire data), not individual rows, and with
only nine clients the noise-to-signal ratio is large: that is a finding, not a bug.

Membership audit: the loss-threshold attack (Yeom et al. 2018): a row is guessed to be a training member if its loss is low. AUC 0.5 = no
leakage detected; the audit is only meaningful with a POSITIVE CONTROL (a model known to overfit) on which it must find leakage.
"""

from __future__ import annotations

import math

import numpy as np

from . import federated as fl


def clip_update(delta: np.ndarray, c: float) -> np.ndarray:
    n = float(np.linalg.norm(delta))
    return delta if n <= c else delta * (c / n)


def dp_fedavg(clients, rounds: int, epochs: int, lr: float, lam: float, batch: int, clip: float, sigma: float, seed: int = 0, track=None):
    """DP-FedAvg with equal client weights; ``sigma = 0`` gives clipped, noise-free FedAvg. Returns w (and the per-round ``track`` values)."""
    rng = np.random.default_rng(seed)
    noise_rng = np.random.default_rng(seed + 10_000)
    p = clients[0][0].shape[1]
    w = np.zeros(p)
    k = len(clients)
    hist = []
    for _ in range(rounds):
        deltas = [clip_update(fl.local_sgd(w, X, y, epochs, lr, lam, batch, rng) - w, clip) for X, y in clients]
        w = w + (np.sum(deltas, axis=0) + noise_rng.normal(0.0, sigma * clip, size=p)) / k
        if track is not None:
            hist.append(track(w))
    return (w, hist) if track is not None else w


def rdp_gaussian(sigma: float, rounds: int, alpha: float) -> float:
    """RDP of order alpha of ``rounds`` compositions of the Gaussian mechanism with noise multiplier sigma (sensitivity 1 in units of sigma*C)."""
    return rounds * alpha / (2.0 * sigma ** 2)


def epsilon(sigma: float, rounds: int, delta: float, alphas=None) -> float:
    """(epsilon, delta)-DP guarantee from the RDP curve, minimised over a fine grid of orders (and the closed-form optimum)."""
    if sigma <= 0:
        return float("inf")
    grid = np.concatenate([1 + np.logspace(-3, 3, 4000)]) if alphas is None else np.asarray(alphas, dtype=float)
    eps = rdp_gaussian(sigma, rounds, grid) + math.log(1.0 / delta) / (grid - 1.0)
    a_star = 1.0 + math.sqrt(2.0 * sigma ** 2 * math.log(1.0 / delta) / rounds)
    eps_star = rdp_gaussian(sigma, rounds, a_star) + math.log(1.0 / delta) / (a_star - 1.0)
    return float(min(eps.min(), eps_star))


def sigma_for_epsilon(target_eps: float, rounds: int, delta: float) -> float:
    """Smallest noise multiplier giving epsilon <= target (bisection on the monotone accountant)."""
    lo, hi = 1e-3, 1e4
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if epsilon(mid, rounds, delta) > target_eps:
            lo = mid
        else:
            hi = mid
    return hi


def auc_from_scores(member_scores: np.ndarray, non_member_scores: np.ndarray) -> float:
    """P(score of a random member > score of a random non-member) with ties counted 1/2 (Mann-Whitney), in [0, 1]."""
    m, n = np.asarray(member_scores, dtype=float), np.asarray(non_member_scores, dtype=float)
    allv = np.concatenate([m, n])
    ranks = _rankdata(allv)
    return float((ranks[: len(m)].sum() - len(m) * (len(m) + 1) / 2) / (len(m) * len(n)))


def _rankdata(x: np.ndarray) -> np.ndarray:
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x))
    sx = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and sx[j + 1] == sx[i]:
            j += 1
        ranks[order[i: j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return ranks


def membership_auc(loss_members: np.ndarray, loss_non_members: np.ndarray, n_boot: int = 500, seed: int = 0) -> dict:
    """Loss-threshold membership attack: score = -loss (low loss => member). Returns AUC, a bootstrap 95 % interval and the best attack advantage."""
    sm, sn = -np.asarray(loss_members, dtype=float), -np.asarray(loss_non_members, dtype=float)
    g = np.random.default_rng(seed)
    boots = [auc_from_scores(g.choice(sm, len(sm)), g.choice(sn, len(sn))) for _ in range(n_boot)]
    thr = np.unique(np.concatenate([sm, sn]))
    adv = max(float((sm >= t).mean() - (sn >= t).mean()) for t in thr)
    return {"auc": auc_from_scores(sm, sn), "lo": float(np.quantile(boots, 0.025)), "hi": float(np.quantile(boots, 0.975)), "advantage": adv,
            "n_members": int(len(sm)), "n_non_members": int(len(sn))}


# ---------------------------------------------------------------- client sampling (Poisson-subsampled Gaussian mechanism)
def rdp_subsampled_gaussian(sigma: float, q: float, alpha: int) -> float:
    """RDP of one round of the Gaussian mechanism with noise multiplier ``sigma`` applied to a Poisson subsample (each client independently with
    probability ``q``), integer order ``alpha`` >= 2 (Mironov, Talwar & Zhang 2019, Thm 5 / Abadi et al. 2016): log(A_alpha)/(alpha-1) with
    A_alpha = sum_k C(alpha, k) (1-q)^(alpha-k) q^k exp((k^2 - k) / (2 sigma^2)). q = 1 reduces to alpha / (2 sigma^2)."""
    if not 0.0 < q <= 1.0:
        raise ValueError("q must be in (0, 1]")
    if alpha < 2 or int(alpha) != alpha:
        raise ValueError("alpha must be an integer >= 2")
    if q == 1.0:
        return alpha / (2.0 * sigma ** 2)
    k = np.arange(alpha + 1)
    log_binom = np.array([math.lgamma(alpha + 1) - math.lgamma(i + 1) - math.lgamma(alpha - i + 1) for i in k])
    terms = log_binom + (alpha - k) * math.log1p(-q) + k * math.log(q) + (k * k - k) / (2.0 * sigma ** 2)
    m = float(terms.max())
    return (m + math.log(float(np.exp(terms - m).sum()))) / (alpha - 1)


def epsilon_subsampled(sigma: float, q: float, rounds: int, delta: float, max_alpha: int = 256, tight: bool = False) -> float:
    """(epsilon, delta)-DP of ``rounds`` rounds of the subsampled Gaussian mechanism: min over integer orders of rounds * RDP(alpha) + log(1/delta)/(alpha-1).
    ``tight=False``: the classical conversion eps = RDP + log(1/delta)/(alpha-1) (valid, conservative). ``tight=True``: the improved conversion of Balle et al. (2020),
    eps = RDP + log((alpha-1)/alpha) - (log(delta) + log(alpha))/(alpha-1), also valid and never larger (used to report how conservative the classical bound is)."""
    if sigma <= 0:
        return float("inf")
    if tight:
        return float(min(rounds * rdp_subsampled_gaussian(sigma, q, a) + math.log((a - 1.0) / a) - (math.log(delta) + math.log(a)) / (a - 1.0)
                         for a in range(2, max_alpha + 1)))
    return float(min(rounds * rdp_subsampled_gaussian(sigma, q, a) + math.log(1.0 / delta) / (a - 1.0) for a in range(2, max_alpha + 1)))


def sigma_for_epsilon_subsampled(target_eps: float, q: float, rounds: int, delta: float) -> float:
    lo, hi = 1e-2, 1e3
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        if epsilon_subsampled(mid, q, rounds, delta) > target_eps:
            lo = mid
        else:
            hi = mid
    return hi


def dp_fedavg_sampled(clients, rounds: int, epochs: int, lr: float, lam: float, batch: int, clip: float, sigma: float, q: float, seed: int = 0, track=None):
    """DP-FedAvg with Poisson client sampling: each client takes part in a round with probability ``q``; the clipped updates of the sampled clients are summed,
    N(0, sigma^2 C^2 I) is added and the result is divided by the EXPECTED cohort size q*K (fixed denominator, so the sensitivity of the sum stays C)."""
    rng = np.random.default_rng(seed)
    noise_rng = np.random.default_rng(seed + 10_000)
    pick_rng = np.random.default_rng(seed + 20_000)
    p = clients[0][0].shape[1]
    w = np.zeros(p)
    k = len(clients)
    hist = []
    for _ in range(rounds):
        take = pick_rng.random(k) < q
        total = np.zeros(p)
        for i in np.flatnonzero(take):
            X, y = clients[i]
            total += clip_update(fl.local_sgd(w, X, y, epochs, lr, lam, batch, rng) - w, clip)
        w = w + (total + noise_rng.normal(0.0, sigma * clip, size=p)) / (q * k)
        if track is not None:
            hist.append(track(w))
    return (w, hist) if track is not None else w
