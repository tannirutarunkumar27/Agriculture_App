"""Smoke/behaviour tests for the few-shot priors experiment on a tiny synthetic table (no real data, no network)."""
import numpy as np
import pandas as pd
import yaml

from cropdss import exp_fewshot as ef
from cropdss import exp_knowledge as ek

CROPS = ["lentil", "maize", "mango", "rice"]


def synth(tmp_path, n_per=120, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for i, c in enumerate(CROPS):
        Xc = rng.normal(0, 1, (n_per, 7))
        Xc[:, 3] = 15 + 6 * i + rng.normal(0, 1.2, n_per)       # temperature separates crops
        Xc[:, 5] = 5.5 + 0.5 * i + rng.normal(0, 0.25, n_per)   # ph
        Xc[:, 4] = 60 + 6 * i + rng.normal(0, 3.0, n_per)       # humidity
        rows.append(pd.DataFrame(Xc, columns=ek.FEATURES).assign(label=c))
    csv = tmp_path / "t.csv"; pd.concat(rows).to_csv(csv, index=False)
    temp = {"Lentil": (11, 20), "Maize": (17, 26), "Mango": (23, 32), "Rice": (29, 38)}
    y = {n: {"temp_range": list(t), "humidity_range": [50, 90], "pH_range": [5.0, 8.0], "soil_moisture_min": 30} for n, t in temp.items()}
    ry = tmp_path / "rules.yaml"; ry.write_text(yaml.safe_dump(y))
    return csv, ry


def test_structure_arms_and_grids(tmp_path, monkeypatch):
    csv, rules = synth(tmp_path)
    monkeypatch.setattr(ef, "ADVISORY_CROP_MAP", {"lentil": "Lentil", "maize": "Maize", "mango": "Mango", "rice": "Rice"})
    m = ef.run(csv, rules_path=rules, seed=0, n_repeats=2, shots=(5,), n_rare=2)
    arms = m["arms"]["fewshot_5"]
    for a in ("base", "balanced_relaxed", "logit_adjust", "soft:advisory", "pool:advisory", "soft:advisory_shuffled",
              "pool:advisory_shuffled", "soft:oracle_env", "pool:oracle_env"):
        assert a in arms, a
    assert not any("train_env" in a for a in arms)                              # leaky-selection arm deliberately excluded
    ch = m["chosen_strength"]["fewshot_5"]
    assert all(v["mean"] in ef.LAMBDA_GRID or 0 <= v["mean"] <= max(ef.LAMBDA_GRID) for k, v in ch.items() if k.startswith("soft"))
    assert all(0 <= v["mean"] <= max(ef.W_GRID) for k, v in ch.items() if k.startswith("pool"))
    assert 0 in ef.TAU_GRID and 0 in ef.LAMBDA_GRID and 0 in ef.W_GRID           # "ignore the prior" is always allowed
    assert m["protocol"]["oracle_env_is_leaky_ceiling"] is True and "paired_vs_base" in m


def test_soft_priors_do_not_collapse_when_the_knowledge_is_right_or_wrong(tmp_path, monkeypatch):
    csv, rules = synth(tmp_path, n_per=150)
    monkeypatch.setattr(ef, "ADVISORY_CROP_MAP", {"lentil": "Lentil", "maize": "Maize", "mango": "Mango", "rice": "Rice"})
    m = ef.run(csv, rules_path=rules, seed=1, n_repeats=3, shots=(5,), n_rare=2)
    arms = m["arms"]["fewshot_5"]
    base = arms["base"]["accuracy"]["mean"]
    for a in ("soft:advisory", "pool:advisory", "soft:advisory_shuffled", "pool:advisory_shuffled"):
        # unlike a hard mask (which lost 5-33 points on real data), a soft prior with OOF-chosen strength stays near the base
        assert arms[a]["accuracy"]["mean"] >= base - 0.08, a
