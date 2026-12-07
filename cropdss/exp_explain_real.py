"""Paper 5 extras: (1) explanation audit on the REAL Manipur yield model and (2) feasibility-constrained counterfactuals on the Kaggle crop model.

yield_model  Random-forest regressor of log yield on the lag features of the Manipur panel (``real_apy``), trained on years <= train_end (2014), explained on rows
             of the test years (2017-18). f(z) = |model(z) - model(baseline)| with the training-mean row as baseline, so deletion/insertion ask 'which features carry the
             forecast away from an average field-crop?'. Local sampling Shapley vs global permutation importance vs random orderings; Spearman stability under 1 %
             input noise and across sampling seeds; mean |phi| share per feature. Crop/season/district enter as integer codes (a known weakness: Shapley values of an
             ordinal code are not meaningful per category; reported as a limitation).
feasibility  Kaggle XGBoost crop model; counterfactuals toward the second most probable crop under the physical HARD_BOUNDS only versus HARD_BOUNDS + data-support
             constraint (``explain.support_checker``): success rate, cost, features changed, and the share of UNconstrained counterfactuals that fail the support test.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from . import explain as ex
from . import real_apy, stats, weather
from .constants import FEATURES, HARD_BOUNDS
from .models import PRESETS

SOIL_FEATURES = ["ph_h2o", "total_n_g_kg", "soc_g_kg", "clay_pct", "sand_pct"]


def _dev_fn(model, base_row):
    b = float(np.asarray(model.predict(base_row[None]), dtype=np.float64)[0])

    def f(Z):
        return np.abs(np.asarray(model.predict(Z), dtype=np.float64) - b)
    return f


def _yield_part(raw, rep_seed, panel_csv, state, era, train_end, test_years, n_rows, n_perm, noise_frac, tag="yield_model", weather_csv=None, soil_csv=None):
    df = real_apy.encode(real_apy.add_lag_features(real_apy.clean_panel(real_apy.load_panel(panel_csv, state))))
    df = df[(df["year0"] >= era[0]) & (df["year0"] <= era[1])].reset_index(drop=True)
    feats = list(real_apy.FEATURES)
    if weather_csv is not None:
        df = weather.join_weather(df, pd.read_csv(weather_csv)).reset_index(drop=True)
        feats += [f for f in weather.WEATHER_FEATURES if f in df.columns and df[f].notna().all()]
    if soil_csv is not None:
        sdf = pd.read_csv(soil_csv)
        sdf = sdf[sdf["state"] == state].drop(columns=["state", "lat", "lon", "sample_note"], errors="ignore")
        df = df.merge(sdf, on="district", how="left").reset_index(drop=True)
        feats += [f for f in SOIL_FEATURES if f in df.columns and df[f].notna().all()]
    X, y = df[feats].to_numpy(float), df["log_y"].to_numpy(float)
    tr, te = (df["year0"] <= train_end).to_numpy(), df["year0"].isin(test_years).to_numpy()
    model = PRESETS["random_forest_reg_100"](rep_seed).fit(X[tr], y[tr])
    base = X[tr].mean(axis=0)
    scale = X[tr].std(axis=0)
    f = _dev_fn(model, base)
    g = np.random.default_rng(300_000 + rep_seed)
    cand = np.flatnonzero(te)
    rows = g.choice(cand, size=min(n_rows, len(cand)), replace=False)
    val = (df["year0"] > train_end).to_numpy() & (df["year0"] < min(test_years)).to_numpy()          # gap years: neither trained on nor explained
    Xv, yv = (X[val], y[val]) if val.sum() >= 50 else (X[tr], y[tr])                                  # (fallback only if the panel has no gap years)
    perm_imp = np.zeros(len(feats))
    base_err = float(np.mean((np.asarray(model.predict(Xv)) - yv) ** 2))
    for j in range(len(feats)):
        Z = Xv.copy()
        Z[:, j] = g.permutation(Z[:, j])
        perm_imp[j] = float(np.mean((np.asarray(model.predict(Z)) - yv) ** 2) - base_err)
    phis, stab_n, stab_s, gaps = [], [], [], []
    for r in rows:
        x = X[r]
        phi, b0 = ex.shapley_sampling(lambda Z: np.asarray(model.predict(Z), dtype=np.float64), x, X[tr], n_perm, seed=rep_seed * 1000 + int(r))
        gaps.append(ex.additivity_gap(phi, b0, float(model.predict(x[None])[0])))
        phis.append(phi)
        phi_n, _ = ex.shapley_sampling(lambda Z: np.asarray(model.predict(Z), dtype=np.float64), x + g.normal(0, noise_frac, len(x)) * scale, X[tr], n_perm,
                                       seed=rep_seed * 1000 + int(r))
        phi_s, _ = ex.shapley_sampling(lambda Z: np.asarray(model.predict(Z), dtype=np.float64), x, X[tr], n_perm, seed=rep_seed * 1000 + int(r) + 777)
        stab_n.append(ex.spearman(np.abs(phi), np.abs(phi_n)))
        stab_s.append(ex.spearman(np.abs(phi), np.abs(phi_s)))
    Phi = np.array(phis)
    Xr = X[rows]
    bg_rows = X[tr][g.choice(int(tr.sum()), size=5, replace=False)]
    for name, att in (("shapley", Phi), ("perm_global", np.tile(perm_imp, (len(rows), 1)))):
        fa = ex.faithfulness(f, Xr, att, base, n_random=10, seed=rep_seed)
        for k in ("gain_deletion", "gain_insertion"):
            raw.setdefault(f"{tag}/{name}:{k}", []).append(fa[k])
        # the same check with five RANDOM training rows as the 'removed' value instead of the mean row (the mean row is not a plausible field-crop)
        alt = [ex.faithfulness(_dev_fn(model, b), Xr, att, b, n_random=10, seed=rep_seed) for b in bg_rows]
        for k in ("gain_deletion", "gain_insertion"):
            raw.setdefault(f"{tag}/{name}:{k}_random_row_baseline", []).append(float(np.mean([a[k] for a in alt])))
    try:                                                                                           # independent implementation: interventional TreeSHAP
        import shap
        bg = X[tr][g.choice(int(tr.sum()), size=min(100, int(tr.sum())), replace=False)]
        tsv = np.asarray(shap.TreeExplainer(model, bg, feature_perturbation="interventional").shap_values(Xr, check_additivity=False))
        raw.setdefault(f"{tag}/treeshap_vs_sampling_spearman", []).append(float(np.nanmean([ex.spearman(np.abs(a), np.abs(b)) for a, b in zip(Phi, tsv, strict=True)])))
        raw.setdefault(f"{tag}/treeshap_vs_sampling_rel_l1", []).append(float(np.abs(Phi - tsv).sum() / np.abs(tsv).sum()))
    except Exception:                                                                              # shap not installed: the check is skipped, not faked
        pass
    raw.setdefault(f"{tag}/additivity_gap", []).append(float(np.mean(gaps)))
    raw.setdefault(f"{tag}/stability_noise_spearman", []).append(float(np.nanmean(stab_n)))
    raw.setdefault(f"{tag}/stability_seed_spearman", []).append(float(np.nanmean(stab_s)))
    share = np.abs(Phi).mean(axis=0)
    share = share / share.sum()
    for name, v in zip(feats, share, strict=True):
        raw.setdefault(f"{tag}/mean_abs_shapley_share:{name}", []).append(float(v))
    raw.setdefault(f"{tag}/test_rmse", []).append(float(np.sqrt(np.mean((np.asarray(model.predict(X[te])) - y[te]) ** 2))))
    raw.setdefault(f"{tag}/persistence_rmse", []).append(float(np.sqrt(np.mean((df["lag1"].to_numpy()[te] - y[te]) ** 2))))


def _feasibility_part(raw, rep_seed, csv, n_rows, k, quantiles):
    df = pd.read_csv(csv)
    le = LabelEncoder().fit(df["label"])
    X, yy = df[FEATURES].to_numpy(float), le.transform(df["label"])
    Xtr, Xte, ytr, _ = train_test_split(X, yy, test_size=0.3, stratify=yy, random_state=rep_seed)
    model = PRESETS["xgboost_small"](rep_seed).fit(Xtr, ytr)
    proba = model.predict_proba
    scale = Xtr.std(axis=0)
    supports = {q: ex.support_checker(Xtr, k=k, quantile=q) for q in quantiles}
    ref = supports[min(quantiles)]                                                    # the tightest test is used to judge every counterfactual
    g = np.random.default_rng(310_000 + rep_seed)
    rows = g.choice(len(Xte), size=min(n_rows, len(Xte)), replace=False)
    bounds = [HARD_BOUNDS[f] for f in FEATURES]
    arms = {"unconstrained": None, **{f"support_q{q:g}": supports[q] for q in quantiles}}
    res = {t: {"s": [], "c": [], "n": [], "plaus": []} for t in arms}
    for r in rows:
        x = Xte[r]
        alt = int(np.argsort(-proba(x[None])[0])[1])
        for tag, fe in arms.items():
            cf = ex.counterfactual(proba, x, alt, bounds, scale, feasible=fe)
            res[tag]["s"].append(cf["success"])
            if cf["success"]:
                res[tag]["c"].append(cf["cost"])
                res[tag]["n"].append(cf["n_changed"])
                res[tag]["plaus"].append(float(ref(cf["x_cf"][None])[0]))
    for tag, d in res.items():
        raw.setdefault(f"feasibility/{tag}:success_rate", []).append(float(np.mean(d["s"])))
        raw.setdefault(f"feasibility/{tag}:mean_cost", []).append(float(np.mean(d["c"])) if d["c"] else float("nan"))
        raw.setdefault(f"feasibility/{tag}:mean_changed_features", []).append(float(np.mean(d["n"])) if d["n"] else float("nan"))
        raw.setdefault(f"feasibility/{tag}:successful_cf_passes_tightest_support_test", []).append(float(np.mean(d["plaus"])) if d["plaus"] else float("nan"))
    for q, sc in supports.items():
        raw.setdefault(f"feasibility/test_rows_passing_support_q{q:g}", []).append(float(sc(Xte).mean()))


def run(panel_csv, kaggle_csv, seed: int = 0, n_repeats: int = 5, state: str = "Manipur", era=(2008, 2018), train_end: int = 2014, test_years=(2017, 2018),
        n_rows: int = 30, n_perm: int = 60, noise_frac: float = 0.01, cf_rows: int = 20, support_k: int = 5, support_quantiles=(0.99, 0.9, 0.7),
        parts=("yield_model", "feasibility"), weather_csv=None, soil_csv=None) -> dict:
    warnings.filterwarnings("ignore")
    raw: dict = {}
    for rep in range(n_repeats):
        s = seed + rep
        if "yield_model" in parts:
            _yield_part(raw, s, panel_csv, state, era, train_end, tuple(test_years), n_rows, n_perm, noise_frac)
        if "yield_model_agro" in parts:                      # the same audit with real gridded weather and modelled soil columns added to the features
            _yield_part(raw, s, panel_csv, state, era, train_end, tuple(test_years), n_rows, n_perm, noise_frac, tag="yield_model_agro", weather_csv=weather_csv, soil_csv=soil_csv)
        if "feasibility" in parts:
            _feasibility_part(raw, s, kaggle_csv, cf_rows, support_k, tuple(support_quantiles))
    summary = {k: stats.mean_ci([v for v in vs if np.isfinite(v)]) if np.isfinite(vs).any() else None for k, vs in raw.items()}
    return {"protocol": {"parts": list(parts), "repeats": n_repeats, "state": state, "train_end": train_end, "test_years": list(test_years), "n_perm": n_perm,
                         "rows_explained": n_rows, "cf_rows": cf_rows, "support": {"k": support_k, "quantiles": list(support_quantiles)},
                         "yield_model": "random_forest_reg_100 on real_apy.FEATURES (integer codes for crop/season/district), target log yield",
                         "note": "global permutation importance is computed on validation (gap) years; faithfulness is also checked with random-row baselines and TreeSHAP; support test = resemblance to observed training conditions, not agronomic feasibility or actionability"},
            "results": summary}
