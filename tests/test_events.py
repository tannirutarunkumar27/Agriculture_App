"""Event-log tools: detection of persistent rises (and not of noise), the labelling template round trip, refusal to guess unlabelled rows, and the sensor-health flags."""
import numpy as np
import pandas as pd
import pytest

from cropdss import events as E


def _series(n=96 * 20, seed=0, rises=((96 * 5, 3.0), (96 * 12, 2.0)), noise=0.05):
    rng = np.random.default_rng(seed)
    th = 15 + rng.normal(0, noise, n)
    for i, r in rises:
        th[i:] += r
    ts = pd.date_range("2025-02-01", periods=n, freq="15min")
    return th, ts


def test_detects_planted_rises_with_their_size_and_ignores_noise():
    th, ts = _series()
    ev = E.detect_wetting_events(th, ts, zr_mm=300)
    assert len(ev) == 2 and ev["persists"].all()
    assert ev["rise_pp"].round(0).tolist() == [3.0, 2.0] and ev["implied_mm"].round(0).tolist() == [9.0, 6.0]
    th0, ts0 = _series(rises=())
    assert len(E.detect_wetting_events(th0, ts0)) == 0


def test_template_round_trip_uses_only_labelled_rows():
    th, ts = _series()
    ev = E.detect_wetting_events(th, ts, zr_mm=300)
    t = E.label_template(ev)
    assert list(t.columns) == ["timestamp", "rise_pp", "implied_mm", "persists", "kind", "mm_applied"] and (t["kind"] == "").all()
    assert len(E.labelled_log(t)) == 0                                          # nothing labelled, nothing becomes an input
    t.loc[0, "kind"] = "Irrigation"
    t.loc[0, "mm_applied"] = 12.5
    t.loc[1, "kind"] = "rain"                                                   # no measured amount: the implied amount is used
    t.loc[1, "mm_applied"] = np.nan
    log = E.labelled_log(t, farm_id="f1")
    assert log["mm"].round(1).tolist() == [12.5, round(float(ev["implied_mm"][1]), 1)] and set(log["kind"]) == {"irrigation", "rain"} and (log["farm_id"] == "f1").all()
    t.loc[1, "kind"] = "none"
    assert len(E.labelled_log(t)) == 1
    t.loc[1, "kind"] = "hail"
    with pytest.raises(ValueError):
        E.labelled_log(t)


def test_labelled_log_feeds_the_twin_robust_input_reader(tmp_path):
    from cropdss.exp_twin_robust import read_input_log

    th, ts = _series()
    t = E.label_template(E.detect_wetting_events(th, ts))
    t["kind"] = ["rain", "irrigation"]
    p = tmp_path / "log.csv"
    E.labelled_log(t, farm_id="f1").to_csv(p, index=False)
    lg = read_input_log(p, "f1")
    assert len(lg) == 2 and (lg["mm"] > 0).all()


def test_detector_refuses_other_sampling_intervals_and_bad_inputs():
    th, ts = _series()
    with pytest.raises(ValueError):
        E.detect_wetting_events(th, ts, step_minutes=60)
    with pytest.raises(ValueError):
        E.detect_wetting_events(th[:-1], ts)
    with pytest.raises(ValueError):
        E.detect_wetting_events(th, ts, zr_mm=0)


def test_sensor_health_flags_each_problem_and_passes_a_clean_series():
    th, ts = _series(rises=())
    assert E.sensor_health(th, ts)["status"] == "ok"
    stuck = th.copy()
    stuck[500:700] = stuck[500]
    h = E.sensor_health(stuck, ts)
    assert h["stuck_runs"] == 1 and h["status"] == "check_sensor"
    spike = th.copy()
    spike[300] += 8.0
    assert E.sensor_health(spike, ts)["spikes"] == 1
    oor = th.copy()
    oor[10] = -5.0
    assert E.sensor_health(oor, ts)["out_of_range"] == 1
    gap = ts.delete(range(100, 140))
    h = E.sensor_health(np.delete(th, range(100, 140)), gap)
    assert h["gaps"] == 1 and h["longest_gap_hours"] == pytest.approx(10.25) and h["status"] == "check_sensor"
    with pytest.raises(ValueError):
        E.sensor_health(th[:-1], ts)


def test_command_line_template_and_log_round_trip(tmp_path, capsys):
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("mk", Path(__file__).resolve().parents[1] / "scripts" / "make_event_log_template.py")
    mk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mk)
    th, ts = _series()
    csv = tmp_path / "s.csv"
    pd.DataFrame({"Timestamp": ts, "Farm_ID": "f1", "Volumetric_Moisture_Pct": th}).to_csv(csv, index=False)
    tpl = tmp_path / "t.csv"
    assert mk.main(["template", str(csv), "--farm", "f1", "--out", str(tpl)]) == 0
    t = pd.read_csv(tpl)
    t["kind"] = ["irrigation", "none"]
    t.to_csv(tpl, index=False)
    out = tmp_path / "log.csv"
    assert mk.main(["log", str(tpl), "--farm", "f1", "--out", str(out)]) == 0
    lg = pd.read_csv(out)
    assert len(lg) == 1 and lg["kind"].iloc[0] == "irrigation" and lg["farm_id"].iloc[0] == "f1"
    assert mk.main(["health", str(csv), "--farm", "f1"]) == 0 and '"status": "ok"' in capsys.readouterr().out
    with pytest.raises(SystemExit):
        mk.main(["health", str(csv), "--farm", "nope"])
