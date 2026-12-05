import numpy as np
import pandas as pd

from cropdss import exp_second_benchmark as sb


def _toy(tmp_path, n_sites=4, per=40, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for s in range(n_sites):
        w = {f"W{j}": 10.0 * s + j for j in range(3)}                  # site-constant weather
        for i in range(per):
            crop = "A" if (i + s) % 3 else "B"
            rows.append({"Soilcolor": "red" if crop == "A" else "black", "Ph": 5 + (crop == "A") + 0.1 * rng.normal(), "K": rng.normal(), "P": rng.normal(),
                         "N": rng.normal(), "Zn": rng.normal(), "S": rng.normal(), **w, "label": crop})
    p = tmp_path / "toy.csv"
    pd.DataFrame(rows).to_csv(p, index=False)
    return p


def test_site_identified_from_weather_vector(tmp_path):
    df, site, weather, colours = sb.load(_toy(tmp_path))
    assert len(set(site)) == 4 and weather == ["W0", "W1", "W2"] and colours == ["black", "red"]


def test_design_groups(tmp_path):
    df, site, weather, colours = sb.load(_toy(tmp_path))
    assert sb.design(df, weather, colours, "soil").shape[1] == 6
    assert sb.design(df, weather, colours, "weather").shape[1] == 3
    assert sb.design(df, weather, colours, "all").shape[1] == 6 + 3 + 2


def test_run_small_toy_has_expected_structure_and_signal(tmp_path):
    r = sb.run(_toy(tmp_path), n_repeats=1, n_trees=20, n_perm=3, models=("rf",))
    assert r["structure"]["sites"] == 4 and r["structure"]["weather_vectors_equal_site_id"]
    res = r["results"]["random_5fold"]
    assert res["rf:soil_colour"]["accuracy"]["mean"] > 0.9                # soil colour/pH reveal the crop in the toy
    assert res["site_majority"]["accuracy"]["mean"] < 0.9
    assert r["within_site_permutation_null"]["real"]["accuracy"] > r["within_site_permutation_null"]["null_mean"]["accuracy"]
    assert "leave_site_out" in r["results"]


def test_site_majority_predicts_train_majority_per_site():
    ytr = np.array([0, 0, 1, 1, 1, 0])
    str_ = np.array([0, 0, 0, 1, 1, 1])
    assert list(sb._site_majority(ytr, str_, np.array([0, 1, 2]), 2)) == [0, 1, 0]   # unseen site 2 -> global majority (tie -> class 0)
