# paper5/ — Verifiable explanations for crop recommendation

The paper covers exact attribution baselines, retraining-based faithfulness, counterfactual comparators and tamper detection. It uses the Kaggle crop table, a real Manipur district yield model and a synthetic benchmark with exact Shapley ground truth. The user study is **designed but not run**, so the manuscript no longer makes claims that depend on it (reworked 2026-12: study moved to out-of-scope future work; a standard data-randomisation sanity check after Adebayo et al. 2018 was added, `sec:sanity`, from `results/sanity_*`).

## Files
* `main.tex` is in Elsevier `elsarticle` format, `[preprint,12pt,authoryear]`, with highlights, keywords, line numbers, `elsarticle-harv` references and declarations.
* `GUIDE.md`: every formula (copied from `main.tex`), figure and table with its purpose and how to read it. Written by `scripts/build_paper_guides.py` and checked by `tests/test_paper_guides.py`, so it cannot go stale.
* `refs.bib`: `docs/42_reference_verification_report.md` (made by `scripts/verify_refs.py`) records a Crossref/OpenAlex/DataCite check of every entry. Titles, first authors and years match for the VERIFIED ones; arXiv-only entries are confirmed to exist but their published pages and year are not checkable here. The `%` comment above each entry says what was checked.
* `make_assets.py`: run `python3 paper5/make_assets.py` from the repo root. It reads six committed run records (explain_kaggle, explain_real, roar, tamper, paper5_more, sanity) and refuses dirty-tree records. It stops if a quoted claim stops being true.
* Compiled with TeX Live 2023 without errors or undefined references.

## Novelty (provisional, "to our knowledge")
1. An exact-enumeration reference for checking Shapley estimators on a crop setting. Sampling with 10 permutations is far off, and global importance rarely finds the per-row top feature.
2. Evidence that deletion/insertion curves are partly circular, while keep-and-retrain (KAR) separates local from global attributions and removal (ROAR) does not.
3. Counterfactual generators compared on cost, plausibility and robustness under the same bounds.
4. A tamper-detection experiment: arithmetic-only verification misses sum-preserving edits, and recomputation catches them.

A user study would be the main remaining contribution.

## Implementation status
Done: every computational experiment.

Not possible without your input:
* the user study, which needs ethics approval, partners and recruitment (protocol in docs/25);
* agronomist-defined actionable features;
* DiCE, which could not be installed here.

Without the study, the paper may claim computational properties only.

## Target journals (snippet-level evidence; verify each Guide for Authors)
On "Amrita journals", see `paper3/README.md`.

| # | Journal | Publisher | Amrita link | OA / APC (snippet) | Template / references | Fit |
|---|---|---|---|---|---|---|
| 1 | Artificial Intelligence in Agriculture | KeAi (Elsevier-distributed) | Agri-AI, fully OA; quartile unverified | USD 1,100 + VAT vs 900 (conflict) | `elsarticle` likely accepted [unverified] | MED-HIGH |
| 2 | Expert Systems with Applications | Elsevier | Q1/Q2 rule (verify) | USD 3,040–3,630 (conflict) | `elsarticle` + `model5-names` + `apalike` | MED-HIGH |
| 3 | Neural Computing and Applications | Springer | Springer Nature India agreement listed; crop-XAI precedent (Shams et al. 2024) | Hybrid | `sn-jnl` (`sn-mathphys-ay`); data statement mandatory | MED-HIGH |
| 4 | Smart Agricultural Technology | Elsevier | Amrita authors published here | Fully OA, USD 1,800 | `elsarticle` (this file as is) | MED |
| 5 | Knowledge-Based Systems | Elsevier | Q1/Q2 rule (verify) | Hybrid | `elsarticle` | MED |
| 6 | IEEE Access | IEEE | IEEE–Amrita OA agreement listed | USD 2,075 | IEEE Access template | MED |
| 7 | Information Fusion | Elsevier | Q1/Q2 rule (verify) | not verified | `elsarticle`; highlights 3–5 × ≤85 chars | LOW-MED |
| 8 | ACM Transactions on Interactive Intelligent Systems | ACM | — | not verified | `acmart` `[manuscript]` | HIGH **only after** an ethics-cleared user study |

Recommended order now: AIA, ESWA or NCA (roughly equal), then SAT, KBS, IEEE Access. After the user study, TiiS moves to the top. The Indian Journal of Extension Education fits only if a human study is actually run.

## Before submission
* Fill the authors, CRediT and AI statement.
* Complete the Kaggle dataset author and year.
* Describe the user study as a protocol, not a result.
* Check every reference.

* `authors.tex` and `SUBMIT_FIRST.md` (in each zip): the author block lives only in `authors.tex`; `SUBMIT_FIRST.md` lists every placeholder still in `main.tex` and `refs.bib` (author details, journal, funding, repository URL, dataset access dates, competing-interest statement) and is regenerated at each build.
