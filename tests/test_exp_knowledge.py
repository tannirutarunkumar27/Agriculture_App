"""Smoke/behaviour tests for the Paper 2 experiment on a tiny synthetic table (no real data, no network)."""
import numpy as np
import pandas as pd
import yaml

from cropdss import exp_knowledge as ek

CROPS = ["lentil", "maize", "mango", "rice"]


def synth(tmp_path, n_per=80, seed=0):
    rng = np.random.default_rng(seed)
    centers = {c: rng.normal(0, 1, 7) * 2 for c in CROPS}
    rows = []
    for i, c in enumerate(CROPS):
        Xc = centers[c] + rng.normal(0, 0.6, (n_per, 7))
        Xc[:, 3] = 15 + 5 * i + rng.normal(0, 1.0, n_per)         # temperature separates crops
        Xc[:, 5] = 5.5 + 0.4 * i + rng.normal(0, 0.2, n_per)      # ph
        Xc[:, 4] = 60 + 5 * i + rng.normal(0, 3.0, n_per)         # humidity
        rows.append(pd.DataFrame(Xc, columns=ek.FEATURES).assign(label=c))
    csv = tmp_path / "t.csv"; pd.concat(rows).to_csv(csv, index=False)
    rules = {"Lentil": (13, 22), "Maize": (18, 28), "Mango": (23, 33), "Rice": (28, 38)}
    y = {n: {"temp_range": list(t), "humidity_range": [50, 80], "pH_range": [5.0, 7.5]} for n, t in rules.items()}
    ry = tmp_path / "rules.yaml"; ry.write_text(yaml.safe_dump(y))
    return csv, ry


def test_shift_inputs_is_physical_and_does_not_touch_npk():
    X = np.array([[10.0, 20, 30, 25, 70, 6.0, 100.0]])
    Xs = ek.shift_inputs(X)
    assert Xs[0].tolist() == [10, 20, 30, 28.0, 60.0, 6.4, 130.0]


def test_experiment_structure_and_controls(tmp_path, monkeypatch):
    csv, rules = synth(tmp_path)
    monkeypatch.setattr(ek, "ADVISORY_CROP_MAP", {"lentil": "Lentil", "maize": "Maize", "mango": "Mango", "rice": "Rice"})
    m = ek.run(csv, rules_path=rules, ecocrop_path=None, seed=0, n_repeats=1, shots=(5,), n_rare=2)
    assert set(m["arms"]) == {"iid", "shift", "fewshot_5"}
    arms = m["arms"]["iid"]
    for a in ("none", "label_reference", "feat:advisory", "feat:advisory_shuffled", "feat:train_env", "feat:oracle_env",
              "mask0:advisory", "mask1:advisory_shuffled"):
        assert a in arms, a
    assert "rare_recall" in m["arms"]["fewshot_5"]["none"] and "rare_recall" not in arms["none"]
    assert m["protocol"]["oracle_env_is_leaky_ceiling"] is True and m["protocol"]["ecocrop_used"] is False
    assert "paired_accuracy_vs_none" in m and "feat:advisory" in m["paired_accuracy_vs_none"]["iid"]


def test_correct_knowledge_discriminates_better_than_wrong_and_shuffled_is_worse(tmp_path, monkeypatch):
    csv, rules = synth(tmp_path)
    monkeypatch.setattr(ek, "ADVISORY_CROP_MAP", {"lentil": "Lentil", "maize": "Maize", "mango": "Mango", "rice": "Rice"})
    m = ek.run(csv, rules_path=rules, seed=1, n_repeats=1, shots=(5,), n_rare=2)
    a = m["audit"]["independent_vs_all_labels"]["advisory"]
    assert a["discrimination_ratio_wrong_over_true"] > 1.5          # right crop's envelope fits, wrong ones do not
    ref = m["arms"]["iid"]["label_reference"]["violation_top1"]
    assert ref["advisory"]["mean"] < ref["advisory_shuffled"]["mean"]


