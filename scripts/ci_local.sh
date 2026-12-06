#!/usr/bin/env bash
# Run exactly what GitHub Actions runs (.github/workflows/ci.yml) BEFORE pushing: a fresh clone of the committed HEAD (so untracked/ignored files such as
# data/external/*.csv, an installed `shap`, or an editable install of the working tree cannot hide a failure), Python 3.12, the pinned requirements-lock.txt,
# ruff, pytest. Usage: scripts/ci_local.sh            (uses HEAD; commit first)
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
git clone -q "$repo" "$work/src"
cd "$work/src"
uv venv -q --python 3.12 "$work/venv"
# shellcheck disable=SC1091
source "$work/venv/bin/activate"
uv pip install -q -r requirements-lock.txt
uv pip install -q -e . --no-deps
python -m ruff check cropdss tests app
python -m pytest -q
echo "ci_local: OK ($(git rev-parse --short HEAD))"
