"""The recommender pipeline: abstention, conformal set, knowledge flags, season/rotation, risk-adjusted ranking and the list of unused factors."""
import numpy as np

from cropdss.knowledge import Envelope, KnowledgeBase
from cropdss.recommend import FACTORS, FieldDescription, Recommender

CROPS = ["rice", "wheat", "chickpea"]
FEATS = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def _proba(x):
    t = x[0, 3]
    p = np.array([0.5 if t > 25 else 0.1, 0.1 if t > 25 else 0.5, 0.4])
    return (p / p.sum())[None, :]


def _field(t=30.0, **kw):
    return FieldDescription(features={"N": 80, "P": 40, "K": 40, "temperature": t, "humidity": 70, "ph": 6.5, "rainfall": 200}, **kw)


def test_abstains_when_a_model_input_is_missing():
    f = FieldDescription(features={"N": 80, "P": 40})
    r = Recommender(CROPS, FEATS, _proba).recommend(f)
    assert r.abstained and "missing" in r.abstain_reason and r.advice == []


def test_conformal_set_and_probability_ranking():
    r = Recommender(CROPS, FEATS, _proba, conformal_q=0.7).recommend(_field())
    assert r.advice[0].crop == "rice" and r.advice[0].in_conformal_set
    assert set(r.conformal_set) == {"rice", "wheat", "chickpea"} or "rice" in r.conformal_set


def test_large_conformal_set_triggers_abstention():
    r = Recommender(CROPS, FEATS, _proba, conformal_q=1.0, max_set_size=2).recommend(_field())
    assert r.abstained and any("no confident recommendation" in c for c in r.caveats)


def test_knowledge_flags_and_demotes():
    kb = KnowledgeBase([Envelope("rice", "temperature", 20, 22, 28, 32, "test")], CROPS, FEATS)
    flag = Recommender(CROPS, FEATS, _proba, knowledge=kb).recommend(_field(t=40.0))
    assert next(a for a in flag.advice if a.crop == "rice").knowledge_violations == 1
    dem = Recommender(CROPS, FEATS, _proba, knowledge=kb, knowledge_mode="demote").recommend(_field(t=40.0), top=3)
    assert dem.advice[-1].crop == "rice"


def test_season_table_marks_crops_out_of_season():
    r = Recommender(CROPS, FEATS, _proba, crop_seasons={"rice": {"kharif"}, "wheat": {"rabi"}, "chickpea": {"rabi"}}).recommend(_field(season="rabi"), top=3)
    assert next(a for a in r.advice if a.crop == "rice").season_ok is False
    assert r.advice[-1].crop == "rice"


def test_rotation_multiplier_after_a_legume_and_same_family():
    rec = Recommender(CROPS, FEATS, _proba, crop_family={"rice": "cereal", "wheat": "cereal", "chickpea": "legume"}, legumes={"chickpea"})
    after = rec.recommend(_field(previous_crop="chickpea"))
    assert next(a for a in after.advice if a.crop == "wheat").rotation_multiplier > 1.0
    same = rec.recommend(_field(previous_crop="wheat"))
    assert next(a for a in same.advice if a.crop == "wheat").rotation_multiplier < 1.0


def test_risk_aversion_changes_the_ranking_when_economics_are_supplied():
    rng = np.random.default_rng(0)
    econ = {"rice": rng.normal(100, 80, 500), "wheat": rng.normal(80, 5, 500), "chickpea": rng.normal(60, 5, 500)}
    neutral = Recommender(CROPS, FEATS, _proba, economics=econ).recommend(_field(risk_aversion=0.0), top=1).advice[0].crop
    averse = Recommender(CROPS, FEATS, _proba, economics=econ).recommend(_field(risk_aversion=1.0), top=1).advice[0].crop
    assert neutral == "rice" and averse == "wheat"


def test_missing_inputs_lists_every_unused_factor_and_never_claims_more_than_used():
    r = Recommender(CROPS, FEATS, _proba).recommend(_field())
    assert set(r.missing_inputs) | set(r.factors_used) == set(FACTORS) and not set(r.missing_inputs) & set(r.factors_used)
    assert "irrigation / water availability" in r.missing_inputs and "output price / MSP" in r.missing_inputs
    assert "soil pH" in r.factors_used
