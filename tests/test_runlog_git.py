"""git_state must ignore files under results/ (records written by earlier runs) but not code changes."""
import subprocess

from cropdss.runlog import git_state


def _git(cwd, *a):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True)


def test_results_dir_does_not_make_tree_dirty(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "code.py").write_text("x = 1\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    assert git_state(tmp_path)["git_dirty"] is False
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "a.json").write_text("{}")
    assert git_state(tmp_path)["git_dirty"] is False
    (tmp_path / "code.py").write_text("x = 2\n")
    assert git_state(tmp_path)["git_dirty"] is True


def test_missing_extras_wrapper_runs_every_implemented_part(monkeypatch):
    """Regression: run.py once defaulted to 3 of 5 parts, so the official record lacked pattern_mondrian and label_mask."""
    from cropdss import exp_missing_extras, run

    seen = {}

    def fake_run(csv, **kw):
        seen.update(kw)
        return {}

    monkeypatch.setattr(exp_missing_extras, "run", fake_run)
    run._missing_extras({"data": "x.csv", "seed": 0})
    assert tuple(seen["parts"]) == exp_missing_extras.ALL_PARTS
