"""Real-reward replay (exp_ope_real) on a tiny synthetic table in the UPAg column layout, so CI needs no external data."""
import numpy as np
import pandas as pd
import pytest

from cropdss import exp_ope_real as er


@pytest.fixture(scope="module")
def csv(tmp_path_factory):
    g = np.random.default_rng(0)
    rows = []
    for dist in range(60):
        for yr in range(2013, 2025):
            for season in ("Kharif", "Rabi"):
                for c, base in (("Rice", 2000), ("Maize", 1500), ("Wheat", 2500), ("Gram", 800)):
                    if g.random() < 0.85:
                        rows.append(dict(year=f"{yr}-{yr + 1}", district_code=dist, season=season, crop_name=c, **{"yield": base * g.lognormal(0, 0.25) * (1 + 0.1 * (dist % 3 == 0))}))
    p = tmp_path_factory.mktemp("d") / "upag.csv"
    pd.DataFrame(rows).to_csv(p, index=False)
    return p


def test_units_use_real_rewards_and_a_time_split(csv):
    D = er.load_units(csv, k=4, min_allowed=3, train_last="2018-2019")
    assert D["X"].shape[0] == D["R"].shape[0] == D["allowed"].shape[0] > 500
    assert D["train"].any() and (~D["train"]).any()
    assert D["year"][D["train"]].max() <= 2018 < D["year"][~D["train"]].min()          # training years strictly before the evaluation years
    assert (D["R"][~D["allowed"]] == 0).all() and (D["R"][D["allowed"]] > 0).all()      # a reward exists exactly where the crop was grown


def test_truth_is_exact_and_true_propensity_ips_is_close(csv):
    m = er.run(csv, n_repeats=4, k=4, min_allowed=3, log_sizes=(1500,), clip=1e9)
    for t in er.TARGETS:
        cell = m["results"][f"1500/true/{t}"]
        assert abs(cell["ips"]["bias"]["mean"]) < 0.1 * m["truth"][t]                   # unbiased with exact propensities
    assert set(m["order_correct"]["1500/true"]) == set(er.ESTS)
