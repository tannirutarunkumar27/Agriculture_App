# paper6/ — Private district yield forecasting across Indian districts

The paper covers beating persistence, a one-shot DP release of ridge statistics, and an audit of what the privacy guarantee costs. Data: DES district crop statistics, 2008–2018, with about 500–630 districts as simulated clients. The federation is simulated, and no weather or remote-sensing covariates are used.

**Rework (2026-12):** added a threat-model section (`sec:threat`: why public aggregates stand in for private records, adversary, what is and is not protected, accounting table `tab:accounting`) and a baselines section (`sec:baselines`, `tab:baselines`). The new local-only shrunk baseline (added to `cropdss/exp_federated_national.py`, record `federated_national_s0_a8bc40b1_4e8c1c0b` regenerated from a clean tree, every earlier number unchanged) is an honest negative: a district that shares nothing gains about as much as the private releases (ahead of all of them at origin 2014), so the paper no longer implies federation is needed on this panel.

## Files
* `main.tex` is in Elsevier `elsarticle` format, `[preprint,12pt,authoryear]`, with highlights, keywords, line numbers, `elsarticle-harv` references and declarations.
* `GUIDE.md`: every formula (copied from `main.tex`), figure and table with its purpose and how to read it. Written by `scripts/build_paper_guides.py` and checked by `tests/test_paper_guides.py`, so it cannot go stale.
* `refs.bib`: checked against Crossref/OpenAlex on 2026-12-06 (`docs/42_reference_verification_report.md`); the Durrant year (now 2022) and the Cowlishaw title and authors were corrected. Dwork & Roth volume/pages and the Mironov CSF and NeurIPS page ranges are still unverified, and the DES/UPAg entry needs table names, URL, licence and access date.
* `make_assets.py`: run `python3 paper6/make_assets.py` from the repo root. It reads `yield_baselines`, `federated_national` (no calendar year), `oneshot_dp`, `paper6_more` and the canary-only re-run `paper6_more_s0_7bdaecc9` (made after the audit bound was tightened to 95% joint, docs/26 G1), and refuses dirty-tree records. It writes 9 tables, 2 figures and `macros.tex`, and stops if any of its 27 quoted claims stops being true.
  Writing it caught one wrong number in docs/34: without the noise-aware ridge the loss is −16% to −1527%, not −22% to −1527%.
* Compiled with TeX Live 2023 without errors or undefined references.

## Novelty (provisional, "to our knowledge")
1. A persistence-first protocol on about 600 natural government-defined clients, with five rolling origins and ex-ante metrics. It shows that a calendar-year feature, not the data, made learned models lose.
2. A one-shot client-level DP release of ridge sufficient statistics with a noise-aware ridge and noiseless controls. It beats DP-FedAvg at ε ≥ 4 and needs no sampling assumption.
3. Accounting checks that are usually skipped: charging the clip norm with a private quantile, a canary audit with injected bugs, and fixed-size cohorts accounted without amplification.
4. A negative result: private state-level partial pooling.

## Implementation status
Done: every experiment in the manuscript.

Not possible without your input:
* weather/NDVI covariates (download script provided; hosts blocked here);
* a real federation or farm-level data for a stronger threat model;
* a federated version of the boosted model;
* DP-FTRL and adaptive clipping as comparators;
* a private standardisation step;
* the DES table citation details.

## Target journals (snippet-level evidence; verify each Guide for Authors)
On "Amrita journals", see `paper3/README.md`.

| # | Journal | Publisher | Amrita link | OA / APC (snippet) | Template / references | Fit |
|---|---|---|---|---|---|---|
| 1 | TMLR | OpenReview | Scopus status unverified (may fall outside a Q1/Q2 rule) | No fee [unverified] | `tmlr.sty` mandatory | HIGH ("modest contribution" clause) |
| 2 | Artificial Intelligence in Agriculture | KeAi | Agri-AI, fully OA | USD 1,100 + VAT vs 900 (conflict) | `elsarticle` likely accepted [unverified] | HIGH on scope |
| 3 | Smart Agricultural Technology | Elsevier | Amrita authors published here | Fully OA, USD 1,800 | `elsarticle` (this file as is) | HIGH-MED |
| 4 | Journal of Privacy and Confidentiality | journalprivacyconfidentiality.org | — | Diamond OA (DOAJ) | `jpc.cls`; abstract ≤300 words | MED-HIGH (check that the journal is still active) |
| 5 | Computers and Electronics in Agriculture | Elsevier | Q1/Q2 rule (verify) | Hybrid, about USD 3,870 | `elsarticle`; highlights ≤85 chars | MED (FL+DP precedent, novelty bar) |
| 6 | IEEE Access | IEEE | IEEE–Amrita OA agreement listed | USD 2,075 | IEEE Access template | MED |
| 7 | Expert Systems with Applications | Elsevier | Q1/Q2 rule (verify) | USD 3,040–3,630 (conflict) | `model5-names` + `apalike` | LOW-MED |
| 8 | Future Generation Computer Systems | Elsevier | Q1/Q2 rule (verify) | Optional OA about USD 3,200 (stale) | `elsarticle` | LOW-MED |

Recommended order: TMLR, then AIA or SAT, then CEA (only if the privacy-accounting and audit contribution leads), then JPC, then IEEE Access.

## Before submission
* The data statement must cite DES: portal, table, years and access date.
* The ethics wording should say that only public aggregated statistics are used, the federation is simulated, and the canary audit gives an empirical lower bound, not a certificate.
* Fill the authors, CRediT and AI statement, and check every reference.

* `authors.tex` and `SUBMIT_FIRST.md` (in each zip): the author block lives only in `authors.tex`; `SUBMIT_FIRST.md` lists every placeholder still in `main.tex` and `refs.bib` (author details, journal, funding, repository URL, dataset access dates, competing-interest statement) and is regenerated at each build.
