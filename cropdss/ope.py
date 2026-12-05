"""Off-policy evaluation (OPE) for logged recommendation data.

Question answered: before a new recommendation policy touches real farmers, can its value be estimated from the data logged under
the OLD policy? Estimators take, for each logged decision i: the context, the logged action ``a_i``, the realised reward ``r_i``, the
logging propensity ``b(a_i|x_i)`` and the evaluated policy's action probabilities ``pi(.|x_i)`` (an (n, K) matrix).

  dm       direct method: mean_i sum_a pi(a|x_i) qhat(x_i, a)                      (biased if the reward model is wrong)
  ips      inverse-propensity: mean_i pi(a_i|x_i)/b(a_i|x_i) * r_i                 (unbiased under positivity; high variance)
  snips    self-normalised IPS                                                     (small bias, much lower variance)
  ips_clip IPS with weights clipped at ``clip``                                    (bias-variance trade-off)
  dr       doubly robust: dm + mean_i w_i (r_i - qhat(x_i, a_i))                   (unbiased if EITHER qhat or b is right)

Positivity is the safety-critical condition: if the evaluated policy puts probability on an action the logging policy never took
(``support_gap``), no estimator can see that mass; only the (extrapolating) direct method returns a number. The conformal set
used for safe exploration in ``cropdss.bandit`` fixes the logging support inside the set, so policies that stay in the set are evaluable.
"""

from __future__ import annotations

import numpy as np


def importance_weights(pi: np.ndarray, b_logged: np.ndarray, actions: np.ndarray) -> np.ndarray:
    """w_i = pi(a_i | x_i) / b(a_i | x_i); a zero logging propensity with positive target mass gives +inf."""
    pi, b_logged, actions = np.asarray(pi, dtype=float), np.asarray(b_logged, dtype=float), np.asarray(actions)
    num = pi[np.arange(len(actions)), actions]
    with np.errstate(divide="ignore", invalid="ignore"):
        w = np.where(num == 0.0, 0.0, num / b_logged)
    return w


def support_gap(pi: np.ndarray, b_probs: np.ndarray) -> float:
    """Mean probability mass the evaluated policy puts on actions the logging policy gives probability 0 (positivity violation)."""
    pi, b_probs = np.asarray(pi, dtype=float), np.asarray(b_probs, dtype=float)
    return float((pi * (b_probs == 0.0)).sum(axis=1).mean())


def effective_sample_size(w: np.ndarray) -> float:
    """Kish effective sample size of the importance weights: (sum w)^2 / sum w^2."""
    w = np.asarray(w, dtype=float)
    s2 = float((w ** 2).sum())
    return float(w.sum() ** 2 / s2) if s2 > 0 else 0.0


def direct_method(pi: np.ndarray, qhat: np.ndarray) -> float:
    return float((np.asarray(pi) * np.asarray(qhat)).sum(axis=1).mean())


def ips(rewards, w) -> float:
    return float(np.mean(np.asarray(w) * np.asarray(rewards)))


def snips(rewards, w) -> float:
    w = np.asarray(w, dtype=float)
    return float((w * np.asarray(rewards)).sum() / w.sum()) if w.sum() > 0 else float("nan")


def ips_clipped(rewards, w, clip: float) -> float:
    return float(np.mean(np.minimum(np.asarray(w), clip) * np.asarray(rewards)))


def doubly_robust(pi: np.ndarray, qhat: np.ndarray, rewards, actions, w) -> float:
    """DM plus the importance-weighted residual of the reward model on the logged action."""
    qa = np.asarray(qhat)[np.arange(len(actions)), np.asarray(actions)]
    return float(direct_method(pi, qhat) + np.mean(np.asarray(w) * (np.asarray(rewards) - qa)))


def switch_dr(pi: np.ndarray, qhat: np.ndarray, rewards, actions, w, tau: float = 10.0) -> float:
    """Switch-DR (Wang, Agarwal & Dudik 2017, in spirit): doubly robust where the importance weight is at most ``tau``, the direct method where it is larger."""
    qa = np.asarray(qhat)[np.arange(len(actions)), np.asarray(actions)]
    w = np.asarray(w, dtype=float)
    dm = (np.asarray(pi) * np.asarray(qhat)).sum(axis=1)
    return float(np.mean(dm + np.where(w <= tau, w * (np.asarray(rewards) - qa), 0.0)))


def dr_os(pi: np.ndarray, qhat: np.ndarray, rewards, actions, w, lam: float = 10.0) -> float:
    """DR with optimistic shrinkage (Su et al. 2020, in spirit): the weight w is replaced by lam * w / (w^2 + lam), which equals w for small w and decays for large w."""
    qa = np.asarray(qhat)[np.arange(len(actions)), np.asarray(actions)]
    w = np.asarray(w, dtype=float)
    ws = lam * w / (w * w + lam)
    dm = (np.asarray(pi) * np.asarray(qhat)).sum(axis=1)
    return float(np.mean(dm + ws * (np.asarray(rewards) - qa)))


