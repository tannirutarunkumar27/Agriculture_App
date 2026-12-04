# Status and next steps (current plan, 2026-12-02)

*Branch: `main` (all work is pushed there, authored as the owner only). Evidence is in `results/*/metrics.json` (git SHA, data hash, config, seed).
Test status: 180 tests pass, ruff clean. CI workflow is pushed but has **never run**.*

## 1. Which "paper" is which (three numbering schemes are in use)
| Name used in conversation | Roadmap number (`docs/02`) | What it is | Files |
|---|---|---|---|
| **Paper 1** (the owner's) | none (the legacy model, ADR-001 baseline) | KG-Hybrid Springer Nature manuscript (XGBoost + FT-Transformer + knowledge-biased fusion), revised and humanised | `paper/kg_hybrid/` |
| **Paper 2** (the owner's) | roadmap Papers 1 + 2 combined | Benchmark audit + negative result for independent agronomic knowledge | `paper/` (`main.tex`, `refs.bib`, `figures/`, `generated/`) |
| Paper 3 | roadmap Paper 3 | Conformal crop sets with missing data | `docs/14`, `results/missing_conformal_*`, `results/shift_panel_*` |
| Paper 4 | roadmap Paper 4 | Risk-aware economic ranking + safe continual learning (bandit) | `docs/15`, `results/economics_synthetic_*`, `results/bandit_synthetic_*` |
| Papers 5, 6 | roadmap 5, 6 | Verifiable explanations + farmer study; federated benchmark | not started |

## 2. Where each stands
| Item | Status | What is missing |
|---|---|---|
| KG-Hybrid manuscript | Draft revised; corrections for 9 code/text mismatches; no TODO markers | the five figures and `sn-bibliography.bib` live in the owner's Overleaf; confirm statements in `paper/kg_hybrid/KG_HYBRID_REVISION_NOTES.md` §3; the cv-vs-test gap (92.7 % vs 99 %); retrain with repeated seeds and an input-dependent knowledge mechanism needs torch |
| Audit + negative-result paper | LaTeX draft complete, generated from run records, 44 references from search snippets | compile once; author names, repository URL, competing interests/funding/CRediT; verify every reference at its DOI; read two nearby prior audits (see `docs/research/reports/Paper related work and venue format.md`); port to the venue template |
| Paper 3 | Groundwork, method comparison done: masked training cuts set size 3.96 → 1.16; reference-faithful CP-MDA analogues; calibration-size ablation; shift study | a real dataset with genuine regional/seasonal shift; read the CP-MDA/Fan papers (PDFs unreachable). Done since: mask-shift weighted baseline (analogue), abstention curves, masked-training range ablation (`docs/21`) |
| Paper 4 | Groundwork, **synthetic only**: mean–CVaR in the conformal set; bandit with set-restricted exploration; off-policy evaluation with a support-gap gate | Manipur price/yield/cost data (no cost series exists); real logs. Done since (synthetic): estimated-propensity OPE, price drift, compliance, cost-rank stability (`docs/22`) |
| Paper 5 | Groundwork: computational kernel done (`docs/20`); real-model audit, plausibility-constrained counterfactuals (`docs/24`); user-study toolkit and draft protocol (`docs/25`) | the farmer / extension-officer study itself: ethics route, partners, agronomist review of wording and per-feature actionability |
| Paper 6 | Groundwork on real data (`docs/18`, `docs/19`): numpy federated simulator, nine natural clients, DP-FedAvg with RDP accountant, membership audit; honest null vs persistence | covariates; secure aggregation / Flower (Python 3.12/WSL2); membership audit at scale. Done since: 629-client national federation, sampling-amplified DP accountant, transfer test (`docs/23`) |

## 2b. Real data in hand (2026-12-03)
The owner supplied the DES crop-wise area-production-yield export (1997-2023), the UPAg export (2013-2025) and two Department PDFs. Audit and a first real-data experiment: `docs/17_real_manipur_apy_results.md`. **Still needed** for crop recommendation / Paper 4: weather, soil, elevation, boundaries/crosswalk, prices, MSP, costs (download recipes: `docs/research/reports/Manipur covariates and price download recipes.md`).

## 3. Submission plan (Papers "1" and "2")
* **KG-Hybrid manuscript:** Springer Nature journal, `sn-jnl` template (already in the owner's Overleaf). Before submitting, a reviewer-proof evaluation is advisable: repeated seeds/CV with paired tests, a mechanism that really changes predictions, documented provenance of the knowledge table.
* **Audit + negative-result paper:** first choice TMLR (double-blind, reproducibility in scope; needs its own style file and an evaluation-protocol framing), backup Artificial Intelligence in Agriculture or Smart Agricultural Technology (Elsevier `elsarticle`). All venue metrics and deadlines are unconfirmed (publisher pages were unreachable).
* Both manuscripts carry a generative-AI use declaration that the owner must confirm.

## 4. Owner checklist (nothing here can be done by the assistant)
1. Allow the hosts listed in `docs/research/reports/Top sources for open research inputs.md` (arXiv, DOI, publisher pages) so references and the CP-MDA/Fan papers can be read.
2. Provide: the five KG-Hybrid figures and `sn-bibliography.bib`; author list and affiliations for the audit paper; funding/competing-interest/CRediT statements.
3. Real data: a district-year yield panel, Manipur price/cost series, an agronomist reviewer for the EcoCrop mapping, an ethics route (inputs report §A–§D).
4. Local run of KG-Hybrid with torch (CPU torch 2.15 on Python 3.12, recipe in the inputs report) if the model claims are to be strengthened.
5. Delete the old remote branch `claude/festive-gauss-18ymqe` if you want the Contributors graph to show only you (it still holds Claude-authored commits; `main` is clean).

## 5. Next engineering steps (assistant)
* ~~Off-policy evaluation~~ done (`docs/15` Study C). Next: propensity estimation for logs without recorded propensities, non-stationary bandits, compliance model.
* Implement the input-dependent knowledge mechanism for KG-Hybrid (needs torch to validate) or document the knowledge-biased-fusion framing.
* Convert either manuscript to a chosen venue's template once the venue is fixed.
* ~~Paper 6 groundwork (numpy FedAvg, natural clients)~~ done (`docs/18`). DP-FedAvg + audit done too (`docs/19`). Next: re-run with weather covariates; a larger natural federation.
