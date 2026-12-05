# Submission packages

Each zip contains `main.tex`, `refs.bib`, `generated/` (tables and number macros), `figures/`, a README (novelty, status, 7–8 target journals with format notes, and a pre-submission checklist), the compiled `main.pdf` and `main.bbl`. Rebuild with `scripts/build_submission_zips.sh` (needs TeX Live with `elsarticle`); the generators are `paperN/make_assets.py`.

| Zip | Paper | Format | First venue (alternatives in its README) |
|---|---|---|---|
| `paper1_2_benchmark_audit.zip` | Benchmark audit + negative result for agronomic knowledge priors | neutral `article`, numeric | TMLR (AIA if Scopus Q1/Q2 is needed) |
| `paper3_conformal_soil_moisture.zip` | Conformal intervals for soil moisture under sensor dropout and drift | `elsarticle`, author-year | Smart Agricultural Technology |
| `paper4_bandits_ope.zip` | Feasibility sets, safe bandits, off-policy evaluation (simulation) | `elsarticle`, author-year | TMLR (DSS / EJOR / SAT) |
| `paper5_verifiable_explanations.zip` | Verifiable explanations, counterfactuals, tamper detection | `elsarticle`, author-year | AIA / ESWA / Neural Computing and Applications |
| `paper6_federated_dp_yield.zip` | Federated + DP district yield forecasting | `elsarticle`, author-year | TMLR (AIA / SAT) |

## Status (honest)
* **Implementation:** every experiment quoted in each manuscript is done. Each number comes from committed clean-tree run records, and the generators stop if a quoted claim stops being true.
* **What is not done:** the items below need outside input; they are listed per paper in each README.
  * Papers 1+2: a literature census and a second real dataset.
  * Paper 3: sensor exports with real gaps.
  * Paper 4: real prices and logged advice data.
  * Paper 5: an ethics-approved user study.
  * Paper 6: covariates and a real federation.
  None of these papers should be described as field-validated.
* **Novelty:** provisional and "to our knowledge". The contributions are protocols, controls, audits and honest negative results, not new state-of-the-art accuracy. Re-run the novelty search against Scopus/Web of Science before submission.
* **References:** volume, page and DOI fields come from search snippets or recollection. Publisher hosts were blocked, so **every entry must be checked at its DOI page.**
* **Journal facts:** APCs, limits and indexing are snippet-level. No Guide for Authors page could be opened; check each one.
* **"Amrita journals":** no Amrita-owned journal fits these papers. The lists favour Scopus-indexed journals that Amrita funds or has OA agreements with (IEEE, Springer Nature), or where Amrita authors already publish (Smart Agricultural Technology).
* **Placeholders:** the author block, CRediT, funding, competing interests and the generative-AI statement are placeholders for the authors.