def weighted_cvar(values, weights, tau: float = 0.1) -> float:
    """CVaR of the LOWER tail (mean of the worst ``tau`` share) of ``values`` under normalised nonnegative ``weights`` (self-normalised importance weights for off-policy
    evaluation; all ones for a plain sample)."""
    v, w = np.asarray(values, dtype=float), np.asarray(weights, dtype=float)
    o = np.argsort(v)
    v, w = v[o], w[o] / w.sum()
    before = np.concatenate([[0.0], np.cumsum(w)[:-1]])
    mass = np.clip(np.minimum(w, tau - before), 0.0, None)
    return float((mass * v).sum() / tau)


def estimate_all(pi, qhat, rewards, actions, b_logged, clip: float = 20.0) -> dict:
    """All estimators for one evaluated policy, plus diagnostics (ESS of the weights, positivity gap handled by the caller)."""
    w = importance_weights(pi, b_logged, actions)
    finite = np.isfinite(w)
    if not finite.all():                      # target mass on an action with zero logging propensity: IPS-type estimators undefined
        nan = float("nan")
        return {"dm": direct_method(pi, qhat), "ips": nan, "snips": nan, "ips_clip": nan, "dr": nan, "ess": 0.0, "max_w": float("inf")}
    return {"dm": direct_method(pi, qhat), "ips": ips(rewards, w), "snips": snips(rewards, w), "ips_clip": ips_clipped(rewards, w, clip),
            "dr": doubly_robust(pi, qhat, rewards, actions, w), "ess": effective_sample_size(w), "max_w": float(np.max(w))}


def interval(values: np.ndarray, level: float = 0.95, clusters: np.ndarray | None = None) -> tuple[float, float]:
    """Normal-approximation interval for the mean of per-decision contributions. With ``clusters`` (e.g. the season id) the
    contributions are first averaged within a cluster and the interval treats clusters as the independent units: decisions in the
    same season share one market draw, so treating them as independent understates the uncertainty."""
    v = np.asarray(values, dtype=float)
    z = 1.959963984540054 if level == 0.95 else None
    if z is None:
        raise ValueError("only the 95 % level is implemented")
    if clusters is not None:
        c = np.asarray(clusters)
        ids = np.unique(c)
        v = np.array([v[c == u].mean() for u in ids])
    m, se = float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))
    return m - z * se, m + z * se


def evaluable(pi: np.ndarray, b_probs: np.ndarray, max_gap: float = 0.05) -> bool:
    """Gate to apply before trusting any off-policy number: refuse to evaluate a policy that puts more than ``max_gap`` of its
    probability mass on actions the logging policy never takes (estimates then silently miss that mass)."""
    return support_gap(pi, b_probs) <= max_gap


def _propensity_model(model: str, c: float = 10.0):
    """Propensity learners: ``logit`` (multinomial logistic), ``gbt`` (histogram boosting, 150 iterations), ``gbt_reg`` (shallow, strongly regularised,
    early-stopped boosting) and ``gbt_cal`` (boosting wrapped in 3-fold sigmoid calibration)."""
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression

    if model == "gbt":
        return HistGradientBoostingClassifier(max_iter=150, learning_rate=0.1, random_state=0)
    if model == "gbt_reg":
        return HistGradientBoostingClassifier(max_iter=60, max_depth=2, learning_rate=0.1, l2_regularization=1.0, min_samples_leaf=50, early_stopping=True, random_state=0)
    if model == "gbt_cal":
        return CalibratedClassifierCV(HistGradientBoostingClassifier(max_iter=150, learning_rate=0.1, random_state=0), method="sigmoid", cv=3)
    if model == "logit":
        return LogisticRegression(C=c, max_iter=3000)
    raise ValueError(f"unknown propensity model: {model}")


def estimate_propensities(feat_fit: np.ndarray, actions_fit: np.ndarray, feat_eval: np.ndarray, allowed_eval: np.ndarray | None, n_actions: int,
                          min_prob: float = 0.02, c: float = 10.0, model: str = "logit") -> np.ndarray:
    """Estimated logging propensities b_hat(.|x) when the log did not record them: multinomial logistic regression on ``feat_fit``/``actions_fit``,
    predicted on ``feat_eval`` (cross-fit by passing different rows; ``model``: see ``_propensity_model``), zeroed outside ``allowed_eval`` (the conformal set, known at decision time), floored at
    ``min_prob`` inside it and renormalised. A wrong propensity model biases every IPS-type estimator, so compare against the true propensities in simulation."""
    try:
        clf = _propensity_model(model, c).fit(feat_fit, actions_fit)
    except ValueError:
        if model != "gbt_cal":
            raise
        clf = _propensity_model("gbt_reg", c).fit(feat_fit, actions_fit)       # a rare action has < 3 rows: 3-fold calibration is impossible, fall back to the regularised learner
    P = np.zeros((len(feat_eval), n_actions))
    P[:, clf.classes_] = clf.predict_proba(feat_eval)
    if allowed_eval is not None:
        allowed = np.asarray(allowed_eval, dtype=bool)
        P = np.where(allowed, np.maximum(P, min_prob), 0.0)
    else:
        P = np.maximum(P, min_prob)
    return P / P.sum(axis=1, keepdims=True)
