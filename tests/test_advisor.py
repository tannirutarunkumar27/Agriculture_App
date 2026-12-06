import pytest

from cropdss.advisor import FACTOR_IDS, Advisor, factor_id
from cropdss.knowledge import Envelope, KnowledgeBase
from cropdss.recommend import FACTORS

FEATURES = ["temperature", "ph", "rainfall"]


def kb():
    src = "test"
    envs = [Envelope("rice", "temperature", 16, 25, 35, 38, src), Envelope("rice", "ph", 4, 5, 8, 9, src), Envelope("rice", "rainfall", 1000, 1500, 2000, 4000, src),
            Envelope("wheat", "temperature", 5, 15, 22, 30, src), Envelope("wheat", "ph", 5, 6, 7.5, 8.5, src), Envelope("wheat", "rainfall", 300, 500, 900, 1500, src),
            Envelope("gram", "temperature", 7, 15, 29, 35, src)]                # gram has no ph / rainfall rule
    return KnowledgeBase(envs, ["rice", "wheat", "gram"], FEATURES)


def adv(**kw):
    return Advisor(kb(), crop_seasons={"rice": ["kharif"], "wheat": ["rabi"], "gram": ["rabi"]}, crop_family={"rice": "cereal", "wheat": "cereal", "gram": "legume"}, legumes=["gram"], **kw)


def tiers(res):
    return {a.crop: a.tier for a in res.advice}


def test_tiers_and_reason_codes_with_numbers():
    res = adv().advise({"temperature": 30.0, "ph": 6.5, "rainfall": 1600.0})
    t = tiers(res)
    assert t["rice"] == "good" and t["wheat"] == "unfit"
    wheat = next(a for a in res.advice if a.crop == "wheat")
    codes = {r.code for r in wheat.reasons}
    assert "temperature_high" in codes and "rainfall_high" in codes
    r = next(r for r in wheat.reasons if r.code == "temperature_high")
    assert r.given == (30.0, 30.0) and r.optimum == (15.0, 22.0) and r.tolerance == (5.0, 30.0)
    assert res.validated is False and "not_validated" in res.notices


def test_unsupplied_features_are_never_penalised():
    res = adv().advise({"temperature": 28.0, "ph": 6.5})                       # no rainfall given
    assert tiers(res)["rice"] == "good"
    assert "rainfall" in res.factors_missing and "temperature" in res.factors_used and "soil_ph" in res.factors_used
    # gram has no ph rule: judged on temperature alone, which is inside the optimum
    assert tiers(res)["gram"] == "good"


def test_abstains_when_too_few_inputs():
    res = adv().advise({"temperature": 28.0})
    assert res.abstained and res.abstain_reason == "insufficient_info" and res.advice == []
    assert res.factors_used == ["temperature"] and "soil_ph" in res.factors_missing


def test_interval_input_is_conservative():
    a = adv()
    inside = tiers(a.advise({"temperature": (26.0, 30.0), "ph": 6.5}))
    straddle = tiers(a.advise({"temperature": (14.0, 20.0), "ph": 6.5}))        # rice tolerance starts at 16, optimum at 25
    outside = tiers(a.advise({"temperature": (-5.0, 3.0), "ph": 6.5}))
    assert inside["rice"] == "good"
    assert straddle["rice"] == "marginal"                                       # not unfit: part of the interval is tolerated
    assert outside["rice"] == "unfit"
    assert straddle["wheat"] == "good"                                           # wheat optimum is 15-22


def test_irrigated_land_ignores_rain_shortfall_but_not_excess():
    a = adv()
    rainfed = tiers(a.advise({"ph": 6.5, "rainfall": 400.0}, irrigation="rainfed"))
    irrigated = a.advise({"ph": 6.5, "rainfall": 400.0}, irrigation="irrigated")
    assert rainfed["rice"] == "unfit"
    assert tiers(irrigated)["rice"] == "good"
    assert any(n.code == "rainfall_low_irrigated_ok" for n in next(x for x in irrigated.advice if x.crop == "rice").notes)
    wet = tiers(a.advise({"ph": 6.5, "rainfall": 3000.0}, irrigation="irrigated"))
    assert wet["wheat"] == "unfit"                                              # excess rain is not fixed by irrigation


def test_season_only_lowers_good_to_marginal_and_rotation_is_a_note():
    a = adv()
    res = a.advise({"temperature": 28.0, "ph": 6.5}, season="rabi", previous_crop="gram")
    rice = next(x for x in res.advice if x.crop == "rice")
    assert rice.tier == "marginal" and any(r.code == "season_off" for r in rice.reasons)
    assert any(n.code == "after_legume" for n in rice.notes)
    wheat_after_rice = next(x for x in a.advise({"temperature": 18.0, "ph": 6.5}, previous_crop="rice").advice if x.crop == "wheat")
    assert any(n.code == "same_family" for n in wheat_after_rice.notes) and wheat_after_rice.tier == "good"


def test_ordering_and_factor_ids_cover_all_factors():
    res = adv().advise({"temperature": 20.0, "ph": 6.5})
    order = [a.tier for a in res.advice]
    assert order == sorted(order, key=("good", "marginal", "unfit").index)
    assert set(res.factors_used) | set(res.factors_missing) == set(FACTOR_IDS)
    assert set(res.factors_used).isdisjoint(res.factors_missing)
    assert len(FACTOR_IDS) == len(FACTORS) and factor_id("soil pH") == "soil_ph"


def test_bad_inputs_are_rejected_not_guessed():
    with pytest.raises(ValueError):
        adv().advise({"temperature": 20.0, "ph": 6.5}, irrigation="flood")
    with pytest.raises(ValueError):
        adv().advise({"temperature": 20.0, "salinity": 3.0})
    with pytest.raises(ValueError):
        adv().advise({"temperature": (30.0, 10.0), "ph": 6.5})
