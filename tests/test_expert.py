"""Arithmetic checks for the expert-review module. Ratings here are CONSTRUCTED to test the formulas; they are not expert opinions."""
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import cohen_kappa_score

from cropdss import expert as ex

NAN = np.nan


def test_krippendorff_matches_published_worked_example():
    # Krippendorff (2011), 4 observers x 12 units, values 1-5, missing = NaN: nominal 0.743, interval 0.849, ordinal 0.815 (the values quoted for this example in the literature)
    d = np.array([[1, 2, 3, 3, 2, 1, 4, 1, 2, NAN, NAN, NAN], [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, NAN, 3],
                  [NAN, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, NAN], [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, NAN]]) - 1
    assert ex.krippendorff_alpha(d, "nominal", 5) == pytest.approx(0.743, abs=5e-4)
    assert ex.krippendorff_alpha(d, "interval", 5) == pytest.approx(0.849, abs=5e-4)
    assert ex.krippendorff_alpha(d, "ordinal", 5) == pytest.approx(0.815, abs=5e-4)


def test_alpha_perfect_and_degenerate():
    perfect = np.array([[0, 1, 2, 1, 0, 2], [0, 1, 2, 1, 0, 2]], float)
    assert ex.krippendorff_alpha(perfect, "ordinal", 3) == pytest.approx(1.0)
    assert np.isnan(ex.krippendorff_alpha(np.ones((3, 5)), "ordinal", 3))      # one level only: expected disagreement is zero


def test_weighted_kappa_matches_sklearn():
    rng = np.random.default_rng(1)
    a, b = rng.integers(0, 3, 200), rng.integers(0, 3, 200)
    b[:120] = a[:120]
    for w, sk in (("quadratic", "quadratic"), ("linear", "linear")):
        assert ex.weighted_kappa(a, b, 3, w) == pytest.approx(cohen_kappa_score(a, b, weights=sk))


def test_wilson_and_sample_size():
    lo, hi = ex.wilson(5, 50)
    assert 0.04 < lo < 0.10 < hi < 0.22
    assert ex.n_for_proportion(0.5, 0.1) == 97                                  # 1.96^2 * .25 / .01 = 96.04 -> 97


def _fixture(n_scen=40, seed=0):
    rng = np.random.default_rng(seed)
    scen = pd.DataFrame({"scenario_id": [f"s{i}" for i in range(n_scen)], "ph": rng.uniform(4.5, 8.5, n_scen), "season": rng.choice(["kharif", "rabi"], n_scen)})
    crops = ["rice", "wheat", "maize"]
    tiers = pd.DataFrame([{"scenario_id": s, "crop": c, "advisor_tier": rng.choice(ex.LABELS)} for s in scen["scenario_id"] for c in crops])
    return scen, tiers


def test_package_is_blind_and_repeats_are_repeats():
    scen, tiers = _fixture()
    sheets, key = ex.make_review_package(scen, tiers, n_raters=3, per_tier=15, repeat_frac=0.2, seed=3)
    assert set(sheets) == {"rater_1", "rater_2", "rater_3"}
    for sh in sheets.values():
        assert "advisor_tier" not in sh.columns and (sh["rating"] == "").all()
        assert set(sh["item_id"]) == set(key["item_id"])
    orders = [tuple(sh["item_id"]) for sh in sheets.values()]
    assert len(set(orders)) == 3                                                # each rater sees a different order
    rep = key[key["repeat_of"] != ""]
    assert len(rep) == round(0.2 * (len(key) - len(rep)))
    base = key.set_index("item_id")
    for r in rep.itertuples():
        assert base.loc[r.repeat_of, "crop"] == r.crop and base.loc[r.repeat_of, "scenario_id"] == r.scenario_id
    per_tier = key[key["repeat_of"] == ""].groupby("advisor_tier").size()
    assert per_tier.max() <= 15


def _fill(sheets, key, agree_p, seed=0):
    """Constructed experts: each copies the advisor's tier with probability agree_p, else gives a random label."""
    rng = np.random.default_rng(seed)
    tier = key.set_index("item_id")["advisor_tier"]
    out = {}
    for r, sh in sheets.items():
        sh = sh.copy()
        sh["rating"] = [tier[i] if rng.random() < agree_p else rng.choice(ex.LABELS) for i in sh["item_id"]]
        out[r] = sh
    return out


