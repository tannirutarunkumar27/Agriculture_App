#!/usr/bin/env bash
# Build one submission zip per manuscript. Each zip holds: main.tex, refs.bib, README.md (novelty, status, target journals, checklist), GUIDE.md (every formula, figure and table with its purpose), highlights.txt,
# generated/ (tables and number macros), figures/, the compiled main.pdf + main.bbl, and supplementary/ (make_assets.py, the run records the numbers come from,
# the configs that produced them, and the venue/format research report).
# Needs pdflatex + bibtex (TeX Live with lmodern, adjustbox, elsarticle). Run from the repository root:  scripts/build_submission_zips.sh [paper paper3 ...]
set -euo pipefail
export SOURCE_DATE_EPOCH=1767225600 FORCE_SOURCE_DATE=1   # reproducible PDF timestamps
ROOT=$(pwd); OUT="$ROOT/submission"; TMP=$(mktemp -d); mkdir -p "$OUT"
REPORT="$ROOT/docs/research/reports/Journal formats for crop AI papers.md"
# directory -> zip name (the owner's numbering: Paper 2 = audit/negative result, Paper 3 = conformal soil moisture, 4 = bandits/OPE, 5 = explanations, 6 = federated DP, 7 = digital twin)
declare -A NAME=([paper]=paper2_audit_negative_result [paper3]=paper3_conformal_soil_moisture [paper4]=paper4_bandits_ope [paper5]=paper5_verifiable_explanations [paper6]=paper6_federated_dp_yield [paper7]=paper7_digital_twin_soil_moisture)
declare -A CONFIGS=([paper]="configs/paper1/*.yaml configs/paper2/*.yaml configs/real/apy_kerala.yaml configs/real/apy_tamilnadu.yaml configs/real/apy_manipur_weather.yaml configs/real/apy_*_screened.yaml" [paper3]="configs/paper3/sensor_*.yaml" [paper4]="configs/paper4/*.yaml" [paper5]="configs/paper5/*.yaml"
                    [paper6]="configs/real/yield_baselines.yaml configs/real/federated_national_noyear.yaml configs/real/oneshot_dp.yaml configs/real/paper6_more.yaml configs/real/paper6_canary.yaml configs/real/federated_manipur_agro.yaml"
                    [paper7]="configs/paper7/*.yaml")
WANT=("$@"); [ ${#WANT[@]} -eq 0 ] && WANT=(kg_hybrid paper paper3 paper4 paper5 paper6 paper7)
python3 scripts/build_paper_guides.py >/dev/null   # GUIDE.md: formulae, figures and tables with their purpose (copied from main.tex, so always current)
for d in "${WANT[@]}"; do
  if [ "$d" = kg_hybrid ]; then   # Paper 1: source only (sn-jnl class, figures and sn-bibliography.bib live in the owner's Overleaf)
    n=paper1_kg_hybrid_source_only; P="$TMP/$n"; mkdir -p "$P"; cp paper/kg_hybrid/main.tex paper/kg_hybrid/extra_refs.bib paper/kg_hybrid/README.md paper/kg_hybrid/KG_HYBRID_REVISION_NOTES.md "$P/"
    ( cd "$TMP" && TZ=UTC find "$n" -exec touch -d "2026-01-01 00:00:00" {} + && rm -f "$OUT/$n.zip" && zip -qrX "$OUT/$n.zip" "$n" ); echo "built submission/$n.zip (source only, not compiled)"; continue
  fi
  n=${NAME[$d]}; P="$TMP/$n"; mkdir -p "$P/supplementary/run_records" "$P/supplementary/configs"
  cp "$d/main.tex" "$d/authors.tex" "$d/refs.bib" "$d/README.md" "$d/GUIDE.md" "$P/"; cp -r "$d/generated" "$d/figures" "$P/"
  if [ -f "$d/highlights.txt" ]; then cp "$d/highlights.txt" "$P/"
  else sed -n '/\\begin{highlights}/,/\\end{highlights}/p' "$d/main.tex" | sed -n 's/^\\item //p' > "$P/highlights.txt"; fi
  cp "$d/make_assets.py" "$P/supplementary/"
  { echo "# Complete these before you upload"; echo
    echo "This package compiles as it is, but it carries fields only the authors can fill. Each one is listed here from the files in this zip (regenerated at every build)."; echo
    echo "1. **Author block:** edit \`authors.tex\` (names, affiliations, corresponding author, ORCID)."
    echo "2. **Journal:** set \`\\journal{...}\` in \`main.tex\`, then follow that journal's Guide for Authors (see \`README.md\`, target table). Convert \`refs.bib\` style if it asks for another one."
    echo "3. **Placeholders still in \`main.tex\`:**"; echo
    grep -n -E '\[(To be|Authors:|URL|table names|Target)|to be added\]|must be confirmed|to be confirmed' "$d/main.tex" | cut -c1-170 | sed 's/^/   * line /; s/`/'"'"'/g' || true
    echo; echo "4. **Bibliography fields only you can supply:**"; echo
    grep -n -E 'OWNER TO ADD|to be added' "$d/refs.bib" | cut -c1-170 | sed 's/^/   * refs.bib line /' || true
    echo; echo "5. **Recompile** with: pdflatex main; bibtex main; pdflatex main; pdflatex main. Keep \`main.pdf\` out of the upload if the journal wants source only."
    echo "6. Reference checks: \`docs/42_reference_verification_report.md\` in the repository lists which entries were matched to Crossref/OpenAlex and which are arXiv-only."; } > "$P/SUBMIT_FIRST.md"
  # run records: full ids named in the generator, or `load("prefix")` calls resolved by glob
  { grep -oE '[a-z0-9_]+_s[0-9]+_[0-9a-f]{8}_[0-9a-f]{8}' "$d/make_assets.py" || true
    for pre in $(grep -oE 'load\("[a-z_0-9]+"\)' "$d/make_assets.py" | sed -E 's/load\("(.*)"\)/\1/'); do ls -d results/${pre}_*/ 2>/dev/null | xargs -n1 basename || true; done; } | sort -u | while read -r r; do
      [ -f "results/$r/metrics.json" ] && mkdir -p "$P/supplementary/run_records/$r" && cp "results/$r/metrics.json" "$P/supplementary/run_records/$r/"; done
  for c in ${CONFIGS[$d]}; do [ -f "$c" ] && cp "$c" "$P/supplementary/configs/"; done
  cp "$REPORT" "$P/supplementary/venue_and_reference_research_report.md"
  ( cd "$P" && pdflatex -interaction=nonstopmode main >/dev/null && bibtex main >/dev/null && pdflatex -interaction=nonstopmode main >/dev/null \
      && pdflatex -interaction=nonstopmode main >/dev/null && ! grep -E "^!|undefined" main.log && rm -f main.aux main.log main.out main.blg main.spl )
  ( cd "$TMP" && TZ=UTC find "$n" -exec touch -d "2026-01-01 00:00:00" {} + && rm -f "$OUT/$n.zip" && zip -qrX "$OUT/$n.zip" "$n" )
  echo "built submission/$n.zip ($(ls "$P/supplementary/run_records" | wc -l) run records)"
done
rm -rf "$TMP"
