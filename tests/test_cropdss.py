"""Tests for the cropdss library (splits, stats, missingness, lint, runlog). No torch needed."""
import json
import textwrap

import numpy as np
import pytest

from cropdss import lint_numbers, missingness, runlog, splits, stats


# ----------------------------------------------------------------------------- splits
def test_repeated_stratified_kfold_disjoint_and_complete():
    y = np.repeat(np.arange(4), 25)
    seen = {}
    for rep, _fold, tr, te in splits.repeated_stratified_kfold(y, 5, 3, seed=1):
        splits.assert_disjoint_rows(tr, te)
        assert len(tr) + len(te) == len(y)
        seen.setdefault(rep, []).append(te)
    for tests in seen.values():                           # each repeat covers every row exactly once
        assert sorted(np.concatenate(tests)) == list(range(len(y)))


def test_leave_group_out_never_shares_groups():
    g = np.array(["a"] * 5 + ["b"] * 7 + ["c"] * 4)
    got = list(splits.leave_group_out(g))
    assert {x[0] for x in got} == {"a", "b", "c"}
    for held, tr, te in got:
        splits.assert_disjoint_groups(g, tr, te)
        assert set(g[te]) == {held}


def test_group_leakage_is_detected():
    g = np.array([0, 0, 1, 1])
    with pytest.raises(AssertionError, match="group leakage"):
        splits.assert_disjoint_groups(g, np.array([0, 2]), np.array([1, 3]))


def test_group_splits_need_groups():
    with pytest.raises(ValueError):
        list(splits.leave_group_out([1, 1, 1]))
    with pytest.raises(ValueError):
        list(splits.group_kfold([1, 2], n_splits=5))


# ----------------------------------------------------------------------------- stats
def test_mean_ci_contains_mean_and_shrinks_with_n():
    rng = np.random.default_rng(0)
    small, big = mean_ci_pair(rng, 10), mean_ci_pair(rng, 1000)
    assert small["lo"] < small["mean"] < small["hi"]
    assert (big["hi"] - big["lo"]) < (small["hi"] - small["lo"])


def mean_ci_pair(rng, n):
    return stats.mean_ci(rng.normal(0.9, 0.05, n))


def test_paired_bootstrap_identical_models_is_null():
    c = np.random.default_rng(0).random(300) < 0.9
    r = stats.paired_bootstrap(c, c, n_boot=2000)
    assert r["diff"] == 0 and r["lo"] == 0 == r["hi"] and r["p"] == 1.0


def test_paired_bootstrap_detects_clear_difference():
    rng = np.random.default_rng(1)
    a = rng.random(400) < 0.95
    b = rng.random(400) < 0.70
    r = stats.paired_bootstrap(a, b, n_boot=4000)
    assert r["lo"] > 0 and r["p"] < 0.01


def test_mcnemar_known_values():
    a = np.array([1] * 8 + [0] * 2 + [1] * 10, dtype=bool)
    b = np.array([0] * 8 + [1] * 2 + [1] * 10, dtype=bool)
    r = stats.mcnemar_exact(a, b)
    assert (r["only_a_correct"], r["only_b_correct"]) == (8, 2)
    assert abs(r["p"] - 0.109375) < 1e-9                  # exact binomial: P(X<=2 | n=10) * 2
    assert stats.mcnemar_exact(a, a)["p"] == 1.0


def test_one_test_sample_is_not_significant():
    """The core Paper-1 point: 1 sample difference out of 330 is indistinguishable."""
    a = np.ones(330, dtype=bool)
    b = a.copy(); b[0] = False
    assert stats.mcnemar_exact(a, b)["p"] == 1.0
    assert stats.paired_bootstrap(a, b, 4000)["lo"] <= 0 <= stats.paired_bootstrap(a, b, 4000)["hi"]


def test_nadeau_bengio_is_more_conservative_than_naive_t():
    from scipy import stats as sp
    d = np.array([0.004, 0.002, 0.006, 0.003, 0.005, 0.004, 0.001, 0.007, 0.003, 0.005])
    naive_p = sp.ttest_1samp(d, 0).pvalue
    nb = stats.nadeau_bengio(d, n_train=1760, n_test=440)
    assert nb["p"] > naive_p and nb["df"] == len(d) - 1


def test_nadeau_bengio_zero_variance():
    assert stats.nadeau_bengio(np.zeros(5), 100, 25)["p"] == 1.0


# ----------------------------------------------------------------------------- missingness
@pytest.fixture
def X():
    return np.random.default_rng(0).normal(size=(4000, 7))


@pytest.mark.parametrize("fn", ["mcar", "mnar"])
def test_rates_match_target(X, fn):
    m = getattr(missingness, fn)(X, 0.3, rng=1)
    assert abs(m.mean() - 0.3) < 0.02 and m.shape == X.shape


def test_mar_driver_never_missing_and_rate_ok(X):
    m = missingness.mar(X, 0.3, driver=2, rng=1)
    assert not m[:, 2].any()
    others = np.delete(m, 2, axis=1)
    assert abs(others.mean() - 0.3) < 0.02


def test_mar_depends_on_driver(X):
    m = missingness.mar(X, 0.3, driver=0, rng=1)
    hi = m[X[:, 0] > np.median(X[:, 0]), 1:].mean()
    lo = m[X[:, 0] <= np.median(X[:, 0]), 1:].mean()
    assert hi > lo + 0.1


