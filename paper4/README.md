# paper4/ — Risk-aware crop recommendation: feasibility sets, safe bandits and off-policy evaluation

All data are synthetic or semi-synthetic simulation. There are no human participants and no personal data.

## Files
* `main.tex` is in Elsevier `elsarticle` format, `[preprint,12pt,authoryear]`, with highlights, keywords, line numbers, `elsarticle-harv` references and declarations. For a numeric journal, drop `authoryear` and use `elsarticle-num`.
* `GUIDE.md`: every formula (copied from `main.tex`), figure and table with its purpose and how to read it. Written by `scripts/build_paper_guides.py` and checked by `tests/test_paper_guides.py`, so it cannot go stale.
* `refs.bib`: `docs/42_reference_verification_report.md` (made by `scripts/verify_refs.py`) records a Crossref/OpenAlex/DataCite check of every entry. Titles, first authors and years match for the VERIFIED ones; arXiv-only entries are confirmed to exist but their published pages and year are not checkable here. The `%` comment above each entry says what was checked.
* `make_assets.py`: run `python3 paper4/make_assets.py` from the repo root. It reads eight committed run records (economics, bandit, ope, paper4_extras ×2, paper4_more ×3) and refuses dirty-tree records. It writes `generated/` and `figures/`, and stops if a quoted claim stops being true.
* Compiled with TeX Live 2023 without errors or undefined references.

## Novelty (provisional, "to our knowledge")
Every ingredient has precedent. The untested combination is the protocol:
* a calibrated feasibility set,
* a mean–CVaR ranking inside that set,
* bandit exploration restricted to the set,
* an off-policy-evaluation support check showing what set-restricted logging can and cannot evaluate later.

Supporting findings:
* Propensity misspecification breaks IPS but not DR or Switch-DR.
* Under hidden-confounder non-compliance, learning from the action actually taken can be worse than intention-to-treat.
* A CUSUM change detector against discounting under price drift.

Present it as a safety-and-evaluability protocol on simulation, not as a deployment benefit.

## Implementation status
Done: every experiment in the manuscript.

Not possible without your input:
* multi-year prices and cultivation costs (DES/CEDA);
* logged advice/outcome data, or an approved pilot;
* reading arXiv 2606.05551 and the closest neighbours.

## Target journals (snippet-level evidence; verify each Guide for Authors)
On "Amrita journals", see `paper3/README.md` and `docs/research/reports/Journal formats for crop AI papers.md`. No Amrita-owned journal fits. Prefer Scopus Q1/Q2 journals that Amrita funds or has agreements with.

| # | Journal | Publisher | Amrita link | OA / APC (snippet) | Template / references | Fit |
|---|---|---|---|---|---|---|
| 1 | TMLR | OpenReview | Scopus status unverified | No fee [unverified] | `tmlr.sty` mandatory, double-blind | MED-HIGH |
| 2 | Decision Support Systems | Elsevier | Q1/Q2 rule (verify) | Hybrid, about USD 3,500 [3rd party] | `elsarticle` | MED |
| 3 | European Journal of Operational Research | Elsevier / EURO | Q1/Q2 rule (verify) | Hybrid, USD 3,290 [3rd party] | `elsarticle` | MED |
| 4 | Smart Agricultural Technology | Elsevier | Amrita authors published here | Fully OA, USD 1,800 | `elsarticle` (this file as is) | MED |
| 5 | Agricultural Systems | Elsevier | Q1/Q2 rule (verify) | Optional OA, about USD 3,820 | `elsarticle`, Harvard; graphical abstract required; data statement | MED |
| 6 | IEEE Access | IEEE | IEEE–Amrita OA agreement listed | USD 2,075 | IEEE Access template, `IEEEtran` | MED (fallback) |
| 7 | Computers and Electronics in Agriculture | Elsevier | Q1/Q2 rule (verify) | Hybrid, about USD 3,870 | `elsarticle`; highlights ≤85 chars | LOW-MED (wants real data) |
| 8 | Expert Systems with Applications | Elsevier | Q1/Q2 rule (verify) | USD 3,040–3,630 (conflict) | `elsarticle` + `model5-names` + `apalike` | LOW-MED |

Recommended order: TMLR, then DSS, EJOR, SAT, Agricultural Systems, and IEEE Access as the fallback. Agricultural-economics journals (AJAE, ERAE, Food Policy) expect real farmer data and are a poor fit.

## Before submission
* Fill the authors, CRediT, funding and AI statement.
* Add the statement "no human participants, no personal data; synthetic simulation".
* Archive seeds and configs with a DOI.
* Check every reference.

* `authors.tex` and `SUBMIT_FIRST.md` (in each zip): the author block lives only in `authors.tex`; `SUBMIT_FIRST.md` lists every placeholder still in `main.tex` and `refs.bib` (author details, journal, funding, repository URL, dataset access dates, competing-interest statement) and is regenerated at each build.

## Rework 2026-12-06
Added Section 5.4 (real-reward replay): `cropdss/exp_ope_real.py`, config `configs/paper4/ope_real_yield.yaml`, run record `results/ope_real_s0_82223911_85a7016c`, Table `tab:real`. Rewards are real UPAg district yields (relative to each crop's training-year median); the logging policy is still simulated and there are no prices, costs or farmer decisions, so the paper calls everything simulation evidence. The UPAg CSV is not committed (`data/external/`); its hash is in the run record. Table names, URL, licence and access date for the UPAg file are still placeholders in the data statement.