def test_analysis_separates_agreeing_from_random_experts():
    scen, tiers = _fixture(60)
    sheets, key = ex.make_review_package(scen, tiers, n_raters=3, per_tier=40, repeat_frac=0.1, seed=1)
    good = ex.analyse(key, ex.read_ratings(_fill(sheets, key, 0.95, 1)), n_boot=300)
    rand = ex.analyse(key, ex.read_ratings(_fill(sheets, key, 0.0, 2)), n_boot=300)
    assert good["advisor_vs_consensus"]["kappa_w"]["estimate"] > 0.7 > 0.3 > rand["advisor_vs_consensus"]["kappa_w"]["estimate"]
    assert good["advisor_vs_consensus"]["exact"]["estimate"] > rand["advisor_vs_consensus"]["exact"]["estimate"]
    assert good["krippendorff_alpha_ordinal"] > rand["krippendorff_alpha_ordinal"]
    lo, hi = good["advisor_vs_consensus"]["kappa_w"]["ci95"]
    assert lo <= good["advisor_vs_consensus"]["kappa_w"]["estimate"] <= hi
    assert np.array(good["confusion_rows_advisor_cols_consensus"]["counts"]).sum() == good["advisor_vs_consensus"]["n_items"]


def test_harmful_error_is_advisor_good_and_experts_unfit():
    scen, tiers = _fixture(30)
    sheets, key = ex.make_review_package(scen, tiers, n_raters=2, per_tier=30, repeat_frac=0.0, seed=5)
    filled = {}
    tier = key.set_index("item_id")["advisor_tier"]
    for r, sh in sheets.items():
        sh = sh.copy()
        sh["rating"] = ["unfit" if tier[i] == "good" else tier[i] for i in sh["item_id"]]    # experts reject every 'good' call
        filled[r] = sh
    res = ex.analyse(key, ex.read_ratings(filled), n_boot=200)
    n_good = int((key["advisor_tier"] == "good").sum())
    assert res["advisor_vs_consensus"]["harmful"]["estimate"] == pytest.approx(n_good / len(key))
    assert res["advisor_vs_consensus"]["conservative"]["estimate"] == 0.0


def test_unsure_and_bad_labels():
    scen, tiers = _fixture(10)
    sheets, key = ex.make_review_package(scen, tiers, n_raters=2, per_tier=10, repeat_frac=0.0)
    sh = sheets["rater_1"].copy()
    sh["rating"] = "Maybe"
    with pytest.raises(ValueError):
        ex.read_ratings({"rater_1": sh})
    sh["rating"] = "UNSURE"
    assert (ex.read_ratings({"rater_1": sh})["rating"] == "unsure").all()
    with pytest.raises(ValueError):
        ex.make_review_package(scen, tiers, n_raters=1)


def test_advisor_tiers_passes_soil_separately_and_drops_abstentions():
    from types import SimpleNamespace as NS
    seen = []

    class Stub:
        def advise(self, numeric, season=None, irrigation=None, previous_crop=None, soil=None):
            seen.append((dict(numeric), season, soil))
            if not numeric:
                return NS(abstained=True, advice=[])
            return NS(abstained=False, advice=[NS(crop="rice", tier="good"), NS(crop="wheat", tier="unfit")])

    sc = pd.DataFrame({"scenario_id": ["a", "b"], "ph": [6.5, np.nan], "season": ["kharif", None], "texture": ["heavy", None]})
    out = ex.advisor_tiers(Stub(), sc, crops=["rice"])
    assert out.to_dict("records") == [{"scenario_id": "a", "crop": "rice", "advisor_tier": "good"}]
    assert out.attrs["abstained"] == ["b"]
    assert seen[0] == ({"ph": 6.5}, "kharif", {"texture": "heavy"}) and seen[1][2] is None


def test_acceptance_readout_and_sensitivities():
    scen, tiers = _fixture(60)
    sheets, key = ex.make_review_package(scen, tiers, n_raters=3, per_tier=40, repeat_frac=0.1, seed=1)
    good = ex.analyse(key, ex.read_ratings(_fill(sheets, key, 0.95, 1)), n_boot=200)
    rand = ex.analyse(key, ex.read_ratings(_fill(sheets, key, 0.0, 2)), n_boot=200)
    assert len(good["leave_one_expert_out"]) == 3 and all(v is not None for v in good["leave_one_expert_out"].values())
    assert good["acceptance"]["checks"]["enough_experts"] and good["acceptance"]["informative"]
    assert not rand["acceptance"]["informative"] and "not informative" in rand["acceptance"]["verdict"]     # random experts cannot define a reference
    two = ex.analyse(key, ex.read_ratings({k: v for k, v in list(_fill(sheets, key, 0.95, 1).items())[:2]}), n_boot=100)
    assert not two["acceptance"]["checks"]["enough_experts"] and not two["acceptance"]["informative"]        # fewer experts than the criteria need
    assert ex.DEFAULT_CRITERIA["alpha_min"] == 0.667
