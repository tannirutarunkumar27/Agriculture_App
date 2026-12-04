import numpy as np
import pandas as pd
import pytest

from cropdss import explain as ex
from cropdss import userstudy as us
from cropdss.constants import FEATURES


def test_sus_and_tlx_scoring_and_validation():
    assert us.sus_score([5, 1, 5, 1, 5, 1, 5, 1, 5, 1]) == 100.0
    assert us.sus_score([1, 5, 1, 5, 1, 5, 1, 5, 1, 5]) == 0.0
    assert us.sus_score([3] * 10) == 50.0
    assert us.tlx_raw([0, 50, 100, 50, 0, 100]) == 50.0
    with pytest.raises(ValueError):
        us.sus_score([1, 2, 3])
    with pytest.raises(ValueError):
        us.tlx_raw([101, 0, 0, 0, 0, 0])


@pytest.mark.parametrize("k", [3, 4, 6])
def test_williams_square_is_latin_and_carryover_balanced(k):
    sq = us.williams_square(k)
    assert all(sorted(sq[:, c]) == sorted(set(sq[:, c])) for c in range(k)) or k % 2 == 1      # columns: each condition once per position (even k)
    for row in sq:
        assert sorted(row) == list(range(k))
    pairs = {}
    for row in sq:
        for a, b in zip(row[:-1], row[1:], strict=True):
            pairs[(int(a), int(b))] = pairs.get((int(a), int(b)), 0) + 1
    assert len(pairs) == k * (k - 1) and len(set(pairs.values())) == 1                       # every ordered pair equally often


def test_assignment_balance_and_faulty_trials():
    seqs = us.assign_sequences(24, 3, seed=1)
    firsts = np.bincount(seqs[:, 0], minlength=3)
    assert firsts.max() - firsts.min() == 0 and seqs.shape == (24, 3)
    m = us.seed_faulty_trials(20, 0.25, seed=0)
    assert m.sum() == 5 and m.dtype == bool


def test_reliance_metrics_known_cases():
    ai = np.array([1, 1, 1, 1, 0, 0, 0, 0], dtype=bool)
    blind = us.reliance_metrics(ai, np.ones(8, dtype=bool), ai.copy())                       # always follows
    assert blind["follow_when_wrong"] == 1.0 and blind["reliance_gap"] == 0.0 and blind["appropriate_reliance"] == 0.5
    perfect = us.reliance_metrics(ai, ai.copy(), ai | ~ai, human_alone_correct=np.array([1, 0, 1, 0, 1, 0, 1, 0], dtype=bool))
    assert perfect["reliance_gap"] == 1.0 and perfect["appropriate_reliance"] == 1.0 and perfect["accuracy"] == 1.0
    assert perfect["complementary_gain"] == pytest.approx(1.0 - 0.5)


def test_paired_analysis_recovers_effect_and_holm():
    rng = np.random.default_rng(0)
    a = rng.normal(60, 10, 40)
    b = a + rng.normal(8, 8, 40)
    r = us.paired_analysis(a, b, "sus")
    assert r["lo"] > 0 and r["p_t"] < 0.01 and r["dz"] > 0.5
    rows = us.analyse_outcomes({"sus": {"A": a, "B": b}, "noise": {"A": a, "B": a + rng.normal(0, 8, 40)}}, "A", "B")
    assert rows[0]["p_t_holm"] >= rows[0]["p_t"] and rows[1]["p_t_holm"] > 0.05


def test_power_matches_known_value_and_monotone():
    assert us.n_for_power(0.5, 0.8) == 34                                                    # standard tables: dz = 0.5 -> 34 pairs
    assert us.paired_power(0.5, 34) > 0.8 > us.paired_power(0.5, 33)
    assert us.paired_power(0.3, 50) < us.paired_power(0.5, 50)


def test_support_checker_and_constrained_counterfactual():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(600, 3))
    sup = ex.support_checker(X, k=5, quantile=0.99)
    assert sup(X[:50]).mean() > 0.9 and not sup(np.array([[12.0, 12.0, 12.0]]))[0]

    def proba(Z):                                                                              # class 1 iff z0 > 0.5, smooth
        p1 = 1 / (1 + np.exp(-8 * (Z[:, 0] - 0.5)))
        return np.stack([1 - p1, p1], axis=1)
    x = np.array([-1.0, 0.0, 0.0])
    free = ex.counterfactual(proba, x, 1, [(-50, 50)] * 3, np.ones(3))
    assert free["success"] and free["plausible"] is True
    tight = ex.counterfactual(proba, x, 1, [(-50, 50)] * 3, np.ones(3), feasible=lambda Z: np.abs(Z[:, 0]) < 0.2)
    assert not tight["success"]                                                                # constraint forbids the needed move
    ok = ex.counterfactual(proba, x, 1, [(-50, 50)] * 3, np.ones(3), feasible=lambda Z: np.abs(Z[:, 0]) < 3.0)
    assert ok["success"] and ok["x_cf"][0] <= 3.0


def test_real_explanation_experiment_runs(tmp_path):
    from cropdss import exp_explain_real as eer
    rng = np.random.default_rng(0)
    rows = []
    for dn in range(4):
        for crop in ("Rice", "Maize"):
            base = rng.uniform(1, 3)
            for yr in range(2006, 2020):
                a = rng.uniform(100, 1000)
                y = base * np.exp(0.1 * rng.normal())
                rows.append({"id": len(rows), "year": f"{yr}-{yr + 1}", "state_name": "Manipur", "state_code": 1, "district_name": f"d{dn}", "district_code": dn,
                             "crop_name": crop, "crop_code": 1, "crop_type": "x", "season": "Kharif", "area": a, "area_unit": "Hectare", "production": a * y,
                             "production_unit": "Tonnes", "yield": y, "yield_unit": "Tonnes/Hectare"})
    pc = tmp_path / "p.csv"
    pd.DataFrame(rows).to_csv(pc, index=False)
    centers = np.random.default_rng(5).normal(0, 3, size=(3, 7))
    kg = pd.concat([pd.DataFrame(centers[c] + rng.normal(0, 1.0, (60, 7)), columns=FEATURES).assign(label=f"c{c}") for c in range(3)])
    kc = tmp_path / "k.csv"
    kg.to_csv(kc, index=False)
    m = eer.run(pc, kc, n_repeats=1, n_rows=6, n_perm=12, cf_rows=5)
    r = m["results"]
    assert r["yield_model/additivity_gap"]["mean"] < 1e-6
    assert "feasibility/support_q0.7:success_rate" in r
    assert r["feasibility/unconstrained:success_rate"]["mean"] >= r["feasibility/support_q0.7:success_rate"]["mean"] - 1e-12
