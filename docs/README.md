# docs/

| File | What it is |
|---|---|
| `01_audit_research_level.md` | Is the current work a research-level problem? Evidence from the repo. |
| `02_roadmap_and_papers.md` | Reframing + six-paper plan and blocking decisions. |
| `03_code_review.md` | Code review of `KG-Hybrid/src` (19 findings). |
| `04_system_design.md` | Target system: conformal, knowledge-filtered, risk-aware recommender + experiment platform. |
| `05_sprint_plan.md` | Sprint 0–3 in detail, 4–8 outline. |
| `06_architecture_decisions.md` | ADR-001…007 (all Proposed). |
| `07_testing_strategy.md` | Test pyramid, ML-specific tests, CI, what can't be tested yet. |
| `08_design_system.md` | UI/figure design system proposal (needs farmer research). |
| `09_debug_report_scaler_mismatch.md` | Root cause + fix of the missing-scaler bug. |
| `10_paper3_conformal_results.md` | First Paper 3 results: conformal crop sets under missing sensors (and two artefacts fixed). |
| `11_paper_goals.md` | Falsifiable goals, evidence, status, kill criteria and blockers for all six papers (living). |
| `12_paper2_knowledge_results.md` | First Paper 2 results: does crop-requirement knowledge help? (and a corrected audit bug). |
| `13_tech_debt.md` | Tech-debt audit: scored items, what was fixed, what is deferred or blocked. |
| `14_paper3_improvement_results.md` | Paper 3 improvement: masked training x conformal calibration methods, mask-conditional diagnostics, generalisation check. |
| `15_paper4_and_bandit_synthetic_results.md` | Paper 4 on a synthetic economy (mean–CVaR inside the conformal set) and safe bandit continual learning. |
| `17_real_manipur_apy_results.md` | First real-data results: Manipur DES/UPAg panel audit (carry-forward, cross-source gaps) and conformal yield intervals under shift. |
| `18_paper6_federated_real_groundwork.md` | Paper 6 groundwork: numpy federated learning with the nine Manipur districts as natural clients (real data); honest null vs persistence. |
| `19_paper6_privacy_groundwork.md` | Paper 6 privacy: client-level DP-FedAvg with an RDP accountant and a membership audit with positive control (real data). |
| `20_paper5_explanations_kernel.md` | Paper 5 computational kernel: exact-additive Shapley, faithfulness, bound-respecting counterfactuals and verified explanation records (Kaggle audit). |
| `21_paper3_mask_shift_abstention_augmentation.md` | Paper 3 extras: mask-shift weighted conformal baseline, abstention curves vs non-conformal scores, masked-training range ablation, exact-pattern Mondrian, label-dependent-mask stress test. |
| `22_paper4_propensity_drift_compliance.md` | Paper 4 extras (synthetic): estimated-propensity OPE, price drift with discounted bandit, farmer compliance, cost-error rank stability. |
| `23_paper6_national_federation_and_subsampled_dp.md` | Paper 6 extras: ~630 district clients, client sampling, subsampled-Gaussian DP accountant and DP-FedAvg at several epsilons, transfer to Manipur. |
| `24_paper5_real_model_explanations_and_feasibility.md` | Paper 5 extras: explanation audit on the real Manipur yield model, support-constrained counterfactuals. |
| `25_user_study_protocol.md` | Draft user-study protocol for Paper 5 (design, measures, power, ethics checklist); nothing has been run. |
| `28_paper3_real_sensor_ecoirrigate.md` | Paper 3 on REAL IoT sensor data (EcoIrrigate Kolkata): dataset audit, conformal moisture forecasts under simulated dropout, temporal-drift failure, adaptive conformal. |
| `29_paper3_drift_aware_conformal.md` | Paper 3 on real sensor data: recency-weighted conformal and quantile tracker vs ACI; the tracker is 38 % narrower at the same coverage; honest limits. |
| `30_paper6_beating_persistence.md` | Paper 6: baseline-and-fixes ladder at five rolling origins; the calendar-year feature was the cause of the earlier loss; robust loss + shrinkage +6 %, boosting +11 % (central); federated/DP results without year. |
| `31_papers1_2_kaggle_forensics.md` | Papers 1-2: forensic test of the Kaggle table; all class information sits in per-class marginals; independent-uniform generator reproduces 99.5 %. |
| `32_paper5_roar_faithfulness.md` | Paper 5: ROAR/KAR retraining check; local TreeSHAP beats global order on the Kaggle table (KAR top-1 0.72 vs 0.32), ties on the yield panel. |
| `33_paper5_tamper_and_remaining_work.md` | Paper 5: tamper-detection experiment (arithmetic verifier misses sum-preserving attribution edits; recomputation catches them) and the per-paper remaining-work table with rough progress percentages. |
| `34_paper6_oneshot_dp_release.md` | Paper 6: one-shot DP release of clipped ridge sufficient statistics with a noise-aware ridge; beats persistence at eps >= 4 once shrunk, where DP-FedAvg did not; regularisation vs privacy cost separated by noiseless controls. |
| `35_papers1_2_knowledge_controls.md` | Papers 1-2: range-matched and jittered controls, a synthetic positive control, and five knowledge encodings under one protocol; the null survives, the positive control shows the harness can detect a benefit. |
| `36_papers1_2_second_benchmark.md` | Papers 1-2: second benchmark (soil + seasonal-weather table, 12 crops, 16 sites): best accuracy 50.8 % random / 39.6 % leave-site-out, weather columns only re-identify the site. |
| `37_paper3_scores_trackers_decisions.md` | Paper 3 (real sensors): normalised / CQR scores help the unlearned forecaster only; aggregated trackers do not beat a single tracker; decision layer shows intervals pay off when misses cost >= 5x a false alarm. |
| `38_paper4_drift_compliance_cvar_ope.md` | Paper 4: discounting vs sliding window with a stationary control, compliance with a hidden confounder (taken-arm vs ITT learning, crossover only at strong confounding), Switch-DR / DR-OS repair the boosted-propensity failure, CVaR off-policy evaluation. |
| `39_paper5_cf_comparators_ground_truth_categorical.md` | Paper 5: counterfactual comparators (greedy / nearest example / Growing Spheres), exact-Shapley ground-truth attribution benchmark, categorical-aware attribution (the integer-code concern is not supported). |
| `40_paper6_clip_audit_pooling_fixed_size.md` | Paper 6: privately found clip norm (free at eps >= 4, breaks at eps 1), canary audit of the release (detects injected bugs at eps <= 4, cannot resolve eps 16), state-level partial pooling (helps non-privately, loses privately), fixed-size cohorts without amplification (4-9x noise). |
| `41_paper4_change_detector_cvar_intervals.md` | Paper 4: CUSUM change detector for the forgetting rate (does not beat a fixed discount; false alarms), season-clustered bootstrap intervals for CVaR OPE (under-cover, 0.65-0.90). |
| `26_code_verification_issues.md` | Code audit: every issue found, fixed (with test/rerun), mitigated or open. |
| `27_novelty_and_remaining_work_per_paper.md` | Per paper: results vs published, novelty (provisional), risks, what remains (owner vs buildable); claims retracted this session. |
| `16_status_and_next_steps.md` | **Current plan:** status of every paper and manuscript as of 2026-12-02, numbering map, submission checklist, next steps. |
| `research/reports/…` | Deep-research report (citations **unverified**, see its Appendix A). |
| `research/research_notes/…` | The underlying notes for each research report. |
| `../paper/` | LaTeX sources: the audit + negative-result paper (`paper/main.tex`) and the revised KG-Hybrid manuscript (`paper/kg_hybrid/`). |
| `../paper3/` | **Paper 3 manuscript** (real-sensor conformal study), elsarticle author-year; `make_assets.py` reads `sensor_conformal`, `sensor_drift`, `sensor_scores`, refuses dirty-tree records and asserts every quoted claim. Compiles with TeX Live 2023. README lists 8 target journals. |
| `44_farmer_app.md` | Farmer-facing PWA (12 languages, voice, offline): design, what it does and refuses to claim, privacy, translation gate, what the owner must supply. Code in `../app/`. |
| `45_twin_robustness.md` | Paper 7 robustness study: paired bootstrap, extra baselines, conformal cap diagnostics and coverage reconciliation, sensitivity, sensor-artefact checks, correction of the earlier noise diagnosis, and the ablations not run. |
| `46_farmer_factor_audit.md` | Audit of Paper 7 and the app: mistakes fixed, farmer factors covered and missed, what was added (soil classes, irrigation helper, event-log and sensor-health tools) and what still blocks real use. |
| `47_project_status_and_next_steps.md` | **Current status of every deliverable, caveats that must travel with claims, and prioritised next steps** (needs owner/data vs doable here). Supersedes `16`. |
| `48_real_data_and_expert_validation_audit.md` | Per-paper check of the two criticisms (no real multi-location field data with N, P, K, rainfall, humidity; no expert validation), the real Kerala / Tamil Nadu / Manipur weather results, and what is still missing. |
| `49_field_data_collection_protocol.md` | Draft protocol for a multi-location field campaign (what to measure, QC, ethics) with the schema in `cropdss/field_data.py`. |
| `50_expert_validation_protocol.md` | Draft protocol for blind expert review of the advisor and an assumption register (`templates/assumption_register.csv`); tooling in `cropdss/expert.py`. |
| `51_soil_covariates_and_validation_status.md` | Modelled SoilGrids covariates (pH, total N, organic C, clay, sand; no P or K), the four-arm yield results, the Tamil Nadu cotton artefact screen, expert acceptance criteria, and what still needs the owner (measured N-P-K, expert panel, translations, cut-point verification). |
| `52_farmer_app_system_design.md` | System design of the farmer app: requirements, components, data flow, data model, API, privacy (DPDP), scaling path, failure modes, trade-offs. Location-based climate, farmer accounts and fields with land types. |
| `../paper7/` | **Paper 7 manuscript**: replay-evaluated digital-shadow prototype for soil moisture (the twin loses to persistence; a learned median forecaster wins at 6 h only; robustness study in `45_twin_robustness.md`); plan and status in `43_factor_gap_plan_and_status.md`. |
| `../paper4/`, `../paper5/`, `../paper6/` | **Papers 4, 5 and 6 manuscripts**, same elsarticle format and generator pattern (8, 5 and 4 run records); each README lists novelty, status and 8 target journals with format notes. All compile. |
| `../submission/` | **One zip per paper** (Papers 2-6: LaTeX, refs.bib, highlights, tables, figures, README with venues, compiled PDF, .bbl, `supplementary/` with generator, run records, configs and the venue report), rebuilt by `scripts/build_submission_zips.sh`; `submission/README.md` summarises status and novelty. |
| `research/reports/Journal formats for crop AI papers.md` | Venue and format research for all six papers, incl. the "Amrita journals" interpretation (snippet-level evidence). |
