"""Data-randomisation sanity check (exp_sanity): the shuffled-label model must be at chance and its attributions must differ from the real model's."""
import pathlib

import pytest

pytest.importorskip("shap")
from cropdss import exp_sanity as es  # noqa: E402

CSV = pathlib.Path(__file__).resolve().parent.parent / "KG-Hybrid" / "data" / "raw" / "Crop_recommendation.csv"


@pytest.mark.skipif(not CSV.exists(), reason="Kaggle table not available")
def test_shuffled_model_is_at_chance_and_attributions_differ():
    m = es.run(CSV, None, n_repeats=1, n_trees=15, shap_rows=60, tasks=("kaggle",))["results"]
    assert m["kaggle/score_real"]["mean"] > 0.9 and m["kaggle/score_shuffled"]["mean"] < 0.2
    assert m["kaggle/real_vs_real2/spearman"]["mean"] > m["kaggle/real_vs_shuffled/spearman"]["mean"] + 0.4
