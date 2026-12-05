# 33 — Paper 5 tamper detection; remaining work per paper after the CI repair

## Part A — tamper-detection experiment (Paper 5)
Run record `results/tamper_s0_6895de1f_4a7d3874/` (clean tree, git `4988df4`; Kaggle table, xgboost_small, 3 repeats × 25 records, 40 permutations). Code `cropdss/exp_tamper.py`, verifier hardening in `cropdss/explain.py` (`record_digest`, `verify_record` with attribution recompute, conformal-set recompute, anchored digest). Cells are detection rates; `clean` rows are false-positive rates.

| scenario | v0 (arithmetic checks only) | recompute attribution | + conformal recompute | anchored digest |
|---|---|---|---|---|
| clean records (false positives) | 0.00 | 0.00 | 0.00 | 0.00 |
| edit input / recommended crop / probability | 1.00 | 1.00 | 1.00 | 1.00 |
| scale attributions | 1.00 | 1.00 | 1.00 | 1.00 |
| **swap two attributions / shift attribution mass (sum preserved)** | **0.00** | 1.00 | 1.00 | 1.00 |
| drop the changing counterfactual | 1.00 | 1.00 | 1.00 | 1.00 |
| nudge a counterfactual (still valid) | 0.65 | 0.65 | 0.65 | 1.00 |

Reading: the original arithmetic verifier misses any attribution edit that preserves the sum (0 of 75 swaps and 0 of 75 shifts caught); recomputing the seeded Shapley values closes that hole at tolerance 1e-9. `cf_nudge` at 0.65 means about 35 % of nudged counterfactuals stay valid and so are not detectable by validity checks. The "anchored" column is trivially 1.00: it compares against an externally stored digest, so any change is caught by construction. Verification assumes the verifier has the model and background data; it proves the record is consistent with them, not that the explanation is faithful or useful (that is docs/32).

## Part B — what remains per paper (my judgement; "done" = checklist items completed / items planned, equal weights, so the percentages are rough progress markers, not measurements)
| paper | done | remaining (buildable here) | blocked on inputs from you / outside |
|---|---|---|---|
| 1+2 knowledge / audit, Kaggle table | ~85 % (buildable items complete: docs/35, docs/36, forensics docs/31, paper rebuilt with them; the LaTeX has not been compiled here, no TeX installation) | nothing buildable; compile in Overleaf and proofread | verified citations (unverified items are marked), agronomist review of the priors, provenance and licence of the second table |
| 3 conformal under missing data + real sensor | ~85 % (scores, trackers and decision layer done: docs/37) | nothing buildable beyond a second season; compile the paper section | raw sensor export with real gaps, a full-season series, rain/irrigation logs |
| 4 economics / bandits / OPE | ~82 % (forgetting rules with stationary control, hidden-confounder compliance, Switch-DR/DR-OS, CVaR OPE done: docs/38) | change detector for the forgetting rate, CVaR OPE intervals, OBP cross-check of the estimators | real prices and input costs, real farmer response data, a randomised nudge to identify compliance effects |
| 5 verifiable explanations | ~85 % (counterfactual comparators, ground-truth attribution benchmark, categorical-aware attribution done: docs/39) | DiCE in an environment where it imports, margin-aware counterfactuals, per-category attribution | the human user study and ethics approval, agronomist actionability table |
| 6 federated + DP yield | ~85 % (charged clip, canary audit, partial pooling, fixed-size accounting done: docs/40) | DP-FTRL and adaptive-clipping comparators, private standardisation, region-level pooling, longer audit | weather / NDVI covariates, a real federation |

Since the previous update: Paper 5 +tamper experiment (done), Paper 6 +one-shot DP release (docs/34). Journal-ready status needs the blocked items; do not describe any paper as complete while they are open.

**Update (Papers 1+2 completed):** range-matched and jittered controls, a synthetic positive control and a five-encoding comparison (docs/35), a second benchmark (docs/36) and the rebuilt audit paper (`paper/main.tex`: forensics paragraph, second-benchmark subsection, controls subsection, seven run records in `make_assets.py`) are done. The remaining ~15 % of Papers 1+2 is blocked on inputs that only the owner can supply.

**Update (Paper 3 completed):** normalised and CQR scores with mask features, bounded / aggregated / SF-OGD trackers and the decision layer are in docs/37. The remaining ~15 % needs real raw data (gaps, a full season, rain and irrigation logs).
