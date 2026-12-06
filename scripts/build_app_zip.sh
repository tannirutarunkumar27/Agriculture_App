#!/usr/bin/env bash
# Deterministic zip of the farmer app and what it needs to run (tracked files only; the EcoCrop-derived envelopes.csv is NOT included, see app/README.md).
# Usage: scripts/build_app_zip.sh   ->  submission/crop_advisor_app.zip
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p submission
git archive --format=zip --prefix=crop_advisor_app/ -o submission/crop_advisor_app.zip HEAD app cropdss pyproject.toml scripts/export_envelopes.py scripts/locale_review_sheet.py docs/44_farmer_app.md
echo "built submission/crop_advisor_app.zip ($(unzip -l submission/crop_advisor_app.zip | tail -1))"
