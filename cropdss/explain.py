"""Verifiable explanations (Paper 5 kernel): attributions with checked properties, faithfulness metrics, bound-respecting counterfactuals,
and an explanation record whose every claim can be re-computed by ``verify_record``.

Nothing in an explanation is typed by hand: numbers come from the model, the conformal set and the knowledge base (``KnowledgeBase.rule_trace`` carries
the source and licence of each rule). This module covers the COMPUTATIONAL half of Paper 5; whether explanations help extension officers needs a
user study (ethics approval, partners) and is NOT addressed here.

Attribution = permutation-sampling Shapley values for any black-box scalar function f (e.g. the predicted-class probability). For each sampled
permutation a baseline row is drawn from the background set and features are switched from baseline to x one at a time; the marginal contributions
telescope, so efficiency (sum phi = f(x) - E f(baseline)) holds EXACTLY for every sample size.
"""

from __future__ import annotations

import numpy as np

from .constants import HARD_BOUNDS


def shapley_sampling(f, x: np.ndarray, background: np.ndarray, n_perm: int = 100, seed: int = 0, groups: list | None = None):
    """phi (n_players,) and the baseline value E f(b); f maps an (n, d) array to (n,). ``groups`` (list of column-index lists) makes each group ONE player that
    switches from baseline to x as a block (e.g. all one-hot columns of a categorical variable); default = one player per column (unchanged behaviour)."""
    x = np.asarray(x, dtype=float)
    bg = np.asarray(background, dtype=float)
    d = len(x)
    groups = [[j] for j in range(d)] if groups is None else [list(c) for c in groups]
    n = len(groups)
    g = np.random.default_rng(seed)
    perms = np.array([g.permutation(n) for _ in range(n_perm)])
    bases = bg[g.integers(0, len(bg), n_perm)]
    steps = np.repeat(bases[:, None, :], n + 1, axis=1)                     # (n_perm, n+1, d): step 0 = baseline
    for k in range(n):
        for p in range(n_perm):
            for c in groups[perms[p, k]]:
                steps[p, k + 1:, c] = x[c]                                  # player perms[p, k] switches on at step k+1
    vals = np.asarray(f(steps.reshape(-1, d)), dtype=np.float64).reshape(n_perm, n + 1)      # float64: models such as XGBoost return float32
    contrib = np.diff(vals, axis=1)                                         # (n_perm, n)
    phi = np.zeros(n)
    for p in range(n_perm):
        phi[perms[p]] += contrib[p]
    return phi / n_perm, float(vals[:, 0].mean())


def exact_shapley(f, x: np.ndarray, background: np.ndarray, groups: list | None = None) -> tuple[np.ndarray, float]:
    """Exact interventional Shapley values by enumerating all 2^n coalitions of players (columns, or column groups); v(S) = mean over the background rows of
    f(x on S, background elsewhere). Feasible for n <= ~12 players. Returns (phi, v(empty set)); sum(phi) + v(empty) = f(x) up to float error."""
    from math import factorial
    x = np.asarray(x, dtype=float)
    bg = np.asarray(background, dtype=float)
    d = len(x)
    groups = [[j] for j in range(d)] if groups is None else [list(c) for c in groups]
    n = len(groups)
    masks = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(bool)             # row m: players present in coalition m (bit i of m)
    colmask = np.zeros((2 ** n, d), dtype=bool)
    for gi, cols in enumerate(groups):
        colmask[:, cols] = masks[:, [gi]]
    Z = np.where(colmask[:, None, :], x[None, None, :], bg[None, :, :])
    v = np.asarray(f(Z.reshape(-1, d)), dtype=np.float64).reshape(2 ** n, len(bg)).mean(axis=1)
    size = masks.sum(axis=1)
    w = np.array([factorial(k) * factorial(n - k - 1) / factorial(n) for k in range(n)])
    phi = np.zeros(n)
    for i in range(n):
        with_i = np.flatnonzero(masks[:, i])
        without = with_i ^ (1 << i)
        phi[i] = float(np.sum(w[size[without]] * (v[with_i] - v[without])))
    return phi, float(v[0])


