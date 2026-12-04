import numpy as np

from cropdss import selective
from cropdss.conformal import conformal_quantile
from cropdss.weighted_conformal import mask_density_ratio, weighted_conformal_sets, weighted_quantile


def test_weighted_quantile_reduces_to_exact_order_statistic_with_unit_weights():
    rng = np.random.default_rng(0)
    for n in (19, 50, 99):
        s = rng.random(n)
        for a in (0.1, 0.2):
            assert weighted_quantile(s, np.ones(n), 1.0, a) == conformal_quantile(s, a)


def test_weighted_quantile_infinite_when_unreachable_and_heavy_test_weight_widens():
    s = np.linspace(0, 1, 10)
    assert weighted_quantile(s, np.ones(10), 1.0, 0.01) == float("inf")
    assert weighted_quantile(s, np.ones(10), 50.0, 0.1) >= weighted_quantile(s, np.ones(10), 1.0, 0.1)


def test_density_ratio_direction_and_sets_shape():
    rng = np.random.default_rng(1)
    mc = rng.random((600, 7)) < 0.1
    mt = rng.random((600, 7)) < 0.5
    wc, wt = mask_density_ratio(mc, mt)
    assert wt.mean() > wc.mean()                       # test-like masks get larger ratios
    P = rng.dirichlet(np.ones(4), size=50)
    sets = weighted_conformal_sets(rng.random(600), wc, P, wt[:50], 0.1)
    assert sets.shape == (50, 4) and sets.any(axis=1).all()


def test_weighted_restores_coverage_under_known_mask_shift():
    # score distribution depends on #missing: more missing => larger scores; calibrate at low rate, test at high rate
    rng = np.random.default_rng(2)

    def draw(n, rate):
        m = rng.random((n, 6)) < rate
        return m, rng.random(n) ** (1.0 / (1 + 2 * m.sum(axis=1)))     # larger scores with more missing
    mc, sc = draw(4000, 0.1)
    mt, st = draw(4000, 0.5)
    q_unw = conformal_quantile(sc, 0.1)
    wc, wt = mask_density_ratio(mc, mt)
    cov_unw = (st <= q_unw).mean()
    cov_w = np.mean([st[i] <= weighted_quantile(sc, wc, wt[i], 0.1) for i in range(0, 4000, 4)])
    assert cov_unw < 0.8 and abs(cov_w - 0.9) < 0.04


def test_risk_coverage_oracle_beats_random_and_mi_nonnegative():
    rng = np.random.default_rng(3)
    err = (rng.random(2000) < 0.3).astype(float)
    oracle = selective.risk_coverage(err + 0.01 * rng.random(2000), err)
    rand = selective.risk_coverage(rng.random(2000), err)
    assert oracle["aurc"] < 0.5 * rand["aurc"] and abs(rand["risk_full"] - err.mean()) < 1e-9
    P = [rng.dirichlet(np.ones(5), size=100) for _ in range(4)]
    assert (selective.ensemble_mutual_information(P) >= -1e-9).all()
    one = np.tile(rng.dirichlet(np.ones(5), size=100), (1, 1))
    assert np.allclose(selective.ensemble_mutual_information([one, one, one]), 0, atol=1e-9)


def test_extras_experiment_runs_on_tiny_table(tmp_path):
    import numpy as np
    import pandas as pd

    from cropdss import exp_missing_extras as em
    from cropdss.constants import FEATURES
    rng = np.random.default_rng(0)
    centers = np.random.default_rng(5).normal(0, 3, size=(4, 7))
    df = pd.concat([pd.DataFrame(centers[c] + rng.normal(0, 1.2, (80, 7)), columns=FEATURES).assign(label=f"c{c}") for c in range(4)])
    p = tmp_path / "t.csv"; df.to_csv(p, index=False)
    m = em.run(p, n_repeats=2, ensemble=2, max_rates=(0.25, 0.5))
    r = m["results"]
    assert "mask_shift/mcar0.4/weighted_marginal" in r and "abstention/ensemble_mutual_information" in r and "aug_range/max_rate0.25/mixed0.6" in r
    assert r["abstention/random"]["aurc"]["mean"] > r["abstention/one_minus_max_prob"]["aurc"]["mean"]