def test_mnar_depends_on_own_value(X):
    m = missingness.mnar(X, 0.3, rng=1)
    for j in range(X.shape[1]):
        assert m[X[:, j] > np.median(X[:, j]), j].mean() > m[X[:, j] <= np.median(X[:, j]), j].mean() + 0.1


def test_block_missing_drops_groups_together(X):
    m = missingness.block_missing(X, [[0, 1, 2]], 0.4, rng=3)
    assert (m[:, 0] == m[:, 1]).all() and (m[:, 1] == m[:, 2]).all() and not m[:, 3:].any()
    assert abs(m[:, 0].mean() - 0.4) < 0.03


def test_apply_mask_does_not_mutate(X):
    before = X.copy()
    m = missingness.mcar(X, 0.2, rng=0)
    out = missingness.apply_mask(X, m)
    assert np.array_equal(X, before) and np.isnan(out).sum() == m.sum()


def test_missingness_is_reproducible(X):
    assert (missingness.mcar(X, 0.2, rng=5) == missingness.mcar(X, 0.2, rng=5)).all()


# ----------------------------------------------------------------------------- lint
BAD = textwrap.dedent("""
    import matplotlib.pyplot as plt
    accs = [97.88, 99.39, 99.70, 99.39]
    plt.bar(range(4), accs)
    ax.text(0.245, 3.5, "x")
""")
GOOD = textwrap.dedent("""
    import json, matplotlib.pyplot as plt
    m = json.load(open("metrics.json"))["metrics"]
    fig, ax = plt.subplots(figsize=(9, 5), dpi=200)
    ax.plot(m["x"], m["y"], linewidth=2.5, alpha=0.8)
    ax.set_ylim(0, 1)
""")


def test_lint_flags_hardcoded_arrays_and_literals():
    v = lint_numbers.find_violations(BAD)
    assert any(m.startswith("R1") for _, m in v)
    assert any("0.245" in m for _, m in v)


def test_lint_accepts_metrics_driven_plotting():
    assert lint_numbers.find_violations(GOOD) == []


def test_lint_catches_the_removed_figure_generator():
    """Regression: the deleted generate_all_paper_figures.py literals must be flagged."""
    src = "accs = [97.88, 99.39, 99.70, 99.39, 99.70, 99.09, 99.39, 98.79]\nraw_kg = [97.88, 71.88, 48.24, 27.52]\n"
    v = lint_numbers.find_violations(src)
    assert len([1 for _, m in v if m.startswith("R1")]) == 2


def test_lint_cli_exit_codes(tmp_path):
    bad = tmp_path / "bad.py"; bad.write_text(BAD)
    good = tmp_path / "good.py"; good.write_text(GOOD)
    assert lint_numbers.main([str(bad)]) == 1
    assert lint_numbers.main([str(good)]) == 0


# ----------------------------------------------------------------------------- runlog
def test_write_run_records_provenance(tmp_path):
    data = tmp_path / "d.csv"; data.write_text("a,b\n1,2\n")
    p = runlog.write_run(tmp_path / "res", "demo", {"k": 1}, 7, {"acc": np.float64(0.5), "arr": np.arange(2)}, [data])
    rec = json.loads(p.read_text())
    assert rec["seed"] == 7 and rec["config"] == {"k": 1} and rec["metrics"] == {"acc": 0.5, "arr": [0, 1]}
    assert len(rec["data_hash"]) == 64 and rec["run_id"].startswith("demo_s7_")
    assert "git_sha" in rec and rec["created_utc"]


def test_run_id_changes_with_data_or_config(tmp_path):
    d1 = tmp_path / "a.csv"; d1.write_text("x"); d2 = tmp_path / "b.csv"; d2.write_text("y")
    a = runlog.make_run_id("e", 0, {"k": 1}, runlog.data_hash([d1]))
    assert a == runlog.make_run_id("e", 0, {"k": 1}, runlog.data_hash([d1]))
    assert a != runlog.make_run_id("e", 0, {"k": 2}, runlog.data_hash([d1]))
    assert a != runlog.make_run_id("e", 0, {"k": 1}, runlog.data_hash([d2]))


def test_set_seed_is_deterministic():
    runlog.set_seed(3); a = np.random.rand(3)
    runlog.set_seed(3); b = np.random.rand(3)
    assert (a == b).all()


def test_holm_adjust_matches_a_hand_computation_and_is_monotone():
    from cropdss import stats as st
    adj = st.holm_adjust([0.01, 0.04, 0.03, 0.005])
    # sorted: 0.005*4=0.02, 0.01*3=0.03, 0.03*2=0.06, 0.04*1=0.04 -> running max -> 0.02, 0.03, 0.06, 0.06
    assert np.allclose(adj, [0.03, 0.06, 0.06, 0.02])
    assert np.isnan(st.holm_adjust([0.5, float("nan")])[1]) and st.holm_adjust([0.9, 0.99]).max() <= 1.0


def test_ci_helpers_roundtrip_and_widening():
    from cropdss import stats as st
    x = np.array([0.5, 0.7, 0.2, 0.9, 0.4, 0.6])
    d = st.mean_ci(x)
    assert abs(st.se_from_ci(d) - x.std(ddof=1) / np.sqrt(len(x))) < 1e-12
    from scipy import stats as sp
    assert abs(st.p_value_from_ci(d) - sp.ttest_1samp(x, 0).pvalue) < 1e-12
    w = st.widen_interval(d, m=10)
    assert w["lo"] < d["lo"] and w["hi"] > d["hi"] and w["m"] == 10
    assert abs(st.widen_interval(d, m=1)["lo"] - d["lo"]) < 1e-12
