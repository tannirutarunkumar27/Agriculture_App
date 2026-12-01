import json

from cropdss import compare_results as cr


def test_identical_up_to_volatile_keys():
    a = {"run_id": "x", "created_utc": "t1", "git_sha": "a", "metrics": {"acc": 0.5, "fit_seconds_total": 1.0, "xs": [1, 2.0]}}
    b = {"run_id": "x", "created_utc": "t2", "git_sha": "b", "metrics": {"acc": 0.5, "fit_seconds_total": 9.0, "xs": [1, 2.0]}}
    assert cr.diff(a, b) == []


def test_detects_value_key_length_and_nan_handling():
    assert cr.diff({"a": 0.5}, {"a": 0.5000001}) != []
    assert cr.diff({"a": 0.5}, {"a": 0.5 + 1e-12}) == []
    assert any("only one file" in d for d in cr.diff({"a": 1}, {"b": 1}))
    assert any("length" in d for d in cr.diff({"a": [1, 2]}, {"a": [1]}))
    assert cr.diff({"a": float("nan")}, {"a": float("nan")}) == []
    assert cr.diff({"a": None}, {"a": None}) == [] and cr.diff({"a": 1.0}, {"a": None}) != []
    assert cr.diff({"a": "x"}, {"a": "y"}) != [] and cr.diff({"a": True}, {"a": False}) != []


def test_cli_two_files_exit_codes(tmp_path, capsys):
    p, q, r = tmp_path / "p.json", tmp_path / "q.json", tmp_path / "r.json"
    p.write_text(json.dumps({"m": {"x": 1.0}})); q.write_text(json.dumps({"m": {"x": 1.0}})); r.write_text(json.dumps({"m": {"x": 2.0}}))
    assert cr.main([str(p), str(q)]) == 0 and cr.main([str(p), str(r)]) == 1
    assert cr.main([]) == 2
    assert "difference" in capsys.readouterr().out
