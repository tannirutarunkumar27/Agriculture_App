import math

import numpy as np
import pandas as pd
import pytest

from cropdss import dp, real_apy
from cropdss import exp_federated_national as efn
from cropdss import federated as fl


def _numeric_rdp(sigma, q, alpha, forward=True):
    x = np.linspace(-30, 40, 1_400_001)
    n0 = np.exp(-x ** 2 / (2 * sigma ** 2)) / (sigma * math.sqrt(2 * math.pi))
    ratio = (1 - q) + q * np.exp((2 * x - 1) / (2 * sigma ** 2))                    # mixture density / N(0, sigma^2) density
    integrand = n0 * ratio ** alpha if forward else n0 * ratio ** (1 - alpha)       # int P^a Q^(1-a) for (mix||N0) / (N0||mix)
    return math.log(np.trapezoid(integrand, x)) / (alpha - 1)


@pytest.mark.parametrize("sigma,q,alpha", [(1.0, 0.1, 2), (1.5, 0.2, 5), (2.0, 0.05, 8)])
def test_subsampled_rdp_matches_numerical_renyi_divergence(sigma, q, alpha):
    r = dp.rdp_subsampled_gaussian(sigma, q, alpha)
    assert r == pytest.approx(_numeric_rdp(sigma, q, alpha, True), rel=1e-4)          # exact for the (mixture || N(0)) direction
    assert r >= _numeric_rdp(sigma, q, alpha, False) - 1e-9                           # and an upper bound for the reverse direction


def test_subsampling_limits_and_amplification():
    assert dp.rdp_subsampled_gaussian(1.3, 1.0, 6) == pytest.approx(6 / (2 * 1.3 ** 2))
    a = [dp.rdp_subsampled_gaussian(1.0, q, 8) for q in (0.01, 0.1, 0.5, 1.0)]
    assert a == sorted(a) and a[0] < 0.01 * a[-1]
    assert dp.epsilon_subsampled(1.0, 0.1, 50, 1e-5) < dp.epsilon(1.0, 50, 1e-5)         # sampling amplifies privacy
    s = dp.sigma_for_epsilon_subsampled(4.0, 0.1, 60, 1e-5)
    assert dp.epsilon_subsampled(s, 0.1, 60, 1e-5) <= 4.0 and dp.epsilon_subsampled(s * 0.95, 0.1, 60, 1e-5) > 4.0
    with pytest.raises(ValueError):
        dp.rdp_subsampled_gaussian(1.0, 0.1, 1)


def test_sampled_dp_fedavg_noise_free_with_full_sampling_matches_clipped_fedavg_direction():
    rng = np.random.default_rng(0)
    w_true = rng.normal(size=5)
    cl = []
    for _ in range(40):
        X = fl.add_intercept(rng.normal(size=(30, 4)))
        cl.append((X, X @ w_true + 0.05 * rng.normal(size=30)))
    w = dp.dp_fedavg_sampled(cl, 40, 2, 0.1, 0.0, 16, clip=50.0, sigma=0.0, q=0.5, seed=1)
    assert np.linalg.norm(w - w_true) < 0.15
    wn = dp.dp_fedavg_sampled(cl, 40, 2, 0.1, 0.0, 16, clip=50.0, sigma=5.0, q=0.5, seed=1)
    assert np.linalg.norm(wn - w_true) > np.linalg.norm(w - w_true)


def test_fedavg_client_frac_default_unchanged_and_sampled_runs():
    rng = np.random.default_rng(1)
    cl = []
    for _ in range(10):
        X = fl.add_intercept(rng.normal(size=(20, 3)))
        cl.append((X, X @ np.array([1.0, -1.0, 0.5, 0.2]) + 0.1 * rng.normal(size=20)))
    a = fl.fedavg(cl, 5, 1, 0.1, 0.0, 8, seed=3)
    assert np.allclose(a, fl.fedavg(cl, 5, 1, 0.1, 0.0, 8, seed=3, client_frac=1.0))
    assert fl.fedavg(cl, 5, 1, 0.1, 0.0, 8, seed=3, client_frac=0.3).shape == a.shape


def _national_csv(tmp_path):
    rng = np.random.default_rng(0)
    rows = []
    for st, state in enumerate(["A", "B", "Manipur"]):
        for dn in range(6):
            for crop in ("Rice", "Maize", "Wheat"):
                base = rng.uniform(1, 3)
                for yr in range(2006, 2020):
                    area = rng.uniform(100, 1000)
                    y = base * np.exp(0.1 * rng.normal())
                    rows.append({"id": len(rows), "year": f"{yr}-{yr + 1}", "state_name": state, "state_code": st, "district_name": f"d{dn}", "district_code": dn,
                                 "crop_name": crop, "crop_code": 1, "crop_type": "x", "season": "Kharif", "area": area, "area_unit": "Hectare",
                                 "production": area * y, "production_unit": "Tonnes", "yield": y, "yield_unit": "Tonnes/Hectare"})
    p = tmp_path / "nat.csv"
    pd.DataFrame(rows).to_csv(p, index=False)
    return p


def test_load_panel_national_makes_unique_district_ids(tmp_path):
    df = real_apy.load_panel(_national_csv(tmp_path), None)
    assert {"state"} <= set(df.columns) and df["district"].str.contains(r"\|").all() and df["district"].nunique() == 18
    assert real_apy.load_panel(_national_csv(tmp_path), "Manipur")["district"].nunique() == 6      # state path unchanged


def test_national_experiment_structure(tmp_path):
    m = efn.run(_national_csv(tmp_path), n_repeats=1, rounds=3, min_crop_rows=10, min_client_rows=10, min_test_rows=2, epsilons=(4.0,), client_frac=0.5)
    r = m["results"]
    assert {"persistence", "central", "local", "fedavg_all_clients", "fedavg_sampled_0.5", "fedavg_personalised", "dp_fedavg_sampled_eps4"} <= set(r["national_temporal"])
    assert {"persistence", "target_local_ridge", "others_central", "others_fedavg", "all_data_central", "others_fedavg_finetuned_on_target"} <= set(r["transfer"])
    assert r["national_temporal"]["dp_fedavg_sampled_eps4"]["sigma"]["mean"] < r["national_temporal"]["dp_fedavg_sampled_eps4"]["sigma_without_sampling"]["mean"]
    assert m["protocol"]["transfer"]["target_state"] == "Manipur"


def test_accountant_is_a_valid_upper_bound_of_google_dp_accounting():
    dpa = pytest.importorskip("dp_accounting")
    for sigma, q, rounds in [(1.0, 0.1, 60), (1.4, 0.1, 60), (4.1, 0.1, 60), (2.0, 0.01, 1000)]:
        acc = dpa.rdp.RdpAccountant()
        acc.compose(dpa.PoissonSampledDpEvent(q, dpa.GaussianDpEvent(sigma)), rounds)
        lib = acc.get_epsilon(1e-5)                                  # fractional + integer orders, tight conversion
        classical = dp.epsilon_subsampled(sigma, q, rounds, 1e-5)
        tight = dp.epsilon_subsampled(sigma, q, rounds, 1e-5, tight=True)
        assert classical >= tight >= lib * (1 - 1e-6)                # never below the reference: our epsilons are conservative
        assert tight <= lib * 1.2                                    # and within 20 % of it (integer orders only)
