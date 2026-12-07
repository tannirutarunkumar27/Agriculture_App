# Submission packages

Each zip contains `main.tex`, `refs.bib`, `GUIDE.md` (every formula, figure and table of the paper with its purpose and how to read it), `highlights.txt`, `generated/` (tables and number macros), `figures/`, a README (novelty, status, 7–8 target journals with format notes, and a pre-submission checklist), the compiled `main.pdf` and `main.bbl`, and `supplementary/` (the generator `make_assets.py`, the run records every number comes from, their configs, and the venue/format research report). Rebuild with `scripts/build_submission_zips.sh` (needs TeX Live with `elsarticle`); the generators are `paperN/make_assets.py`.

| Zip | Paper | Format | First venue (alternatives in its README) |
|---|---|---|---|
| `paper2_audit_negative_result.zip` | **Paper 2 (yours):** benchmark audit + negative result for agronomic knowledge priors | neutral `article`, numeric (port to the target template) | TMLR (AIA if Scopus Q1/Q2 is needed) |
| `paper3_conformal_soil_moisture.zip` | Conformal intervals for soil moisture under sensor dropout and drift | `elsarticle`, author-year | Smart Agricultural Technology |
| `paper4_bandits_ope.zip` | Feasibility sets, safe bandits, off-policy evaluation (simulation) | `elsarticle`, author-year | TMLR (DSS / EJOR / SAT) |
| `paper5_verifiable_explanations.zip` | Verifiable explanations, counterfactuals, tamper detection | `elsarticle`, author-year | AIA / ESWA / Neural Computing and Applications |
| `paper6_federated_dp_yield.zip` | Federated + DP district yield forecasting | `elsarticle`, author-year | TMLR (AIA / SAT) |
| `paper7_digital_twin_soil_moisture.zip` | Replay-evaluated digital shadow for soil moisture: the twin loses to persistence; a learned median forecaster wins at 6 h only (`docs/45`) | `elsarticle` (see its README) | Venue not yet chosen; check Guides for Authors |
| `crop_advisor_app.zip` | Farmer app (PWA + API, 12 languages) and the `cropdss` code it needs; not a paper | n/a | n/a |

Numbering follows `docs/16` §1: **Paper 1** is your KG-Hybrid Springer Nature manuscript (`paper/kg_hybrid/`, `sn-jnl` template; its figures and `sn-bibliography.bib` live in your Overleaf, so it cannot be built here and has no zip in this folder), **Paper 2** is the audit paper above, and Papers 3-6 are the elsarticle manuscripts.

## Status (honest)
* **Real-world data and expert validation (all papers):** none of these papers uses field-measured N, P, K, rainfall and humidity from several locations, and no expert review has been run. Each manuscript now says so in its limitations; the tooling and protocols to close both gaps are in `docs/48`-`docs/50`.
* **Implementation:** every experiment quoted in each manuscript is done. Each number comes from committed clean-tree run records, and the generators stop if a quoted claim stops being true.
* **What is not done:** the items below need outside input; they are listed per paper in each README.
  * Papers 1+2: a literature census and a second real dataset.
  * Paper 3: sensor exports with real gaps.
  * Paper 4: real prices and logged advice data.
  * Paper 5: an ethics-approved user study.
  * Paper 6: covariates and a real federation.
  None of these papers should be described as field-validated.
* **Novelty:** provisional and "to our knowledge". The contributions are protocols, controls, audits and honest negative results, not new state-of-the-art accuracy. Re-run the novelty search against Scopus/Web of Science before submission.
* **References:** checked against Crossref/OpenAlex/DataCite on 2026-12-06 (see `docs/42_reference_verification_report.md`); three wrong titles were corrected and one year fixed. arXiv-only entries are not checkable for pages/year, and the Kaggle, EcoCrop and DES/UPAg entries need your year, edition and access date.
* **Journal facts:** APCs, limits and indexing are snippet-level. No Guide for Authors page could be opened; check each one.
* **"Amrita journals":** no Amrita-owned journal fits these papers. The lists favour Scopus-indexed journals that Amrita funds or has OA agreements with (IEEE, Springer Nature), or where Amrita authors already publish (Smart Agricultural Technology).
* **Placeholders:** the author block, CRediT, funding, competing interests and the generative-AI statement are placeholders for the authors.

## Before you upload
Every zip except Paper 1 compiles as it is, but contains `[...]` fields only the authors can fill. Open `SUBMIT_FIRST.md` inside the zip: it lists each one. The author block is `authors.tex`. Paper 1 is source-only (see its README).
