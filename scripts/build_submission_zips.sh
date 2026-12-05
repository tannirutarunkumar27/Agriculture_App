#!/usr/bin/env bash
# Build one submission zip per manuscript: LaTeX source, refs.bib, generated tables, figures, README (venues + checklist),
# the compiled PDF and the .bbl. Needs pdflatex + bibtex (TeX Live with elsarticle). Run from the repository root.
set -euo pipefail
export SOURCE_DATE_EPOCH=1767225600 FORCE_SOURCE_DATE=1   # reproducible PDF timestamps
ROOT=$(pwd); OUT="$ROOT/submission"; TMP=$(mktemp -d); mkdir -p "$OUT"
declare -A NAME=([paper]=paper1_2_benchmark_audit [paper3]=paper3_conformal_soil_moisture [paper4]=paper4_bandits_ope [paper5]=paper5_verifiable_explanations [paper6]=paper6_federated_dp_yield)
for d in paper paper3 paper4 paper5 paper6; do
  n=${NAME[$d]}; mkdir -p "$TMP/$n"
  cp "$d/main.tex" "$d/refs.bib" "$d/README.md" "$TMP/$n/"; cp -r "$d/generated" "$d/figures" "$TMP/$n/"
  [ -f "$d/highlights.txt" ] && cp "$d/highlights.txt" "$TMP/$n/"
  ( cd "$TMP/$n" && pdflatex -interaction=nonstopmode main >/dev/null && bibtex main >/dev/null && pdflatex -interaction=nonstopmode main >/dev/null \
      && pdflatex -interaction=nonstopmode main >/dev/null && ! grep -E "^!|undefined" main.log && rm -f main.aux main.log main.out main.blg main.spl )
  ( cd "$TMP" && TZ=UTC find "$n" -exec touch -d "2026-01-01 00:00:00" {} + && rm -f "$OUT/$n.zip" && zip -qrX "$OUT/$n.zip" "$n" )
  echo "built submission/$n.zip"
done
rm -rf "$TMP"
