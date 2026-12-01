import numpy as np
import pandas as pd

from cropdss import exp_shift as es


def tiny_panel(tmp_path, n_fields=24, days=360, seed=0, drift=0.0):
    g = np.random.default_rng(seed)
    rows = []
    crops = ["a", "b", "c"]
    for f in range(n_fields):
        crop, dist = crops[f % 3], f"D{f % 4}"
        dates = pd.date_range("2024-12-01", periods=days, freq="D")
        base = {"a": 0.0, "b": 2.5, "c": 5.0}[crop]
        for i, dt in enumerate(dates):
            rows.append((dt, f"F{f}", dist, crop, base + g.normal(0, 1.5) + drift * (i / days), g.normal(0, 1)))
    p = tmp_path / "panel.csv"
    pd.DataFrame(rows, columns=["date", "field_id", "district", "crop", "x1", "x2"]).to_csv(p, index=False)
    return p


def test_panel_loader_and_condition_structure(tmp_path):
    p = tiny_panel(tmp_path)
    df = es.load_panel(p, stride=3)
    assert df.month_idx.min() == 0 and df.month_idx.max() == 11 and df.y.nunique() == 3
    m = es.run(p, n_repeats=2, stride=3, model="decision_tree_full", features=["x1", "x2"])
    assert set(m["results"]) == {"random_rows", "leave_district", "temporal_stale", "temporal_recent"}
    for r in m["results"].values():
        assert 0.0 <= r["coverage"]["mean"] <= 1.0 and r["mean_set_size"]["mean"] >= 1.0
    assert m["protocol"]["n_classes"] == 3


def test_exchangeable_conditions_cover_and_temporal_drift_breaks_stale_calibration(tmp_path):
    p = tiny_panel(tmp_path, drift=6.0, seed=1)                     # features drift over the year: a real temporal shift
    m = es.run(p, n_repeats=3, stride=2, model="random_forest_100", features=["x1", "x2"], alpha=0.1)["results"]
    assert m["random_rows"]["coverage"]["mean"] >= 0.85            # exchangeable rows
    assert m["temporal_stale"]["coverage"]["mean"] < m["random_rows"]["coverage"]["mean"] - 0.05   # shift breaks stale calibration
    assert m["temporal_recent"]["coverage"]["mean"] >= m["temporal_stale"]["coverage"]["mean"] - 0.02   # recent calibration does not do worse