def categorical_baseline(X: np.ndarray, cat_cols: list[int]) -> np.ndarray:
    """Baseline row for deletion/insertion: column mean for numeric features, the MODE (an observed category code) for categorical ones. The plain mean row
    contains codes such as 11.4 that are no category at all."""
    X = np.asarray(X, dtype=float)
    b = X.mean(axis=0)
    for j in cat_cols:
        vals, cnt = np.unique(X[:, j], return_counts=True)
        b[j] = vals[int(np.argmax(cnt))]
    return b


def exact_linear_shapley(w: np.ndarray, x: np.ndarray, background_mean: np.ndarray) -> np.ndarray:
    """Closed form for f(x) = w.x + b with a fixed baseline: phi_i = w_i (x_i - baseline_i)."""
    return np.asarray(w, dtype=float) * (np.asarray(x, dtype=float) - np.asarray(background_mean, dtype=float))


def additivity_gap(phi: np.ndarray, base: float, fx: float) -> float:
    return float(abs(np.sum(phi) + base - fx))


def _auc(curve: np.ndarray) -> float:
    c = np.asarray(curve, dtype=float)
    return float(np.sum((c[1:] + c[:-1]) / 2.0) / (len(c) - 1))


def deletion_insertion(f, x: np.ndarray, order: np.ndarray, baseline: np.ndarray) -> tuple[float, float]:
    """Area under f along 'delete features in this order (replace by baseline)' and 'insert features in this order starting from baseline'.
    A faithful ranking makes the deletion area SMALL and the insertion area LARGE (f falls fast / rises fast)."""
    d = len(x)
    z_del = np.tile(np.asarray(x, dtype=float), (d + 1, 1))
    z_ins = np.tile(np.asarray(baseline, dtype=float), (d + 1, 1))
    for k in range(d):
        z_del[k + 1:, order[k]] = baseline[order[k]]
        z_ins[k + 1:, order[k]] = x[order[k]]
    return _auc(f(z_del)), _auc(f(z_ins))


