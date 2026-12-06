# paper3/ — Prediction intervals for soil-moisture forecasts under sensor dropout and temporal drift

Data: EcoIrrigate Kolkata (real sensors, two farms, Jan–Apr 2025). Dropout is simulated.

## Files
* `main.tex` is in Elsevier `elsarticle` format, `[preprint,12pt,authoryear]`, with highlights, keywords, line numbers and an author-year bibliography (`elsarticle-harv`). It includes data/code, competing-interest and generative-AI declarations.
* `GUIDE.md`: every formula (copied from `main.tex`), figure and table with its purpose and how to read it. Written by `scripts/build_paper_guides.py` and checked by `tests/test_paper_guides.py`, so it cannot go stale.
  For a numeric journal, drop `authoryear` and use `elsarticle-num`.
* `refs.bib`: entries marked "Snippet-level" carry volume, page and DOI fields seen only in search results. Publisher hosts were blocked, so **check every entry at its DOI/PMLR/NeurIPS page before submission**.
  `fan2025maskweighted` (arXiv:2512.14221) and `arxiv2609_13864` (closest prior art) have unverified titles and authors.
* `make_assets.py`: run `python3 paper3/make_assets.py` from the repo root. It reads the committed records `sensor_conformal`, `sensor_drift` and `sensor_scores` and refuses dirty-tree records. It writes `generated/*.tex` and `figures/*.pdf`, and stops if a claim quoted in the text stops being true.
* Compiled with TeX Live 2023 (pdflatex + bibtex) without errors, undefined references or overfull lines. Author block and declarations are placeholders.

## Novelty (provisional, "to our knowledge")
These are empirical results on real IoT data, not new theory:
1. Mask-conditional conformal calibration fails under real seasonal drift, and the cause is drift, not the missingness pattern.
2. Drift-aware methods are compared like-for-like with delayed labels. A quantile tracker reaches ACI's coverage with intervals 38% narrower, but is still wider than the hindsight oracle.
3. Mask-aware scores help only a forecaster that ignores the sensors.
4. A decision-cost layer shows when intervals pay off.

Closest prior art is arXiv 2609.13864 (conformal + water balance for irrigation), seen only as a snippet and with no dropout or drift. Read it before submission.

## Implementation status
Done: every experiment and number in the manuscript.

Not possible without your input:
* raw sensor exports with real (unfilled) gaps;
* a longer series and rain/irrigation logs;
* reading the Zaffran 2023/2024 and Fan papers in full;
* confirming the dataset licence and authors on Mendeley Data.

## Target journals (evidence is search-snippet level; verify each Guide for Authors)
"Amrita journals": there is no Amrita-owned agriculture or computing journal. The best-supported reading is external Scopus-indexed (ideally Q1/Q2) journals that Amrita funds or recognises. APC support needs Research-Head pre-approval, and a permanent Amrita faculty member may need to be corresponding author (school-level rule, unverified). See `docs/research/reports/Journal formats for crop AI papers.md`.

| # | Journal | Publisher | Amrita link | OA / APC (snippet) | Template / references | Fit |
|---|---|---|---|---|---|---|
| 1 | Smart Agricultural Technology | Elsevier | Amrita authors published here in 2025 | Fully OA, up to USD 1,800 | `elsarticle` (this file as is) | HIGH |
| 2 | Computers and Electronics in Agriculture | Elsevier | Q1/Q2 rule (verify) | Hybrid, about USD 3,760–3,870 | `elsarticle`, `elsarticle-harv`; highlights 3–5 × ≤85 chars | HIGH topic, novelty bar |
| 3 | IEEE Access | IEEE | IEEE–Amrita OA agreement listed | USD 2,075 | IEEE Access double-column template, `IEEEtran` numeric | MED-HIGH |
| 4 | Sensors | MDPI | — | OA, APC not verified | MDPI template, `mdpi.bst`; about 200-word abstract | MED-HIGH |
| 5 | TMLR | OpenReview | Scopus status unverified | No fee [unverified] | `tmlr.sty` mandatory, double-blind | MED (needs a methods framing) |
| 6 | Agricultural Water Management | Elsevier | Q1/Q2 rule (verify) | not verified | `elsarticle` | MED (if the cost layer is in water terms) |
| 7 | Internet of Things | Elsevier | — | not verified | `elsarticle` | MED |
| 8 | Precision Agriculture | Springer | Springer Nature India agreement listed | Optional OA EUR 2,990 | `sn-jnl`; abstract 150–300 words, 4–6 keywords | MED |

Recommended order: SAT, then CEA (only with explicit methodological novelty), then IEEE Access or Sensors, then TMLR.

## Before submission
* Fill the author block, CRediT, funding and the AI-use statement.
* Check every reference. Cite the EcoIrrigate dataset by its Mendeley DOI, 10.17632/8x4v7yy3ds.1.
* Keep "simulated missingness" and "single region" in the abstract.
* Check the target journal's abstract and keyword limits; none were verifiable here.
