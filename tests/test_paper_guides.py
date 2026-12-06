"""The per-paper GUIDE.md files (formulae, figures, tables with their purpose) must match main.tex and generated/ and cover every labelled item."""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build_paper_guides", ROOT / "scripts" / "build_paper_guides.py")
guides = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guides)


@pytest.mark.parametrize("d", ["paper", "paper3", "paper4", "paper5", "paper6", "paper7"])
def test_guide_is_current_and_complete(d):
    path = ROOT / d / "GUIDE.md"
    before = path.read_text() if path.exists() else None
    guides.build(d)                      # exits with a message if a label has no description (or the reverse)
    after = path.read_text()
    if before is not None and before != after:
        pytest.fail(f"{d}/GUIDE.md was stale: run python3 scripts/build_paper_guides.py and commit it")
    assert "## 1. Formulae" in after and "## 2. Figures" in after and "## 3. Tables" in after