def faithfulness(f, X: np.ndarray, attributions: np.ndarray, baseline: np.ndarray, n_random: int = 20, seed: int = 0) -> dict:
    """Mean deletion/insertion areas for the attribution ranking (|phi| descending) vs random rankings, over the rows of X.
    ``gain_*`` > 0 means the attribution beats random ordering."""
    g = np.random.default_rng(seed)
    d = X.shape[1]
    dels, inss, rdel, rins = [], [], [], []
    for x, phi in zip(X, attributions, strict=True):
        a, b = deletion_insertion(f, x, np.argsort(-np.abs(phi)), baseline)
        dels.append(a)
        inss.append(b)
        rr = [deletion_insertion(f, x, g.permutation(d), baseline) for _ in range(n_random)]
        rdel.append(np.mean([r[0] for r in rr]))
        rins.append(np.mean([r[1] for r in rr]))
    return {"deletion_auc": float(np.mean(dels)), "random_deletion_auc": float(np.mean(rdel)), "insertion_auc": float(np.mean(inss)),
            "random_insertion_auc": float(np.mean(rins)), "gain_deletion": float(np.mean(rdel) - np.mean(dels)),
            "gain_insertion": float(np.mean(inss) - np.mean(rins)), "n_rows": int(len(X))}


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra, rb = np.argsort(np.argsort(a)).astype(float), np.argsort(np.argsort(b)).astype(float)
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def counterfactual(proba_fn, x: np.ndarray, target: int, bounds: list[tuple[float, float]], scales: np.ndarray, margin: float = 0.0,
                   max_iter: int = 60, step_frac: float = 0.05, success=None, feasible=None) -> dict:
    """Smallest-change input (greedy, then pruned) inside ``bounds`` for which crop ``target`` is recommended.
    Cost = sum_i |change_i| / scale_i (L1 in units of each feature's scale). Greedy: try moving each feature up/down by 1, 2, 4, 8 steps of
    ``step_frac * scale`` and take the move with the largest gain in (p_target - best other) per unit cost; then pull each changed feature back toward its
    original value by bisection while the target stays recommended. Returns success=False (and the best effort) when no in-bounds change works.
    ``feasible`` (optional callable (n, d) -> bool (n,), e.g. ``support_checker``) restricts every candidate AND every pruned point to plausible inputs, so a
    counterfactual cannot be a physically allowed but never-observed combination of conditions."""
    x = np.asarray(x, dtype=float)
    scales = np.asarray(scales, dtype=float)
    lo = np.array([b[0] for b in bounds])
    hi = np.array([b[1] for b in bounds])

    def gaps(Z):
        P = proba_fn(Z)
        other = np.where(np.arange(P.shape[1]) == target, -np.inf, P)
        return P[:, target] - other.max(axis=1)

    def gap(z):
        return float(gaps(z[None])[0])

    ok_target = success or (lambda z: gap(z) > margin)

    def ok(z):
        return ok_target(z)

    def plausible(Z):
        return np.ones(len(Z), dtype=bool) if feasible is None else np.asarray(feasible(Z), dtype=bool)
    z = x.copy()
    n_iter = 0
    for _ in range(max_iter):
        if ok(z):
            break
        n_iter += 1
        cands, costs = [], []
        for i in range(len(x)):
            for mult in (1, 2, 4, 8):
                for sgn in (1.0, -1.0):
                    cand = z.copy()
                    cand[i] = np.clip(cand[i] + sgn * mult * step_frac * scales[i], lo[i], hi[i])
                    if cand[i] != z[i]:
                        cands.append(cand)
                        costs.append(abs(cand[i] - z[i]) / scales[i])
        if not cands:
            break
        C, costs = np.array(cands), np.array(costs)
        keep = plausible(C)
        if not keep.any():
            break
        C, costs = C[keep], costs[keep]
        score = (gaps(C) - gap(z)) / costs                                        # one batched model call per greedy step
        j = int(np.argmax(score))
        if score[j] <= 0.0:
            break
        z = C[j]
    success_flag = bool(ok(z))
    if success_flag:                                                              # prune: shrink every change as far as the target stays recommended
        for i in np.argsort(-np.abs((z - x) / scales)):
            if z[i] == x[i]:
                continue
            a, b = 0.0, 1.0                                                       # fraction of the change to keep
            for _ in range(20):
                m = (a + b) / 2
                t = z.copy()
                t[i] = x[i] + m * (z[i] - x[i])
                if ok(t) and plausible(t[None])[0]:
                    b = m
                else:
                    a = m
            z[i] = x[i] + b * (z[i] - x[i])
    changes = [{"feature_index": int(i), "from": float(x[i]), "to": float(z[i])} for i in range(len(x)) if z[i] != x[i]]
    return {"success": success_flag, "x_cf": z, "changes": changes, "cost": float(np.sum(np.abs(z - x) / scales)), "n_iter": n_iter,
            "n_changed": len(changes), "gap": gap(z), "plausible": bool(plausible(z[None])[0])}


def _cf_result(x, z, ok_fn, scales, success: bool, n_iter: int = 0) -> dict:
    changes = [{"feature_index": int(i), "from": float(x[i]), "to": float(z[i])} for i in range(len(x)) if z[i] != x[i]]
    return {"success": bool(success), "x_cf": z, "changes": changes, "cost": float(np.sum(np.abs(z - x) / scales)), "n_iter": n_iter, "n_changed": len(changes)}


def nearest_example(X_ref: np.ndarray, ref_pred: np.ndarray, x: np.ndarray, target: int, scales: np.ndarray) -> dict:
    """Counterfactual by retrieval: the closest (L1 in feature-scale units) reference row that the MODEL assigns to ``target`` (``ref_pred`` = model predictions on
    ``X_ref``). It is always a real observed condition, so it is plausible by construction and needs no search, but it changes every feature that differs and
    is typically not sparse. success=False if no reference row is predicted as the target."""
    x = np.asarray(x, dtype=float)
    scales = np.asarray(scales, dtype=float)
    idx = np.flatnonzero(np.asarray(ref_pred) == target)
    if len(idx) == 0:
        return _cf_result(x, x.copy(), None, scales, False)
    d = np.abs((np.asarray(X_ref, dtype=float)[idx] - x) / scales).sum(axis=1)
    z = np.asarray(X_ref, dtype=float)[idx[int(np.argmin(d))]].copy()
    return _cf_result(x, z, None, scales, True)


