"""Knowledge layer: schema, trapezoid margins, masks, rule trace, controls, IO, provenance."""
import numpy as np
import pytest
import yaml

from cropdss.knowledge import Envelope, KnowledgeBase, trapezoid

FEATS = ["temperature", "humidity", "ph"]
CROPS = ["rice", "wheat", "cotton"]


def kb():
    envs = [
        Envelope("rice", "temperature", 10, 20, 30, 40, "unit-test"),
        Envelope("rice", "humidity", 50, 60, 90, 100, "unit-test"),
        Envelope("rice", "ph", 5.0, 5.5, 6.5, 7.0, "unit-test"),
        Envelope("wheat", "temperature", 0, 10, 20, 25, "unit-test"),
        Envelope("wheat", "humidity", 30, 40, 60, 70, "unit-test"),
        Envelope("wheat", "ph", 6.0, 6.5, 7.5, 8.0, "unit-test"),
    ]                                                       # cotton has no rules (uncovered)
    return KnowledgeBase(envs, CROPS, FEATS)


# ---------------------------------------------------------------- schema
def test_envelope_validation_and_mandatory_provenance():
    with pytest.raises(ValueError, match="vmin <= opt_lo"):
        Envelope("a", "f", 5, 3, 8, 9, "s")
    with pytest.raises(ValueError, match="provenance"):
        Envelope("a", "f", 1, 2, 3, 4, "")
    with pytest.raises(ValueError, match="outside crop/feature lists"):
        KnowledgeBase([Envelope("rice", "rainfall", 0, 1, 2, 3, "s")], CROPS, FEATS)


def test_trapezoid_shape():
    v = np.array([9, 10, 15, 20, 25, 30, 35, 40, 41], dtype=float)
    m = trapezoid(v, 10, 20, 30, 40)
    assert m.tolist() == pytest.approx([0, 0, 0.5, 1, 1, 1, 0.5, 0, 0])


def test_trapezoid_zero_width_ramps_are_box_edges():
    m = trapezoid(np.array([4.9, 5, 7, 10, 10.1]), 5, 5, 10, 10)                # box [5, 10]
    assert m.tolist() == [0, 1, 1, 1, 0]


# ---------------------------------------------------------------- computations
def test_margin_tensor_and_uncovered_cells_are_nan_and_neutral_in_features():
    X = np.array([[25.0, 70.0, 6.0]])
    t = kb().margin_tensor(X)
    assert t.shape == (1, 3, 3) and np.isnan(t[0, 2]).all()                     # cotton uncovered
    assert t[0, 0].tolist() == [1, 1, 1]                                        # rice: inside every optimum band
    assert t[0, 1].tolist() == [0, 0, 0]                                        # wheat: exactly ON each hard bound -> margin 0
    X2 = np.array([[22.0, 65.0, 6.8]])                                          # wheat: T and H on their upper ramps, pH inside the optimum band
    assert kb().margin_tensor(X2)[0, 1].tolist() == pytest.approx([0.6, 0.5, 1.0])   # T (25-22)/5; H (70-65)/10; pH 6.8 inside optimum 6.5-7.5
    f = kb().margin_features(X)
    assert f.shape == (1, 9) and f[0, 6:].tolist() == [1.0, 1.0, 1.0]           # uncovered -> neutral 1


def test_violation_counts_and_feasible_mask():
    X = np.array([[25.0, 70.0, 6.0],        # rice ok on all 3; wheat: T=25 is at vmax edge (ok), humidity 70 edge ok, pH 6.0 edge ok
                  [35.0, 70.0, 4.0]])       # rice: T ok, pH 4 violates; wheat: T 35 violates, pH 4 violates
    v = kb().violation_counts(X)
    assert v[0].tolist() == [0, 0, 0] and v[1].tolist() == [1, 2, 0]
    assert kb().feasible_mask(X, 0).tolist() == [[True, True, True], [False, False, True]]
    assert kb().feasible_mask(X, 1).tolist() == [[True, True, True], [True, False, True]]


def test_apply_mask_renormalises_and_fails_open():
    X = np.array([[35.0, 70.0, 4.0], [-50.0, -5.0, 20.0]])
    p = np.array([[0.5, 0.3, 0.2], [0.5, 0.3, 0.2]])
    q, n_all = kb().apply_mask(p, X, 0)
    assert q[0].tolist() == pytest.approx([0.0, 0.0, 1.0])                      # only uncovered cotton stays feasible
    assert n_all == 0
    # all three infeasible when cotton had a rule: simulate with a KB where cotton is violated too
    envs = list(kb().env.values()) + [Envelope("cotton", "temperature", 20, 25, 30, 35, "unit-test")]
    k2 = KnowledgeBase(envs, CROPS, FEATS)
    q2, n2 = k2.apply_mask(p[:1], np.array([[-50.0, 70.0, 6.0]]), 0)
    assert n2 == 1 and q2[0].tolist() == pytest.approx(p[0].tolist())            # fail-open: unchanged


def test_violation_rate():
    X = np.array([[25.0, 70.0, 6.0], [35.0, 70.0, 4.0], [35.0, 70.0, 4.0]])
    assert kb().violation_rate(X, np.array([0, 0, 1])) == pytest.approx(2 / 3)
    assert kb().violation_rate(X, np.array([0, 0, 1]), max_violations=1) == pytest.approx(1 / 3)


