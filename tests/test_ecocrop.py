"""EcoCrop adapter: unique-row selection, numeric coercion, provenance, missing parameters. No network, no pyreadr."""
import pandas as pd
import pytest

from cropdss import ecocrop as ec


def table():
    rows = [
        ("Rice, paddy (Indica)", "Oryza sativa L. s. indica", "16", "25", "35", "38", 3.5, 5.0, 8.0, 9.0),
        ("Rice upland (Indica)", "Oryza sativa L. s. indica", "15", "24", "34", "37", 4.0, 5.0, 7.0, 8.0),
        ("Maize", "Zea mays L. s. mays", "10", "18", "33", "47", 4.5, 5.0, 7.0, 8.5),
        ("Lentil", "Lens culinaris Medikus", "5", "15", "29", "32", float("nan"), float("nan"), float("nan"), float("nan")),
        ("Apple", "Malus sylvestris Mill.", "6", "10", "30", "35", 4.5, 6.2, 7.0, 8.2),
        ("Apple", "Malus sylvestris Mill. x", "5", "9", "25", "30", 5.0, 6.0, 7.0, 8.0),
    ]
    return pd.DataFrame(rows, columns=["NAME", "SCIENTNAME", "TMIN", "TOPMN", "TOPMX", "TMAX", "PHMIN", "PHOPMN", "PHOPMX", "PHMAX"])


def test_select_row_disambiguates_by_exact_name_and_fails_when_not_unique():
    df = table()
    assert ec.select_row(df, "rice") == 0                                    # paddy, not upland
    with pytest.raises(ValueError, match="found 2"):
        ec.select_row(df, "apple")                                           # prefix matches two rows -> must be pinned
    with pytest.raises(ValueError, match="found 0"):
        ec.select_row(df.drop(index=2), "maize")


def test_build_knowledge_base_converts_strings_and_records_provenance():
    df = table().iloc[[0, 2, 3]].reset_index(drop=True)                      # rice(0) maize(1) lentil(2)
    kb = ec.build_knowledge_base(df, ["rice", "maize", "lentil", "wheat"], ["temperature", "ph", "rainfall"])
    e = kb.env[("rice", "temperature")]
    assert (e.vmin, e.opt_lo, e.opt_hi, e.vmax) == (16.0, 25.0, 35.0, 38.0)
    assert "row 0" in e.source and "Oryza sativa" in e.source and e.licence.startswith("UNRESOLVED")
    assert not kb.has("rice", "rainfall") and not kb.has("wheat", "ph")      # rainfall never used; unmapped crop -> no rule


def test_missing_parameters_produce_no_envelope_not_an_imputed_one():
    df = table().iloc[[0, 2, 3]].reset_index(drop=True)
    kb = ec.build_knowledge_base(df, ["lentil"], ["temperature", "ph"])
    assert kb.has("lentil", "temperature") and not kb.has("lentil", "ph")    # pH columns are NaN


def test_every_kaggle_crop_has_a_taxon_mapping_and_only_temp_ph_are_used():
    assert len(ec.CROP_TAXA) == 22 and set(ec.FEATURE_COLS) == {"temperature", "ph"}


def test_mapped_crop_missing_from_the_table_fails_loudly():
    """A reviewed mapping that no longer resolves must not be skipped silently."""
    with pytest.raises(ValueError, match="cotton: expected exactly 1"):
        ec.build_knowledge_base(table(), ["cotton"], ["temperature"])