def test_masking_with_correct_knowledge_reduces_violations(tmp_path, monkeypatch):
    csv, rules = synth(tmp_path)
    monkeypatch.setattr(ek, "ADVISORY_CROP_MAP", {"lentil": "Lentil", "maize": "Maize", "mango": "Mango", "rice": "Rice"})
    m = ek.run(csv, rules_path=rules, seed=2, n_repeats=2, shots=(5,), n_rare=2)
    iid = m["arms"]["iid"]
    none_v = iid["none"]["violation_top1"]["advisory"]["mean"]
    mask_v = iid["mask0:advisory"]["violation_top1"]["advisory"]["mean"]
    assert mask_v <= none_v + 1e-9                                  # a hard mask cannot add violations


def test_label_audit_breakdown_localises_the_conflict():
    """A rule table that is wrong for exactly one crop/feature must be traced to that crop and feature."""
    from cropdss.knowledge import Envelope, KnowledgeBase
    crops, feats = ["a", "b"], ek.FEATURES
    rng = np.random.default_rng(0)
    X = np.vstack([rng.normal(20, 1, (200, 7)), rng.normal(5, 1, (200, 7))]); y = np.repeat([0, 1], 200)
    ft = feats.index("temperature"); fp = feats.index("ph")
    envs = [Envelope("a", "temperature", 15, 18, 22, 25, "t"), Envelope("a", "ph", 15, 18, 22, 25, "t"),
            Envelope("b", "temperature", 0, 3, 7, 10, "t"), Envelope("b", "ph", 100, 101, 102, 103, "t")]   # b/ph is wrong
    kb = KnowledgeBase(envs, crops, feats)
    a = ek.label_audit(X, y, {"kb": kb}, crops)["kb"]
    assert a["per_crop_label_violation_rate"]["a"] < 0.05 and a["per_crop_label_violation_rate"]["b"] == 1.0
    assert a["per_feature_label_violation_rate"]["temperature"] < 0.05 and a["per_feature_label_violation_rate"]["ph"] > 0.45
    assert set(a["per_feature_label_violation_rate"]) == {"temperature", "ph"}


def test_label_audit_matches_a_brute_force_reference_with_fractional_means():
    """Regression: an object-dtype np.mean truncated each row's mean to an integer, so rare violations
    (true mean 1/21 = 0.048) became 0 and the wrong-crop violation rate was understated ~50x."""
    from cropdss.knowledge import Envelope, KnowledgeBase
    rng = np.random.default_rng(3)
    crops = [f"c{i}" for i in range(8)]
    feats = ek.FEATURES
    X = rng.normal(0, 1, (300, 7)); y = rng.integers(0, 8, 300)
    envs = []
    for c in crops[:6]:                                                     # 6 covered, 2 uncovered crops
        for f in ("temperature", "ph", "humidity"):
            mid = rng.normal(0, 0.3); w = rng.uniform(1.8, 3.0)             # wide boxes -> violations are RARE
            envs.append(Envelope(c, f, mid - w, mid - w / 2, mid + w / 2, mid + w, "t"))
    kb = KnowledgeBase(envs, crops, feats)
    got = ek.label_audit(X, y, {"kb": kb}, crops)["kb"]

    lo = {(e.crop, e.feature): (e.vmin, e.vmax) for e in envs}
    covered = [c for c in crops if any((c, f) in lo for f in feats)]
    def viol(i, c):
        return sum(1 for fi, f in enumerate(feats) if (c, f) in lo and not (lo[(c, f)][0] <= X[i, fi] <= lo[(c, f)][1]))
    true_v, wrong_m = [], []
    for i in range(len(y)):
        tc = crops[y[i]]
        if tc in covered:
            true_v.append(viol(i, tc)); wrong_m.append(np.mean([viol(i, c) for c in covered if c != tc]))
    assert 0 < np.mean(wrong_m) < 1                                         # fractional, i.e. the truncation case
    assert got["label_mean_violations"] == np.float64(np.mean(true_v)) or abs(got["label_mean_violations"] - np.mean(true_v)) < 1e-12
    assert abs(got["wrong_crop_mean_violations"] - np.mean(wrong_m)) < 1e-12
    assert abs(got["discrimination_ratio_wrong_over_true"] - np.mean(wrong_m) / np.mean(true_v)) < 1e-9