def test_rule_trace_is_computed_and_carries_provenance():
    tr = kb().rule_trace([35.0, 70.0, 6.0], "rice")
    by = {r["feature"]: r for r in tr}
    assert by["temperature"]["status"] == "marginal" and by["temperature"]["margin"] == pytest.approx(0.5)   # (40-35)/(40-30)
    assert by["ph"]["status"] == "pass" and by["ph"]["source"] == "unit-test"
    assert kb().rule_trace([1, 1, 1], "cotton")[0]["status"] == "no_rule"
    assert kb().rule_trace([45.0, 70.0, 6.0], "rice")[0]["status"] == "fail"


# ---------------------------------------------------------------- controls
def test_shuffled_is_a_derangement_over_covered_crops_and_flagged():
    s = kb().shuffled(seed=1)
    assert s.has("rice", "temperature") and s.has("wheat", "temperature") and not s.has("cotton", "temperature")
    assert s.env[("rice", "temperature")].vmin == 0 and s.env[("wheat", "temperature")].vmin == 10   # swapped
    assert all(e.source.startswith("SHUFFLED_CONTROL") for e in s.env.values())
    with pytest.raises(ValueError):
        KnowledgeBase([Envelope("rice", "ph", 5, 5, 6, 6, "s")], CROPS, FEATS).shuffled()


def test_shuffled_is_reproducible_and_changes_feasibility():
    X = np.array([[35.0, 80.0, 5.2]])                      # fits rice's envelope, not wheat's
    assert kb().shuffled(3).feasible_mask(X).tolist() == kb().shuffled(3).feasible_mask(X).tolist()
    assert kb().feasible_mask(X).tolist() == [[True, False, True]]            # rice yes, wheat no, cotton uncovered
    assert kb().shuffled(3).feasible_mask(X).tolist() == [[False, True, True]]   # envelopes swapped between rice and wheat


def test_perturbed_keeps_valid_envelopes_and_flags_provenance():
    p = kb().perturbed(0.3, seed=0)
    for e in p.env.values():
        assert e.vmin <= e.opt_lo <= e.opt_hi <= e.vmax and e.source.startswith("PERTURBED_CONTROL")
    wide = kb().perturbed(0.0, seed=0)
    assert all(wide.env[k].vmin == pytest.approx(kb().env[k].vmin) for k in kb().env)


# ---------------------------------------------------------------- constructors and IO
def test_from_training_data_percentiles():
    rng = np.random.default_rng(0)
    X = np.vstack([rng.normal(20, 1, (500, 3)), rng.normal(5, 1, (500, 3))])
    y = np.repeat([0, 1], 500)
    k = KnowledgeBase.from_training_data(X, y, ["a", "b"], FEATS)
    e = k.env[("a", "temperature")]
    assert 16 < e.vmin < 18.5 and 21.5 < e.vmax < 24 and e.vmin < e.opt_lo < e.opt_hi < e.vmax
    assert "data-derived" in e.source and "n=500" in e.source


def test_from_advisory_rules_box_envelopes_and_provenance(tmp_path):
    p = tmp_path / "rules.yaml"
    p.write_text(yaml.safe_dump({"Rice": {"temp_range": [22, 32], "humidity_range": [70, 90], "pH_range": [5.5, 6.5]}}))
    k = KnowledgeBase.from_advisory_rules(p, {"rice": "Rice", "wheat": "Wheat"}, CROPS)
    assert k.covered_crops() == ["rice"] and k.covered_cells() == 3
    e = k.env[("rice", "temperature")]
    assert (e.vmin, e.opt_lo, e.opt_hi, e.vmax) == (22, 22, 32, 32)                 # box: no optimum invented
    assert "no optimum" in e.source and e.licence.startswith("CC-BY")


def test_csv_roundtrip_preserves_provenance(tmp_path):
    path = tmp_path / "kb.csv"; kb().to_csv(path)
    k2 = KnowledgeBase.from_csv(path, CROPS, FEATS)
    assert k2.env == kb().env


def test_value_exactly_on_a_hard_bound_is_inside_not_a_violation():
    """Regression: margin is 0 on the bound, but the bound itself is allowed."""
    k = kb()
    on_bounds = np.array([[40.0, 100.0, 5.0], [10.0, 50.0, 7.0]])              # rice vmax/vmin on every feature
    assert k.margin_tensor(on_bounds)[:, 0, :].tolist() == [[0, 0, 0], [0, 0, 0]]
    assert k.violation_counts(on_bounds)[:, 0].tolist() == [0, 0]
    just_out = np.array([[40.01, 100.0, 5.0]])
    assert k.violation_counts(just_out)[0, 0] == 1
    assert k.rule_trace([40.0, 100.0, 5.0], "rice")[0]["status"] == "marginal"   # margin 0 but inside
    assert k.rule_trace([40.01, 100.0, 5.0], "rice")[0]["status"] == "fail"


def test_margin_features_covered_has_only_rule_columns():
    k = kb()                                              # rice + wheat x 3 features = 6 covered cells; cotton none
    X = np.array([[25.0, 70.0, 6.0], [22.0, 65.0, 6.8]])
    f = k.margin_features_covered(X)
    assert f.shape == (2, 6) and k.covered_cells() == 6
    assert k.covered_cell_index()[0] == (0, 0) and k.covered_cell_index()[-1] == (1, 2)
    assert f[0].tolist() == [1, 1, 1, 0, 0, 0]            # rice inside optimum; wheat exactly on hard bounds
    empty = KnowledgeBase([], CROPS, FEATS)
    assert empty.margin_features_covered(X).shape == (2, 0)