def growing_spheres(proba_fn, x: np.ndarray, target: int, bounds: list[tuple[float, float]], scales: np.ndarray, n_samples: int = 400, seed: int = 0,
                    max_layers: int = 60, sparsify: bool = True) -> dict:
    """Growing Spheres (Laugel et al. 2017, re-implemented from the description, not their code; here targeted at a given class instead of 'any other class').
    Work in scale units around x. (1) Generation: sample uniformly in a ball, halve the radius until no sample is predicted ``target`` (so the closest enemy is
    approached from inside), then sample successive spherical layers of width radius/2 outward until some sample is predicted ``target``; keep the closest.
    (2) Feature selection: move features back to their original value, smallest change first, as long as the target stays predicted. Samples are clipped to ``bounds``."""
    x = np.asarray(x, dtype=float)
    scales = np.asarray(scales, dtype=float)
    lo, hi = np.array([b[0] for b in bounds]), np.array([b[1] for b in bounds])
    d = len(x)
    g = np.random.default_rng(seed)

    def hit(Z):
        P = proba_fn(Z)
        return P.argmax(axis=1) == target

    def layer(a, b):
        dirs = g.normal(size=(n_samples, d))
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        r = (a ** d + g.random(n_samples) * (b ** d - a ** d)) ** (1.0 / d)
        return np.clip(x + dirs * r[:, None] * scales, lo, hi)

    radius = 1.0
    for _ in range(30):
        if not hit(layer(0.0, radius)).any():
            break
        radius /= 2.0
    a, step, best = radius, radius / 2.0, None
    for _ in range(max_layers):
        C = layer(a, a + step)
        h = hit(C)
        if h.any():
            Ch = C[h]
            best = Ch[int(np.argmin((np.abs((Ch - x) / scales)).sum(axis=1)))].copy()
            break
        a += step
    if best is None:
        return _cf_result(x, x.copy(), None, scales, False)
    if sparsify:
        for i in np.argsort(np.abs((best - x) / scales)):
            if best[i] == x[i]:
                continue
            t = best.copy()
            t[i] = x[i]
            if hit(t[None])[0]:
                best = t
    return _cf_result(x, best, None, scales, True)


def support_checker(X_train: np.ndarray, k: int = 5, quantile: float = 0.99):
    """Plausibility test from data support: a point is plausible if its distance (feature-wise standardised) to its k-th nearest training row is at most the
    ``quantile`` of the training rows' own leave-one-out k-th-neighbour distances. Returns a callable (n, d) -> bool (n,). It encodes 'resembles observed
    conditions', which is weaker than agronomic feasibility (soil pH cannot be changed by a farmer in a season) and says nothing about which features are actionable."""
    X = np.asarray(X_train, dtype=float)
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd == 0] = 1.0
    Z = (X - mu) / sd

    def kth_dist(A, skip_self):
        d2 = ((A ** 2).sum(1)[:, None] - 2 * A @ Z.T + (Z ** 2).sum(1)[None, :]).clip(min=0)
        d2.sort(axis=1)
        return np.sqrt(d2[:, k if skip_self else k - 1])
    ref = np.concatenate([kth_dist(Z[i: i + 500], True) for i in range(0, len(Z), 500)])
    thr = float(np.quantile(ref, quantile))

    def feasible(Q):
        A = (np.asarray(Q, dtype=float) - mu) / sd
        return np.concatenate([kth_dist(A[i: i + 500], False) for i in range(0, len(A), 500)]) <= thr
    feasible.threshold = thr
    return feasible


def explanation_record(model_proba, x: np.ndarray, features: list[str], crops: list[str], background: np.ndarray, conformal_set: np.ndarray,
                       kb=None, n_perm: int = 100, seed: int = 0, bounds=None, scales=None, top_k: int = 3) -> dict:
    """Everything shown to the user for one recommendation, each part recomputable by ``verify_record``."""
    x = np.asarray(x, dtype=float)
    p = model_proba(x[None])[0]
    pred = int(np.argmax(p))
    phi, base = shapley_sampling(lambda Z: model_proba(Z)[:, pred], x, background, n_perm, seed)
    bounds = bounds or [HARD_BOUNDS[f] for f in features]
    scales = scales if scales is not None else np.maximum(background.std(axis=0), 1e-9)
    alt = int(np.argsort(-p)[1])
    cf = counterfactual(model_proba, x, alt, bounds, scales)
    order = np.argsort(-np.abs(phi))
    rec = {"input": {f: float(v) for f, v in zip(features, x, strict=True)}, "recommended": crops[pred], "probability": float(p[pred]),
           "conformal_set": [crops[i] for i in np.flatnonzero(conformal_set)],
           "attribution": {"method": f"permutation-sampling Shapley, {n_perm} permutations, seed {seed}", "n_perm": int(n_perm), "seed": int(seed), "base_value": base,
                           "phi": {features[i]: float(phi[i]) for i in range(len(features))},
                           "top": [{"feature": features[i], "phi": float(phi[i])} for i in order[:top_k]]},
           "counterfactual": {"target": crops[alt], "success": cf["success"], "cost": cf["cost"],
                              "changes": [{"feature": features[c["feature_index"]], "from": c["from"], "to": c["to"]} for c in cf["changes"]]}}
    if kb is not None:
        rec["rule_trace"] = kb.rule_trace(x, crops[pred])
    rec["digest"] = record_digest(rec)
    return rec


