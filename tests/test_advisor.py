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


# ---------------------------------------------------------------------------------------------------------------------------------------- soil texture, drainage, salinity
SOIL = {"rice": {"texture": (["medium", "heavy"], ["light", "medium", "heavy"]), "drainage": (["poor"], ["poor", "good"]), "salinity": (["low"], ["low", "medium"])},
        "wheat": {"texture": (["medium"], ["medium", "heavy"]), "drainage": (["good"], ["good", "excessive"]), "salinity": (["low"], ["low", "medium", "high"])}}      # gram: no soil rules


def soil_adv():
    return adv(soil_rules=SOIL)


def test_soil_class_inside_optimal_tolerated_or_outside_gives_good_marginal_unfit():
    base = {"temperature": 22.0, "ph": 6.5}
    t = lambda **soil: tiers(soil_adv().advise(base, soil=soil))  # noqa: E731
    assert t(texture="medium")["wheat"] == "good"
    assert t(texture="heavy")["wheat"] == "marginal"                           # tolerated, not optimal
    assert t(texture="light")["wheat"] == "unfit"                              # outside the tolerated classes
    assert t(drainage="poor")["wheat"] == "unfit" and t(drainage="poor")["rice"] == "good"
    assert t(salinity="high")["wheat"] == "marginal" and t(salinity="high")["rice"] == "unfit"


def test_soil_reasons_carry_the_value_and_the_best_classes():
    res = soil_adv().advise({"temperature": 22.0, "ph": 6.5}, soil={"texture": "light", "salinity": "medium"})
    wheat = next(a for a in res.advice if a.crop == "wheat")
    r = next(r for r in wheat.reasons if r.code == "texture_off")
    assert r.value == "light" and r.classes == ("medium",) and r.feature == "texture"
    rice = next(a for a in res.advice if a.crop == "rice")
    assert any(r.code == "salinity_marginal" and r.value == "medium" for r in rice.reasons)


def test_a_crop_without_a_soil_rule_is_never_penalised_for_soil():
    res = soil_adv().advise({"temperature": 22.0, "ph": 6.5}, soil={"texture": "light", "drainage": "poor", "salinity": "high"})
    gram = next(a for a in res.advice if a.crop == "gram")
    assert not any(r.feature in ("texture", "drainage", "salinity") for r in gram.reasons)


def test_soil_answers_count_as_informative_inputs_and_as_a_used_factor():
    only_soil = soil_adv().advise({}, soil={"texture": "medium", "drainage": "good"})
    assert not only_soil.abstained and "soil_texture_organic_carbon_salinity" in only_soil.factors_used
    one = soil_adv().advise({"ph": 6.5}, soil={"texture": "medium"})
    assert not one.abstained                                                   # one numeric answer plus one soil answer are two informative inputs
    assert soil_adv().advise({"ph": 6.5}).abstained
    assert "soil_texture_organic_carbon_salinity" in soil_adv().advise({"ph": 6.5, "temperature": 20}).factors_missing


def test_without_a_soil_table_soil_answers_are_ignored_and_not_counted():
    res = adv().advise({"ph": 6.5}, soil={"texture": "medium"})
    assert res.abstained                                                       # the answer could not be used, so it is not counted
    res2 = adv().advise({"ph": 6.5, "temperature": 20}, soil={"texture": "medium"})
    assert "soil_texture_organic_carbon_salinity" not in res2.factors_used


def test_bad_soil_input_and_bad_rules_are_rejected():
    with pytest.raises(ValueError):
        soil_adv().advise({"ph": 6.5, "temperature": 20}, soil={"texture": "rocky"})
    with pytest.raises(ValueError):
        soil_adv().advise({"ph": 6.5, "temperature": 20}, soil={"colour": "red"})
    with pytest.raises(ValueError):
        Advisor(kb(), soil_rules={"rice": {"texture": (["heavy"], ["light"])}})       # optimal not inside tolerated
    with pytest.raises(ValueError):
        Advisor(kb(), soil_rules={"rice": {"texture": (["sandy"], ["sandy"])}})        # unknown class


def test_nutrient_classes_are_status_only_and_never_change_tiers():
    from cropdss.advisor import NUTRIENT_LIMITS, nutrient_class
    for k, (lo, hi) in NUTRIENT_LIMITS.items():
        assert nutrient_class(k, lo - 0.01) == "low" and nutrient_class(k, lo) == "medium" and nutrient_class(k, hi) == "medium" and nutrient_class(k, hi + 0.01) == "high"
    base = adv().advise({"temperature": 30.0, "ph": 6.5, "rainfall": 1600.0})
    withn = adv().advise({"temperature": 30.0, "ph": 6.5, "rainfall": 1600.0}, nutrients={"n": 100.0, "p": 5.0, "k": 400.0})
    assert tiers(base) == tiers(withn) and [a.score for a in base.advice] == [a.score for a in withn.advice]
    assert withn.nutrients == {"n": {"value": 100.0, "class": "low"}, "p": {"value": 5.0, "class": "low"}, "k": {"value": 400.0, "class": "high"}}
    assert "soil_n_p_k" in withn.factors_used and "soil_n_p_k" not in base.factors_used


def test_partial_nutrients_reported_but_factor_not_counted_and_not_enough_to_answer():
    res = adv().advise({"temperature": 30.0, "ph": 6.5}, nutrients={"n": 300.0})
    assert res.nutrients["n"]["class"] == "medium" and "soil_n_p_k" not in res.factors_used
    only = adv().advise({}, nutrients={"n": 300.0, "p": 12.0, "k": 150.0})
    assert only.abstained and only.nutrients and only.abstain_reason == "insufficient_info"      # nutrients alone are not a basis for suitability


@pytest.mark.parametrize("bad", [{"n": -1.0}, {"p": float("nan")}, {"k": 1e6}, {"x": 5.0}, {"n": "high"}])
def test_bad_nutrients_rejected(bad):
    with pytest.raises(ValueError):
        adv().advise({"temperature": 30.0, "ph": 6.5}, nutrients=bad)
