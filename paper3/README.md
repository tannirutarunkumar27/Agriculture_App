# paper3/ — Prediction intervals for soil-moisture forecasts under sensor dropout and temporal drift

Data: EcoIrrigate Kolkata (real sensors, two farms, Jan–Apr 2025). Dropout is simulated.

## Files
* `main.tex` is in Elsevier `elsarticle` format, `[preprint,12pt,authoryear]`, with highlights, keywords, line numbers and an author-year bibliography (`elsarticle-harv`). It includes data/code, competing-interest and generative-AI declarations.
* `GUIDE.md`: every formula (copied from `main.tex`), figure and table with its purpose and how to read it. Written by `scripts/build_paper_guides.py` and checked by `tests/test_paper_guides.py`, so it cannot go stale.
  For a numeric journal, drop `authoryear` and use `elsarticle-num`.
* `refs.bib`: `docs/42_reference_verification_report.md` (made by `scripts/verify_refs.py`) records a Crossref/OpenAlex/DataCite check of every entry. Titles, first authors and years match for the VERIFIED ones; arXiv-only entries are confirmed to exist but their published pages and year are not checkable here. The `%` comment above each entry says what was checked. Before submission, still check the arXiv-only and "Snippet-level" entries at their DOI/PMLR/NeurIPS page.
  `fan2025maskweighted` (arXiv:2512.14221) and `arxiv2609_13864` (closest prior art) were corrected on 2026-12-06 from their OpenAlex records (the earlier titles were paraphrases); both remain preprints and only their abstracts were read.
* `make_assets.py`: run `python3 paper3/make_assets.py` from the repo root. It reads the committed records `sensor_conformal`, `sensor_drift` and `sensor_scores` and refuses dirty-tree records. It writes `generated/*.tex` and `figures/*.pdf`, and stops if a claim quoted in the text stops being true.
* Compiled with TeX Live 2023 (pdflatex + bibtex) without errors, undefined references or overfull lines. Author block and declarations are placeholders.

## Novelty (provisional, "to our knowledge")
These are empirical results on real IoT data, not new theory:
1. Mask-conditional conformal calibration fails under real seasonal drift, and the cause is drift, not the missingness pattern.
2. Drift-aware methods are compared like-for-like with delayed labels. A quantile tracker reaches ACI's coverage with intervals 38% narrower, but is still wider than the hindsight oracle.
3. Mask-aware scores help only a forecaster that ignores the sensors.
4. A decision-cost layer shows when intervals pay off.

Closest prior art is arXiv 2609.13864 (Scariolo; conformal + water balance for irrigation; no dropout or drift). Only its abstract was read, so read the full text before submission.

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

* `authors.tex` and `SUBMIT_FIRST.md` (in each zip): the author block lives only in `authors.tex`; `SUBMIT_FIRST.md` lists every placeholder still in `main.tex` and `refs.bib` (author details, journal, funding, repository URL, dataset access dates, competing-interest statement) and is regenerated at each build.

## Rework 2026-12-06
Added Table `tab:percell`: April coverage per farm protocol and dropout regime for both forecasters (from the committed `sensor_drift` record, no new run). The tracker holds 0.87-0.90 in all 24 cells while the worst missing-count bucket stays at 0.80-0.88; the text and abstract say so. Best first venue: Smart Agricultural Technology (see the target table). The data cover one season and two farms and the dropout is simulated, so keep those words in the abstract.
