"""Experiment runner:  python -m cropdss.run configs/paper1/kaggle_sanity.yaml

Reads a YAML config, seeds explicitly, runs the named experiment and writes
``<out_dir>/<run_id>/metrics.json`` with git sha, data hash, config and seed.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from . import audit_kaggle
from .runlog import REPO_ROOT, set_seed, write_run


def _kaggle_audit(cfg: dict):
    csv = REPO_ROOT / cfg["data"]
    interim = REPO_ROOT / cfg["interim_dir"]
    metrics = audit_kaggle.run_audit(csv, interim, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 10))
    data_files = [csv] + sorted(interim.glob("*_raw.csv"))
    return metrics, data_files


def _kaggle_forensics(cfg: dict):
    from . import exp_kaggle_forensics

    csv = REPO_ROOT / cfg["data"]
    return exp_kaggle_forensics.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 5), n_null=cfg.get("n_null", 200)), [csv]


def _tamper(cfg: dict):
    from . import exp_tamper

    csv = REPO_ROOT / cfg["data"]
    kw = {k: cfg[k] for k in ("n_rows", "n_perm", "alpha") if k in cfg}
    return exp_tamper.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 3), **kw), [csv]


def _roar(cfg: dict):
    from . import exp_roar

    kaggle, panel = REPO_ROOT / cfg["kaggle_data"], REPO_ROOT / cfg["panel_data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "kaggle_data", "panel_data")}
    return exp_roar.run(kaggle, panel, **kw), [kaggle, panel]


def _agrifield_audit(cfg: dict):
    from . import audit_agrifield

    csv = REPO_ROOT / cfg["data"]
    rules = REPO_ROOT / cfg["rules"] if cfg.get("rules") else None
    metrics = audit_agrifield.run_audit(csv, seed=cfg["seed"], stride=cfg.get("stride", 3), rules_path=rules, n_seeds=cfg.get("n_seeds", 1))
    return metrics, [csv] + ([rules] if rules else [])


def _conformal_kaggle(cfg: dict):
    from . import exp_conformal

    csv = REPO_ROOT / cfg["data"]
    metrics = exp_conformal.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 20),
                                alphas=tuple(cfg.get("alphas", (0.01, 0.05, 0.10))),
                                miss_rates=tuple(cfg.get("miss_rates", (0.2, 0.4))),
                                scores=tuple(cfg.get("scores", ("lac", "lac_nonempty", "aps_rand_nonempty"))),
                                miss_types=tuple(cfg.get("miss_types", ("mcar",))))
    return metrics, [csv]


def _knowledge_kaggle(cfg: dict):
    from . import exp_knowledge

    csv = REPO_ROOT / cfg["data"]
    rules = REPO_ROOT / cfg["rules"] if cfg.get("rules") else None
    eco = REPO_ROOT / cfg["ecocrop"] if cfg.get("ecocrop") else None
    metrics = exp_knowledge.run(csv, rules_path=rules, ecocrop_path=eco, seed=cfg["seed"],
                                n_repeats=cfg.get("n_repeats", 5), shots=tuple(cfg.get("shots", (5, 20))),
                                n_rare=cfg.get("n_rare", 5))
    files = [csv] + [p for p in (rules, eco) if p is not None and p.exists()]
    return metrics, files


def _missing_conformal(cfg: dict):
    from . import exp_missing

    csv = REPO_ROOT / cfg["data"] if cfg.get("data") else None
    kw = {}
    if "scenarios" in cfg:
        kw["scenarios"] = tuple((k, float(r)) for k, r in cfg["scenarios"])
    if "exact_scenarios" in cfg:
        kw["exact_scenarios"] = tuple((k, float(r)) for k, r in cfg["exact_scenarios"])
    metrics = exp_missing.run(csv, dataset=cfg.get("dataset", "kaggle"), seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 10),
                              alpha=cfg.get("alpha", 0.1), strategies=tuple(cfg.get("strategies", exp_missing.STRATEGIES)),
                              bases=tuple(cfg.get("bases", ("xgb", "rf"))),
                              exact_strategies=tuple(cfg.get("exact_strategies", ("impute_mean", "native_aug"))),
                              bucket_mode=cfg.get("bucket_mode", "count"), cal_size=cfg.get("cal_size"),
                              nested_aug=cfg.get("nested_aug", 20), **kw)
    return metrics, ([csv] if csv else [])


def _missing_extras(cfg: dict):
    from . import exp_missing_extras

    csv = REPO_ROOT / cfg["data"]
    metrics = exp_missing_extras.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 8), alpha=cfg.get("alpha", 0.1),
                                     cal_rate=cfg.get("cal_rate", 0.2), parts=tuple(cfg.get("parts", exp_missing_extras.ALL_PARTS)),
                                     ensemble=cfg.get("ensemble", 5), max_rates=tuple(cfg.get("max_rates", (0.25, 0.5, 0.75))))
    return metrics, [csv]


def _sensor_drift(cfg: dict):
    from . import exp_sensor_drift

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_sensor_drift.run(csv, **kw), [csv]


def _sensor_conformal(cfg: dict):
    from . import exp_sensor_conformal

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_sensor_conformal.run(csv, **kw), [csv]


def _paper4_extras(cfg: dict):
    from . import exp_paper4_extras

    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir")}
    return exp_paper4_extras.run(**kw), []


def _paper4_more(cfg: dict):
    from . import exp_paper4_more

    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir")}
    return exp_paper4_more.run(**kw), []


def _paper5_more(cfg: dict):
    from . import exp_paper5_more

    kaggle, panel = REPO_ROOT / cfg["kaggle_data"], REPO_ROOT / cfg["panel_data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "panel_data", "kaggle_data")}
    return exp_paper5_more.run(kaggle, panel, **kw), [kaggle, panel]


def _paper6_more(cfg: dict):
    from . import exp_paper6_more

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_paper6_more.run(csv, **kw), [csv]


def _twin(cfg: dict):
    from . import exp_twin

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_twin.run(csv, **kw), [csv]


def _twin_robust(cfg: dict):
    from . import exp_twin_robust

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data", "seed")}
    files = [csv]
    for key in ("weather_csv", "input_log_csv"):                                   # optional owner-supplied files are part of the data hash when used
        if cfg.get(key):
            kw[key] = str(REPO_ROOT / cfg[key])
            files.append(REPO_ROOT / cfg[key])
    return exp_twin_robust.run(csv, seed=cfg["seed"], **kw), files


def _twin_improved(cfg: dict):
    from . import exp_twin_improved

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data", "seed")}
    return exp_twin_improved.run(csv, seed=cfg["seed"], **kw), [csv]


def _federated_national(cfg: dict):
    from . import exp_federated_national

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_federated_national.run(csv, **kw), [csv]


def _yield_baselines(cfg: dict):
    from . import exp_yield_baselines

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_yield_baselines.run(csv, **kw), [csv]


def _knowledge_controls(cfg: dict):
    from . import exp_knowledge_controls

    csv = REPO_ROOT / cfg["data"]
    rules = REPO_ROOT / cfg["rules"] if cfg.get("rules") else None
    eco = REPO_ROOT / cfg["ecocrop"] if cfg.get("ecocrop") else None
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data", "rules", "ecocrop")}
    return exp_knowledge_controls.run(csv, rules, eco, **kw), [p for p in (csv, rules, eco) if p is not None and Path(p).exists()]


def _sensor_scores(cfg: dict):
    from . import exp_sensor_scores

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_sensor_scores.run(csv, **kw), [csv]


def _second_benchmark(cfg: dict):
    from . import exp_second_benchmark

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_second_benchmark.run(csv, **kw), [csv]


def _oneshot_dp(cfg: dict):
    from . import exp_oneshot_dp

    csv = REPO_ROOT / cfg["data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "data")}
    return exp_oneshot_dp.run(csv, **kw), [csv]


def _explain_real(cfg: dict):
    from . import exp_explain_real

    panel, kaggle = REPO_ROOT / cfg["panel_data"], REPO_ROOT / cfg["kaggle_data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "panel_data", "kaggle_data", "weather_csv", "soil_csv")}
    extra = {k: REPO_ROOT / cfg[k] for k in ("weather_csv", "soil_csv") if cfg.get(k)}
    return exp_explain_real.run(panel, kaggle, **kw, **extra), [panel, kaggle, *extra.values()]


def _fewshot_priors(cfg: dict):
    from . import exp_fewshot

    csv = REPO_ROOT / cfg["data"]
    rules = REPO_ROOT / cfg["rules"] if cfg.get("rules") else None
    eco = REPO_ROOT / cfg["ecocrop"] if cfg.get("ecocrop") else None
    metrics = exp_fewshot.run(csv, rules_path=rules, ecocrop_path=eco, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 10),
                              shots=tuple(cfg.get("shots", (5, 20))), n_rare=cfg.get("n_rare", 5))
    return metrics, [csv] + [p for p in (rules, eco) if p is not None and p.exists()]


def _economics_synthetic(cfg: dict):
    from . import exp_economics

    keys = ("k", "d", "alpha", "tail", "rho", "n_scen")
    kw = {k: cfg[k] for k in keys if k in cfg}
    for k in ("lams", "history", "cost_errors"):
        if k in cfg:
            kw[k] = tuple(cfg[k])
    return exp_economics.run(seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 10), **kw), []


def _bandit_synthetic(cfg: dict):
    from . import exp_bandit

    keys = ("k", "d", "horizon", "season", "alpha", "beta", "ts_v", "tau", "rho")
    kw = {k: cfg[k] for k in keys if k in cfg}
    return exp_bandit.run(seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 10), **kw), []


def _shift_panel(cfg: dict):
    from . import exp_shift

    csv = REPO_ROOT / cfg["data"]
    kw = {k: cfg[k] for k in ("alpha", "stride", "model", "train_end", "test_start") if k in cfg}
    if "features" in cfg:
        kw["features"] = list(cfg["features"])
    return exp_shift.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 5), **kw), [csv]


def _ope_synthetic(cfg: dict):
    from . import exp_ope

    kw = {k: cfg[k] for k in ("k", "d", "eps", "history", "alpha", "scale", "rho", "clip", "season") if k in cfg}
    for k in ("log_sizes", "temps", "reward_models"):
        if k in cfg:
            kw[k] = tuple(cfg[k])
    return exp_ope.run(seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 20), **kw), []


def _ope_real(cfg: dict):
    from . import exp_ope_real

    csv = REPO_ROOT / cfg["data"]
    kw = {k: cfg[k] for k in ("k", "min_allowed", "train_last", "clip_rel", "eps", "beta", "clip", "switch_tau", "shrink_lam") if k in cfg}
    if "log_sizes" in cfg:
        kw["log_sizes"] = tuple(cfg["log_sizes"])
    return exp_ope_real.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 20), **kw), [csv]


def _sanity(cfg: dict):
    from . import exp_sanity

    kaggle, panel = REPO_ROOT / cfg["kaggle_data"], REPO_ROOT / cfg["panel_data"]
    kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cfg.items() if k not in ("experiment", "out_dir", "kaggle_data", "panel_data")}
    return exp_sanity.run(kaggle, panel, **kw), [kaggle, panel]


def _apy_forecast(cfg: dict):
    from . import exp_apy_forecast, real_apy

    csv = REPO_ROOT / cfg["data"]
    kw = {k: cfg[k] for k in ("state", "alpha", "train_end") if k in cfg}
    for k in ("era", "cal_years", "test_years"):
        if k in cfg:
            kw[k] = tuple(cfg[k])
    cc = None
    if cfg.get("crosscheck"):
        cc = real_apy.crosscheck(real_apy.load_panel(csv, cfg.get("state", "Manipur")), cfg["crosscheck"])
    wcsv = REPO_ROOT / cfg["weather_csv"] if cfg.get("weather_csv") else None
    scsv = REPO_ROOT / cfg["soil_csv"] if cfg.get("soil_csv") else None
    metrics = exp_apy_forecast.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 20), crosscheck=cc, weather_csv=wcsv, soil_csv=scsv, screen_implausible=bool(cfg.get("screen_implausible", False)), **kw)
    return metrics, [csv] + [p for p in (wcsv, scsv) if p]


def _federated_apy(cfg: dict):
    from . import exp_federated

    csv = REPO_ROOT / cfg["data"]
    kw = {k: cfg[k] for k in ("state", "train_end", "early_train_end", "rounds", "epochs", "lr", "lam", "mu", "batch", "finetune_epochs") if k in cfg}
    for k in ("era", "test_years", "early_test_years"):
        if k in cfg:
            kw[k] = tuple(cfg[k])
    extra = {k: REPO_ROOT / cfg[k] for k in ("weather_csv", "soil_csv") if cfg.get(k)}
    return exp_federated.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 10), **kw, **extra, screen_implausible=bool(cfg.get("screen_implausible", False))), [csv, *extra.values()]


def _privacy_apy(cfg: dict):
    from . import exp_privacy

    csv = REPO_ROOT / cfg["data"]
    kw = {k: cfg[k] for k in ("state", "train_end", "member_share", "rounds", "epochs", "lr", "lam", "batch", "delta", "clip_quantile") if k in cfg}
    for k in ("era", "test_years", "epsilons"):
        if k in cfg:
            kw[k] = tuple(cfg[k])
    return exp_privacy.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 10), **kw), [csv]


def _explain_kaggle(cfg: dict):
    from . import exp_explain

    csv = REPO_ROOT / cfg["data"]
    kw = {k: cfg[k] for k in ("n_rows", "n_perm", "alpha", "noise_frac") if k in cfg}
    return exp_explain.run(csv, seed=cfg["seed"], n_repeats=cfg.get("n_repeats", 5), **kw), [csv]


EXPERIMENTS = {"explain_kaggle": _explain_kaggle, "privacy_apy": _privacy_apy, "federated_apy": _federated_apy, "apy_forecast": _apy_forecast, "ope_synthetic": _ope_synthetic, "ope_real": _ope_real, "twin": _twin, "twin_robust": _twin_robust, "twin_improved": _twin_improved, "sanity": _sanity, "shift_panel": _shift_panel, "economics_synthetic": _economics_synthetic, "bandit_synthetic": _bandit_synthetic, "fewshot_priors": _fewshot_priors, "missing_conformal": _missing_conformal, "missing_extras": _missing_extras, "sensor_conformal": _sensor_conformal, "sensor_drift": _sensor_drift, "paper4_extras": _paper4_extras, "paper4_more": _paper4_more, "paper5_more": _paper5_more, "paper6_more": _paper6_more, "federated_national": _federated_national, "yield_baselines": _yield_baselines, "oneshot_dp": _oneshot_dp, "knowledge_controls": _knowledge_controls, "second_benchmark": _second_benchmark, "sensor_scores": _sensor_scores, "explain_real": _explain_real, "kaggle_audit": _kaggle_audit, "kaggle_forensics": _kaggle_forensics, "roar": _roar, "tamper": _tamper, "agrifield_audit": _agrifield_audit,
               "conformal_kaggle": _conformal_kaggle, "knowledge_kaggle": _knowledge_kaggle}


def main(argv: list[str] | None = None) -> Path:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config")
    args = ap.parse_args(argv)
    cfg = yaml.safe_load(Path(args.config).read_text())
    exp = cfg["experiment"]
    if exp not in EXPERIMENTS:
        raise SystemExit(f"unknown experiment {exp!r}; known: {sorted(EXPERIMENTS)}")
    set_seed(cfg["seed"])
    metrics, data_files = EXPERIMENTS[exp](cfg)
    path = write_run(REPO_ROOT / cfg.get("out_dir", "results"), exp, cfg, cfg["seed"], metrics, data_files)
    print(f"wrote {path}")
    return path


if __name__ == "__main__":
    main()
