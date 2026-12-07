import json
import re
from pathlib import Path

import pytest

from app.server.crops import APP_CROPS
from cropdss.advisor import FACTOR_IDS

LOC = Path(__file__).resolve().parent.parent / "app" / "web" / "locales"
LANGS = ["en", "hi", "te", "ta", "kn", "ml", "bn", "mr", "gu", "pa", "or", "as"]
REASONS = ["temperature_low", "temperature_high", "ph_low", "ph_high", "rainfall_low", "rainfall_high", "season_off",
           "texture_off", "texture_marginal", "drainage_off", "drainage_marginal", "salinity_off", "salinity_marginal"]
NOTES = ["rainfall_low_irrigated_ok", "after_legume", "same_family"]
NOTICES = ["not_validated", "many_fit", "none_fit"]


def load(lang):
    return json.loads((LOC / f"{lang}.json").read_text(encoding="utf-8"))


EN = load("en")


def test_all_languages_present_and_no_stray_files():
    assert sorted(p.stem for p in LOC.glob("*.json")) == sorted(LANGS)


def test_english_covers_every_code_the_engine_and_api_can_return():
    ui = EN["ui"]
    for c in REASONS:
        assert f"reason_{c}" in ui
    for c in NOTES:
        assert f"note_{c}" in ui
    for c in NOTICES:
        assert f"notice_{c}" in ui
    assert set(EN["crops"]) == set(APP_CROPS)
    assert set(EN["factors"]) == set(FACTOR_IDS)


@pytest.mark.parametrize("lang", LANGS)
def test_same_keys_nonempty_and_same_placeholders(lang):
    d = load(lang)
    for sec in ("ui", "crops", "factors"):
        assert set(d[sec]) == set(EN[sec]), f"{lang}/{sec}: key mismatch {set(d[sec]) ^ set(EN[sec])}"
        for k, v in d[sec].items():
            assert isinstance(v, str) and v.strip(), f"{lang}/{sec}/{k} empty"
            assert sorted(re.findall(r"\{\w+\}", v)) == sorted(re.findall(r"\{\w+\}", EN[sec][k])), f"{lang}/{sec}/{k}: placeholders differ"
    assert d["_bcp47"].endswith("-IN") and d["_name"].strip()


@pytest.mark.parametrize("lang", [x for x in LANGS if x != "en"])
def test_drafts_are_labelled_and_actually_translated(lang):
    d = load(lang)
    assert d["_status"] == "machine-draft"                      # flip to 'reviewed:<name>' only after a native speaker signs off (README)
    same = [k for k, v in d["ui"].items() if v == EN["ui"][k]]
    assert len(same) <= 1, f"{lang}: untranslated strings {same}"


def test_the_not_validated_notice_is_not_dropped_or_softened_to_empty():
    for lang in LANGS:
        n = load(lang)["ui"]["notice_not_validated"]
        assert "KVK" in n                                       # the pointer to a human extension service must survive translation
