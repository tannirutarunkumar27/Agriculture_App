# results/

Each folder is one experiment run: `<experiment>_s<seed>_<config-hash>_<data-hash>/metrics.json`, written by
`python -m cropdss.run <config>` (see `configs/`). The file records `git_sha`, `git_dirty`, `data_hash`, the full
config, the seed and every metric; **papers must quote numbers only from these files** (`docs/06_architecture_decisions.md` ADR-004).

| Folder prefix | Config | What it is | Write-up |
|---|---|---|---|
| `kaggle_audit_*` | `configs/paper1/kaggle_sanity.yaml` | Repeated-CV audit of the Kaggle table | `docs/01_audit_research_level.md` §2.1b |
| `agrifield_audit_*` | `configs/paper1/agrifield_audit.yaml` | Structure / label audit of AgriField-Manipur | `docs/01_audit_research_level.md` §2.1c |
| `conformal_kaggle_*` | `configs/paper3/conformal_kaggle.yaml` | First-pass conformal sets under missing inputs | `docs/10_paper3_conformal_results.md` |
| `knowledge_kaggle_*` | `configs/paper2/knowledge_kaggle.yaml` | Does crop-requirement knowledge help? | `docs/12_paper2_knowledge_results.md` |
| `missing_conformal_*` | `configs/paper3/missing_models_kaggle.yaml` | Model-side missing-value handling x conformal calibration | `docs/14_paper3_improvement_results.md` |
| `missing_conformal_*` (calibration-size ablation) | `configs/paper3/missing_calsize_{55,110,275}.yaml` | Same grid, XGBoost only, calibration set subsampled to 55/110/275 rows (`cal_size` in the record's config) | `docs/14_paper3_improvement_results.md` Result 4 |

*The 110- and 275-row ablation records show `git_dirty: true` only because the previous run's output folder was still untracked when they started; code and configs were identical (same `git_sha`).*
| `economics_synthetic_*` | `configs/paper4/economics_synthetic.yaml` | Synthetic economy: mean–CVaR ranking in the conformal set vs accuracy-only advice | `docs/15_paper4_and_bandit_synthetic_results.md` |
| `bandit_synthetic_*` | `configs/paper4/bandit_synthetic.yaml` | Synthetic delayed-feedback bandit, with/without conformal-set restriction | `docs/15_paper4_and_bandit_synthetic_results.md` |
| `shift_panel_*` | `configs/paper3/shift_agrifield.yaml` | Conformal sets under spatial/temporal shift on the simulated AgriField panel | `docs/14_paper3_improvement_results.md` Result 5 |
| `ope_synthetic_*` | `configs/paper4/ope_synthetic.yaml` | Synthetic off-policy evaluation: estimator bias/RMSE, coverage, ESS, positivity gap | `docs/15_paper4_and_bandit_synthetic_results.md` Study C |
| `apy_forecast_*` | `configs/real/apy_manipur.yaml` | REAL Manipur DES/UPAg panel: data audit and conformal yield intervals under spatial/temporal shift (CSV not committed) | `docs/17_real_manipur_apy_results.md` |
| `federated_apy_*` | `configs/real/federated_apy.yaml` | REAL Manipur panel, nine districts as natural clients: local / central / FedAvg / FedProx / personalised vs persistence | `docs/18_paper6_federated_real_groundwork.md` |
| `privacy_apy_*` | `configs/real/privacy_apy.yaml` | REAL panel: DP-FedAvg (RDP accounting) and loss-threshold membership audit with positive control | `docs/19_paper6_privacy_groundwork.md` |
| `explain_kaggle_*` | `configs/paper5/explain_kaggle.yaml` | Explanation audit: faithfulness, stability, counterfactuals, record verification (Kaggle XGBoost) | `docs/20_paper5_explanations_kernel.md` |
| `missing_extras_*` | `configs/paper3/missing_extras_kaggle.yaml` | Mask-shift weighted conformal, abstention, masked-training range, exact-pattern Mondrian, label-dependent-mask stress (Kaggle XGBoost) | `docs/21_paper3_mask_shift_abstention_augmentation.md` |
| `paper4_extras_*` | `configs/paper4/paper4_extras.yaml` | Estimated-propensity OPE, price drift, compliance, cost-rank stability (synthetic) | `docs/22_paper4_propensity_drift_compliance.md` |
| `federated_national_*` | `configs/real/federated_national.yaml` | National federation (629 districts), sampled DP-FedAvg, Manipur transfer | `docs/23_paper6_national_federation_and_subsampled_dp.md` |
| `sensor_conformal_*` | `configs/paper3/sensor_conformal_kolkata.yaml` | REAL EcoIrrigate Kolkata sensor data: conformal 6-h moisture forecast under simulated dropout, temporal + cross-farm split, ACI (CSV not committed) | `docs/28_paper3_real_sensor_ecoirrigate.md` |
| `sensor_drift_*` | `configs/paper3/sensor_drift_kolkata.yaml` | Paper 3 on the same EcoIrrigate data: drift-aware conformal (recency-weighted calibration, quantile tracker) vs static and ACI on the April stream with a 6-h label delay; width vs hindsight oracle (docs/29). Record `sensor_drift_s0_f64a7d51_e3feb1a6` (git 1fbd8e4, clean). |
| `kaggle_forensics_*` | `configs/paper1/kaggle_forensics.yaml` | Papers 1-2: within-class permutation null, within-class correlations (Holm), marginal shapes, generator nulls on the Kaggle table (docs/31). Record `kaggle_forensics_s0_f428d3fb_4a7d3874` (git b9927ca, clean). |
| `roar_*` | `configs/paper5/roar.yaml` | Paper 5: ROAR/KAR retraining check of local TreeSHAP vs global importance vs random on the Kaggle table and the DES yield panel (docs/32). Record `roar_s0_5e8ad7f2_ed4b23b2` (git 577f58a, clean). |
| `tamper_*` | `configs/paper5/tamper.yaml` | Paper 5: tamper-detection rates of the record verifier (docs/33). Record `tamper_s0_6895de1f_4a7d3874` (git 4988df4, clean). |
| `oneshot_dp_*` | `configs/real/oneshot_dp.yaml` | Paper 6: one-shot DP release of clipped ridge statistics vs DP-FedAvg, with noiseless controls (docs/34). Record `oneshot_dp_s0_76d07083_4e8c1c0b` (git c8e7ada, clean). |
| `knowledge_controls_*` | `configs/paper2/knowledge_controls.yaml` | Papers 1-2: range-matched / jittered controls, synthetic positive control, five knowledge encodings (docs/35). Record `knowledge_controls_s0_dcff7cb6_92891350` (git 6bf62c9, clean). |
| `second_benchmark_*` | `configs/paper1/second_benchmark.yaml` | Papers 1-2: second benchmark table - random vs leave-site-out, feature groups, within-site permutation null (docs/36). Record `second_benchmark_s0_223ad546_16f4abb3` (git 1f85e1c, clean). |
| `sensor_scores_*` | `configs/paper3/sensor_scores_kolkata.yaml` | Paper 3 (real sensors): normalised and CQR scores with mask features, bounded / aggregated / SF-OGD trackers, decision layer (docs/37). Record `sensor_scores_s0_f3d561e4_e3feb1a6` (git 4fef219, clean). |
| `paper4_more_*` | `configs/paper4/paper4_more.yaml`, `configs/paper4/paper4_confounded_strong.yaml` | Paper 4: discount vs sliding-window forgetting with a stationary control, hidden-confounder compliance (taken vs ITT), Switch-DR / DR-OS, CVaR OPE (docs/38). Records `paper4_more_s0_24f6eeb2_e3b0c442` (git bd3356f, clean) and `paper4_more_s0_a798ed69_e3b0c442` (git 892c55f, clean; hid 2 and 4). |
| `paper4_more_*` (detector) | `configs/paper4/paper4_detector.yaml` | Paper 4: CUSUM change detector and bootstrap intervals for CVaR OPE (docs/41). Record `paper4_more_s0_11c0e0fe_e3b0c442` (git 509bbe7, clean). |
| `paper5_more_*` | `configs/paper5/paper5_more.yaml` | Paper 5: counterfactual comparators, ground-truth attribution benchmark with exact Shapley references, categorical-aware attribution (docs/39). Record `paper5_more_s0_ad3c169e_ed4b23b2` (git 98a0e7b, clean). |
| `paper6_more_*` | `configs/real/paper6_more.yaml` | Paper 6: charged / public clip norm, canary audit, state-level partial pooling, fixed-size cohort accounting (docs/40). Record `paper6_more_s0_fabe0180_4e8c1c0b` (git 636bf55, clean). |
| `yield_baselines_*` | `configs/real/yield_baselines.yaml` | Paper 6: ladder of baselines and fixes vs persistence at five rolling origins on the DES national panel (docs/30). Record `yield_baselines_s0_a9746554_4e8c1c0b` (git 4c91052, clean). |
| `federated_national_*` (no-year) | `configs/real/federated_national_noyear.yaml` | Paper 6: national federation + DP without the calendar-year feature (docs/30). Record `federated_national_s0_a8bc40b1_4e8c1c0b` (git 708b54f, clean). Supplements `federated_national_s0_307897f2_4e8c1c0b` (with year). |
| `explain_real_*` | `configs/paper5/explain_real.yaml` | Real Manipur yield-model explanation audit; support-constrained counterfactuals | `docs/24_paper5_real_model_explanations_and_feasibility.md` |

Reproduce a run: `pip install -r requirements-lock.txt`, then `python -m cropdss.run configs/<paper>/<name>.yaml`
(`knowledge_kaggle` also needs `data/external/ecocrop.rds`, fetched with `cropdss.ecocrop.fetch`; the table is not committed).
Re-running writes to the same folder when config and data are unchanged. `git_dirty: false` means no tracked CODE file differed from HEAD when the record was written (files under `results/` are ignored, so a rerun is not flagged by the previous run's output).

**Superseded records (removed from the tree, still in git history):** `missing_extras_s0_6ebe3058_4a7d3874` (wrapper ran 3 of 5 parts), `paper4_extras_s0_ae84722d_e3b0c442` (no flexible-propensity / menu / price-only arms). `federated_national_*` and `explain_real_*` were rerun in place after the ex-ante metric and validation-year importance fixes; earlier commits hold the older numbers.
| `paper6_more_*` (canary only) | `configs/real/paper6_canary.yaml` | Paper 6 canary audit re-run with the Clopper-Pearson limits at alpha/2 each (95 % joint, docs/26 G1). Record `paper6_more_s0_7bdaecc9_4e8c1c0b` (git 4ec73ea, clean) supersedes the canary part of `paper6_more_s0_fabe0180_4e8c1c0b`; that record's other three parts stand. | `docs/40_paper6_clip_audit_pooling_fixed_size.md` §2 |