def record_digest(rec: dict) -> str:
    """SHA-256 of the canonical JSON of the record without its own ``digest`` field. Tamper-EVIDENT only if the digest is kept somewhere the editor cannot
    rewrite (an external log, a signed receipt): anyone who can edit the record can also recompute an embedded digest."""
    import hashlib
    import json

    body = {k: v for k, v in rec.items() if k != "digest"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), default=float).encode()).hexdigest()


def verify_record(rec: dict, model_proba, features: list[str], crops: list[str], background: np.ndarray, kb=None, tol: float = 1e-9,
                  recompute_attribution: bool = True, conformal_fn=None, expected_digest: str | None = None) -> list[str]:
    """Recompute every checkable claim of an explanation record; returns the list of FAILED checks (empty = verified).
    ``recompute_attribution``: re-run the (seeded, deterministic) sampling Shapley recorded in the attribution block and compare it with the stored values
    (additivity alone cannot detect a re-distribution of attribution between features). ``conformal_fn(x) -> bool mask over crops``: recompute the conformal set.
    ``expected_digest``: a digest of the record kept outside it (see ``record_digest``). Recomputation cannot detect a model that behaves differently when it is
    being explained (scaffolding attacks) nor a malicious model that was committed to in the first place."""
    fails = []
    if expected_digest is not None and record_digest(rec) != expected_digest:
        fails.append("record digest does not match the anchored digest")
    x = np.array([rec["input"][f] for f in features])
    p = model_proba(x[None])[0]
    if crops[int(np.argmax(p))] != rec["recommended"] or abs(float(np.max(p)) - rec["probability"]) > tol:
        fails.append("recommendation or probability does not match the model")
    phi = np.array([rec["attribution"]["phi"][f] for f in features])
    pred = crops.index(rec["recommended"])
    if additivity_gap(phi, rec["attribution"]["base_value"], float(p[pred])) > 1e-8:
        fails.append("attributions are not additive (sum phi + base != f(x))")
    cf = rec["counterfactual"]
    xc = x.copy()
    for c in cf["changes"]:
        i = features.index(c["feature"])
        if abs(c["from"] - x[i]) > tol:
            fails.append(f"counterfactual 'from' of {c['feature']} differs from the input")
        xc[i] = c["to"]
        lo, hi = HARD_BOUNDS[c["feature"]]
        if not lo <= c["to"] <= hi:
            fails.append(f"counterfactual violates the hard bounds of {c['feature']}")
    pc = model_proba(xc[None])[0]
    reached = crops[int(np.argmax(pc))] == cf["target"]
    if cf["success"] != reached:
        fails.append("counterfactual success flag does not match the model")
    if kb is not None and "rule_trace" in rec and kb.rule_trace(x, rec["recommended"]) != rec["rule_trace"]:
        fails.append("rule trace does not match the knowledge base")
    att = rec["attribution"]
    if recompute_attribution and "n_perm" in att:
        phi2, base2 = shapley_sampling(lambda Z: model_proba(Z)[:, pred], x, background, int(att["n_perm"]), int(att["seed"]))
        if float(np.max(np.abs(phi2 - phi))) > 1e-9 or abs(base2 - att["base_value"]) > 1e-9:
            fails.append("attributions do not match a recomputation with the recorded explainer settings")
    if conformal_fn is not None and [crops[i] for i in np.flatnonzero(conformal_fn(x))] != rec["conformal_set"]:
        fails.append("conformal set does not match a recomputation")
    return fails
