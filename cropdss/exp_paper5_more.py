"""Paper 5, second batch. Three parts, each a gap listed in docs/33:

  cf           Counterfactual comparators on the Kaggle crop model (XGBoost, 22 crops), toward the second most probable crop: our greedy+pruning search (bounds only, and
               with a data-support constraint), nearest-example retrieval, and Growing Spheres (Laugel et al. 2017, re-implemented; DiCE could not be imported in this
               environment and is NOT run). Metrics: success, L1 cost in feature-scale units, sparsity (features changed), plausibility under a support test built on rows
               DISJOINT from the ones the constrained search used, and robustness (share of counterfactuals still predicted as the target after 2 % scale noise).
  synthetic    Ground-truth attribution benchmark. y = f*(x) + noise with known relevant (x0..x3) and irrelevant (x4..x7) features, additive and interaction forms, independent
               and correlated features. For every explained row two exact references are computed by enumerating all 256 coalitions: the interventional Shapley values of
               the TRUE function f* and of the FITTED model. Explainers: permutation-sampling Shapley at 10 / 50 / 200 permutations, interventional TreeSHAP (random forest only,
               needs the optional shap), and a global permutation-importance ranking. Metrics: relative L1 error against the model's exact Shapley values, Spearman of
               |phi| against |phi of f*|, top-feature agreement with f*, and the share of attribution mass on irrelevant features.
  categorical  Categorical-aware attribution on the real Manipur yield panel (crop, season, district). The same random forest is fitted on integer codes and on one-hot
               columns. With 11 players (8 numeric + 3 categorical groups) exact grouped Shapley values are enumerable (2^11 coalitions), so we measure how far the usual
               column-wise sampling Shapley (summed over a variable's one-hot columns) is from the grouped exact values, whether grouped sampling closes the gap, how much the
               categorical share of attribution depends on the encoding, and what the mean-row baseline (a non-existent category code) does to deletion/insertion compared
               with a baseline that uses the modal category.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from . import explain as ex
from . import real_apy, stats
from .constants import FEATURES, HARD_BOUNDS
from .models import PRESETS


# ---------------------------------------------------------------- counterfactual comparators
def _part_cf(raw: dict, s: int, cfg: dict) -> None:
    df = pd.read_csv(cfg["kaggle_csv"])
    le = LabelEncoder().fit(df["label"])
    X, yy = df[FEATURES].to_numpy(float), le.transform(df["label"])
    Xtr, Xte, ytr, _ = train_test_split(X, yy, test_size=0.3, stratify=yy, random_state=s)
    model = PRESETS["xgboost_small"](s).fit(Xtr, ytr)
    proba = model.predict_proba
    scale = Xtr.std(axis=0)
    bounds = [HARD_BOUNDS[f] for f in FEATURES]
    g = np.random.default_rng(320_000 + s)
    perm = g.permutation(len(Xtr))
    half_a, half_b = Xtr[perm[: len(perm) // 2]], Xtr[perm[len(perm) // 2:]]
    search_support = ex.support_checker(half_a, k=cfg["support_k"], quantile=0.99)
    eval_lenient = ex.support_checker(half_b, k=cfg["support_k"], quantile=0.99)
    eval_tight = ex.support_checker(half_b, k=cfg["support_k"], quantile=0.9)
    ref_pred = np.asarray(model.predict(Xtr))
    rows = g.choice(len(Xte), size=min(cfg["cf_rows"], len(Xte)), replace=False)
    methods = ("greedy_bounds", "greedy_support", "nearest_example", "growing_spheres")
    res = {m: {"succ": [], "cost": [], "l2": [], "n": [], "pl": [], "pt": [], "rob": [], "inb": []} for m in methods}
    for r in rows:
        x = Xte[r]
        alt = int(np.argsort(-proba(x[None])[0])[1])
        out = {"greedy_bounds": ex.counterfactual(proba, x, alt, bounds, scale),
               "greedy_support": ex.counterfactual(proba, x, alt, bounds, scale, feasible=search_support),
               "nearest_example": ex.nearest_example(Xtr, ref_pred, x, alt, scale),
               "growing_spheres": ex.growing_spheres(proba, x, alt, bounds, scale, n_samples=cfg["gs_samples"], seed=int(r) + 1000 * s)}
        for m, cf in out.items():
            d = res[m]
            d["succ"].append(float(cf["success"]))
            if not cf["success"]:
                continue
            z = cf["x_cf"]
            d["cost"].append(cf["cost"])
            d["l2"].append(float(np.sqrt((((z - x) / scale) ** 2).sum())))
            d["n"].append(cf["n_changed"])
            d["pl"].append(float(eval_lenient(z[None])[0]))
            d["pt"].append(float(eval_tight(z[None])[0]))
            d["inb"].append(float(all(lo <= v <= hi for v, (lo, hi) in zip(z, bounds, strict=True))))
            noisy = z + g.normal(size=(5, len(z))) * 0.02 * scale
            d["rob"].append(float((proba(noisy).argmax(axis=1) == alt).mean()))
    for m, d in res.items():
        for k, name in (("succ", "success_rate"), ("cost", "mean_l1_cost"), ("l2", "mean_l2_cost"), ("n", "mean_changed_features"),
                        ("pl", "plausible_lenient_q0.99"), ("pt", "plausible_tight_q0.9"), ("rob", "robust_to_2pct_noise"), ("inb", "within_hard_bounds")):
            raw.setdefault(f"cf/{m}:{name}", []).append(float(np.mean(d[k])) if d[k] else float("nan"))
    raw.setdefault("cf/test_rows_passing_lenient", []).append(float(eval_lenient(Xte).mean()))
    raw.setdefault("cf/test_rows_passing_tight", []).append(float(eval_tight(Xte).mean()))


# ---------------------------------------------------------------- synthetic ground truth
def _true_fn(kind: str):
    def f(Z):
        Z = np.asarray(Z, dtype=float)
        base = 2.0 * np.sin(Z[:, 0]) + Z[:, 1] ** 2 + 1.5 * Z[:, 2] + 0.8 * np.abs(Z[:, 3])
        return base + (1.5 * Z[:, 0] * Z[:, 1] + 1.5 * Z[:, 2] * Z[:, 3] if kind == "interaction" else 0.0)
    return f


def _draw(n: int, d: int, rho: float, g) -> np.ndarray:
    C = np.full((d, d), rho)
    np.fill_diagonal(C, 1.0)
    return g.normal(size=(n, d)) @ np.linalg.cholesky(C).T


def _metrics(phi: np.ndarray, phi_model: np.ndarray | None, phi_true: np.ndarray, rel: int) -> dict:
    out = {"spearman_vs_truth": ex.spearman(np.abs(phi), np.abs(phi_true)), "top1_agrees_with_truth": float(np.argmax(np.abs(phi)) == np.argmax(np.abs(phi_true))),
           "irrelevant_mass": float(np.abs(phi[rel:]).sum() / max(np.abs(phi).sum(), 1e-12))}
    if phi_model is not None:
        out["rel_l1_vs_model_exact"] = float(np.abs(phi - phi_model).sum() / max(np.abs(phi_model).sum(), 1e-12))
    return out


def _part_synthetic(raw: dict, s: int, cfg: dict) -> None:
    d, rel = cfg["d"], cfg["n_relevant"]
    for kind in cfg["kinds"]:
        f_true = _true_fn(kind)
        for rho in cfg["rhos"]:
            g = np.random.default_rng(330_000 + s * 17 + int(rho * 10) + (5 if kind == "interaction" else 0))
            Xtr, Xva, Xte = _draw(cfg["n_train"], d, rho, g), _draw(1000, d, rho, g), _draw(cfg["n_rows"], d, rho, g)
            ytr = f_true(Xtr) + cfg["noise"] * g.normal(size=len(Xtr))
            yva = f_true(Xva) + cfg["noise"] * g.normal(size=len(Xva))
            bg = Xtr[g.choice(len(Xtr), size=cfg["n_background"], replace=False)]
            for mname in cfg["models"]:
                model = (PRESETS["random_forest_reg_100"](s) if mname == "rf" else HistGradientBoostingRegressor(random_state=s)).fit(Xtr, ytr)
                fm = lambda Z, model=model: np.asarray(model.predict(Z), dtype=np.float64)  # noqa: E731
                pi = np.zeros(d)                                                  # global permutation importance on validation rows
                e0 = float(np.mean((fm(Xva) - yva) ** 2))
                for j in range(d):
                    Zv = Xva.copy()
                    Zv[:, j] = g.permutation(Zv[:, j])
                    pi[j] = float(np.mean((fm(Zv) - yva) ** 2) - e0)
                tree = None
                if mname == "rf":
                    try:
                        import shap
                        tree = shap.TreeExplainer(model, bg, feature_perturbation="interventional")
                    except Exception:                                             # optional dependency missing: the arm is skipped, not faked
                        tree = None
                acc: dict = {}
                for i in range(len(Xte)):
                    x = Xte[i]
                    phi_t, _ = ex.exact_shapley(f_true, x, bg)
                    phi_m, _ = ex.exact_shapley(fm, x, bg)
                    arms = {"model_exact": phi_m, "global_perm": pi}
                    for npm in cfg["n_perms"]:
                        arms[f"sampling{npm}"] = ex.shapley_sampling(fm, x, bg, npm, seed=s * 1000 + i)[0]
                    if tree is not None:
                        arms["treeshap"] = np.asarray(tree.shap_values(x[None], check_additivity=False))[0]
                    for name, phi in arms.items():
                        for k, v in _metrics(phi, None if name == "model_exact" else phi_m, phi_t, rel).items():
                            acc.setdefault((name, k), []).append(v)
                    acc.setdefault(("true_f_exact", "irrelevant_mass"), []).append(float(np.abs(phi_t[rel:]).sum() / max(np.abs(phi_t).sum(), 1e-12)))
                for (name, k), v in acc.items():
                    raw.setdefault(f"synthetic/{kind}/rho{rho:g}/{mname}/{name}:{k}", []).append(float(np.nanmean(v)))
                raw.setdefault(f"synthetic/{kind}/rho{rho:g}/{mname}/test_rmse_vs_truth", []).append(float(np.sqrt(np.mean((fm(Xte) - f_true(Xte)) ** 2))))


# ---------------------------------------------------------------- categorical-aware attribution
NUM = ["year0", "lag1", "lag2", "hist_mean", "last3_mean", "area_lag1", "peer_lag1", "hist_n"]
CATS = ["crop_code", "season_code", "district_code"]


def _onehot_matrix(df: pd.DataFrame):
    cols, groups, names = [], [], []
    for c in NUM:
        groups.append([len(cols)])
        cols.append(df[c].to_numpy(float))
        names.append(c)
    for c in CATS:
        idx = []
        for v in sorted(df[c].unique()):
            idx.append(len(cols))
            cols.append((df[c].to_numpy() == v).astype(float))
        groups.append(idx)
        names.append(c)
    return np.stack(cols, axis=1), groups, names


def _part_categorical(raw: dict, s: int, cfg: dict) -> None:
    df = real_apy.encode(real_apy.add_lag_features(real_apy.clean_panel(real_apy.load_panel(cfg["panel_csv"], cfg["state"]))))
    era = cfg["era"]
    df = df[(df["year0"] >= era[0]) & (df["year0"] <= era[1])].reset_index(drop=True)
    y = df["log_y"].to_numpy(float)
    XA = df[NUM + CATS].to_numpy(float)                                       # integer codes: columns 8, 9, 10 are categorical
    XB, groups_b, _ = _onehot_matrix(df)
    tr = (df["year0"] <= cfg["train_end"]).to_numpy()
    te = df["year0"].isin(cfg["test_years"]).to_numpy()
    mA = PRESETS["random_forest_reg_100"](s).fit(XA[tr], y[tr])
    mB = PRESETS["random_forest_reg_100"](s).fit(XB[tr], y[tr])
    fA = lambda Z: np.asarray(mA.predict(Z), dtype=np.float64)  # noqa: E731
    fB = lambda Z: np.asarray(mB.predict(Z), dtype=np.float64)  # noqa: E731
    g = np.random.default_rng(340_000 + s)
    rows = g.choice(np.flatnonzero(te), size=min(cfg["n_rows"], int(te.sum())), replace=False)
    tr_idx = np.flatnonzero(tr)
    bgi = g.choice(tr_idx, size=cfg["n_background"], replace=False)
    bgA, bgB = XA[bgi], XB[bgi]
    acc: dict = {}
    PhiA = []
    for r in rows:
        pa, _ = ex.exact_shapley(fA, XA[r], bgA)
        pb, _ = ex.exact_shapley(fB, XB[r], bgB, groups_b)
        PhiA.append(pa)
        sa, _ = ex.shapley_sampling(fA, XA[r], bgA, cfg["n_perm"], seed=s * 1000 + int(r))
        col, _ = ex.shapley_sampling(fB, XB[r], bgB, cfg["n_perm"], seed=s * 1000 + int(r))
        naive = np.array([col[c].sum() for c in groups_b])                    # column-wise Shapley summed over the one-hot columns of each variable
        grp, _ = ex.shapley_sampling(fB, XB[r], bgB, cfg["n_perm"], seed=s * 1000 + int(r), groups=groups_b)
        denom = max(np.abs(pb).sum(), 1e-12)
        acc.setdefault("integer_codes_sampling_rel_l1_vs_exact", []).append(float(np.abs(sa - pa).sum() / max(np.abs(pa).sum(), 1e-12)))
        acc.setdefault("onehot_columnwise_summed_rel_l1_vs_grouped_exact", []).append(float(np.abs(naive - pb).sum() / denom))
        acc.setdefault("onehot_grouped_sampling_rel_l1_vs_grouped_exact", []).append(float(np.abs(grp - pb).sum() / denom))
        acc.setdefault("onehot_columnwise_summed_spearman_vs_grouped_exact", []).append(ex.spearman(np.abs(naive), np.abs(pb)))
        acc.setdefault("categorical_share_integer_codes_exact", []).append(float(np.abs(pa[8:]).sum() / max(np.abs(pa).sum(), 1e-12)))
        acc.setdefault("categorical_share_onehot_grouped_exact", []).append(float(np.abs(pb[8:]).sum() / denom))
        acc.setdefault("encoding_spearman_integer_vs_onehot_exact", []).append(ex.spearman(np.abs(pa), np.abs(pb)))
    for k, v in acc.items():
        raw.setdefault(f"categorical/{k}", []).append(float(np.nanmean(v)))
    PhiA = np.array(PhiA)
    Xr = XA[rows]
    mean_row = XA[tr].mean(axis=0)
    cat_row = ex.categorical_baseline(XA[tr], [8, 9, 10])
    raw.setdefault("categorical/mean_row_baseline_noninteger_category_codes", []).append(float(np.mean([abs(mean_row[j] - round(mean_row[j])) > 1e-9 for j in (8, 9, 10)])))
    for tag, base in (("mean_row", mean_row), ("modal_category", cat_row)):
        b0 = float(fA(base[None])[0])
        fa = ex.faithfulness(lambda Z, b0=b0: np.abs(fA(Z) - b0), Xr, PhiA, base, n_random=10, seed=s)
        for k in ("gain_deletion", "gain_insertion"):
            raw.setdefault(f"categorical/baseline_{tag}:{k}", []).append(fa[k])


def run(kaggle_csv, panel_csv, seed: int = 0, n_repeats: int = 5, parts=("cf", "synthetic", "categorical"), cf_rows: int = 30, support_k: int = 5, gs_samples: int = 400,
        d: int = 8, n_relevant: int = 4, kinds=("additive", "interaction"), rhos=(0.0, 0.6), models=("rf", "hgb"), n_train: int = 2000, noise: float = 0.3,
        n_rows: int = 12, n_background: int = 50, n_perms=(10, 50, 200), state: str = "Manipur", era=(2008, 2018), train_end: int = 2014, test_years=(2017, 2018),
        n_perm: int = 200, cat_rows: int = 8, cat_background: int = 10) -> dict:
    warnings.filterwarnings("ignore")
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        if "cf" in parts:
            _part_cf(raw, s, {"kaggle_csv": kaggle_csv, "cf_rows": cf_rows, "support_k": support_k, "gs_samples": gs_samples})
        if "synthetic" in parts:
            _part_synthetic(raw, s, {"d": d, "n_relevant": n_relevant, "kinds": tuple(kinds), "rhos": tuple(rhos), "models": tuple(models), "n_train": n_train,
                                     "noise": noise, "n_rows": n_rows, "n_background": n_background, "n_perms": tuple(n_perms)})
        if "categorical" in parts:
            _part_categorical(raw, s, {"panel_csv": panel_csv, "state": state, "era": tuple(era), "train_end": train_end, "test_years": tuple(test_years),
                                       "n_rows": cat_rows, "n_background": cat_background, "n_perm": n_perm})
    summary = {k: stats.mean_ci([v for v in vs if np.isfinite(v)]) if np.isfinite(vs).any() else None for k, vs in raw.items()}
    return {"protocol": {"parts": list(parts), "repeats": n_repeats, "cf_rows": cf_rows, "growing_spheres_samples": gs_samples, "synthetic": {"d": d, "n_relevant": n_relevant,
                         "kinds": list(kinds), "rhos": list(rhos), "models": list(models), "rows_per_repeat": n_rows, "background": n_background, "n_perms": list(n_perms)},
                         "categorical": {"state": state, "players": 11, "rows_per_repeat": cat_rows, "background": cat_background, "n_perm": n_perm},
                         "note": "references are exact interventional Shapley values (enumeration) against a fixed background sample; DiCE not run (not importable here); TreeSHAP arm needs shap"},
            "results": summary}
