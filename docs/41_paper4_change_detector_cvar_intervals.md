# Paper 4 (third batch): a change detector for the forgetting rate, and bootstrap intervals for CVaR off-policy evaluation

Record: `results/paper4_more_s0_11c0e0fe_e3b0c442` (git 509bbe7, clean tree; config `configs/paper4/paper4_detector.yaml`; 20 repeats, 95 % t-intervals over repeats). Synthetic economy only (docs/38 explains what that does and does not support). Code: `_part_detector`, `_part_cvar_ci` in `cropdss/exp_paper4_more.py`; tests `tests/test_paper4_more.py`.

## 1. A CUSUM change detector instead of a fixed forgetting rate
docs/38 found that no fixed forgetting rate wins both when prices drift and when they do not. Here the set-restricted LinUCB monitors its own season-mean absolute prediction error; after 8 burn-in seasons and 10 calibration seasons (after the start and after every reset) a one-sided CUSUM with slack 0.5 on the standardised error raises an alarm at threshold h, and the learner is reset. h = 2, 4, 8 were declared before the run; they were **not** tuned on results. Last-quarter regret (95 % interval), horizon 3000, prices permuted at season 30 ("drift") or not ("stationary"):

| learner | drift: last quarter | drift: post-change quarter | stationary: last quarter | alarms per run (stationary = all false) | alarm after the change (drift) |
|---|---|---|---|---|---|
| no forgetting | 3.88 [3.08, 4.69] | 6.76 | **1.53** [1.36, 1.71] | - | - |
| discount 0.95 | **2.55** [2.07, 3.03] | 5.49 | 2.18 [1.97, 2.38] | - | - |
| oracle reset (knows the change) | 2.30 [1.83, 2.77] | 3.70 | 1.53 | - | - |
| detector h = 2 | 2.93 [2.36, 3.50] | 4.38 [3.66, 5.11] | 2.63 [2.02, 3.25] | 1.25 | 0.65 |
| detector h = 4 | 2.66 [2.13, 3.18] | 5.07 [4.15, 6.00] | 2.15 [1.60, 2.69] | 0.85 | 0.50 |
| detector h = 8 | 3.09 [2.48, 3.70] | 5.64 | 2.03 [1.62, 2.43] | 0.60 | 0.35 |

Reading:
- The detector **does not dominate** a fixed discount. Under drift its last-quarter regret (2.66-3.09) is no better than discount 0.95 (2.55), though h = 2 has the lowest post-change-quarter regret of any non-oracle learner (4.38 [3.66, 5.11], vs 5.49 for discount 0.95; the intervals overlap).
- It is **unreliable**: it fires after the change in only 35-65 % of runs, and it also raises false alarms (0.3-0.5 per drifting run before the change, 0.6-1.25 per stationary run), each of which throws away learned statistics. Under stationarity it therefore pays for forgetting (2.03-2.63 vs 1.53 for never forgetting), about as much as discount 0.95 does (2.18).
- Why it is weak here (a hypothesis I did not test): the monitored error mixes the arms' own learning noise and the shared season price draw with the change signal, and the drifted regime only changes the arms that have a different mean price after the permutation. A detector on per-arm residuals, or a Bayesian change-point model, might do better; none was tried, and I did not tune thresholds or windows on these results.
- Bottom line for the paper: the detector is a reported baseline that fails to beat a fixed discount, not a contribution. The honest message of docs/38 stands: forgetting rate is a bet on the drift rate.

## 2. Bootstrap intervals for CVaR off-policy evaluation
Season-clustered percentile bootstrap (200 resamples of whole seasons) around the self-normalised importance-weighted lower-tail CVaR (level 0.1) of docs/38, for three evaluated policies, the true and a cross-fitted logistic propensity, 2000 and 8000 logged decisions. Nominal coverage 0.95; 20 repeats per cell, so each coverage value has a standard error of about 0.07.

| logged decisions | propensity | coverage of the Monte-Carlo truth (3 policies) | mean interval width |
|---|---|---|---|
| 2000 | true | 0.85 / 0.70 / 0.80 (top1 / set_belief / uniform_set) | 0.114-0.134 |
| 2000 | logit | 0.75 / 0.90 / 0.90 | 0.124-0.138 |
| 8000 | true | 0.90 / 0.90 / 0.85 | 0.058-0.067 |
| 8000 | logit | 0.85 / 0.85 / **0.65** | 0.065-0.070 |

Reading: the season-clustered bootstrap **under-covers** (0.65-0.90 against 0.95 nominal), most clearly with 2000 logged decisions and with an estimated propensity (uniform_set at 8000: 0.65, where the estimated propensity biases the CVaR by -0.03, see docs/38). A percentile bootstrap does not account for propensity-model error or for the small number of tail observations; intervals for CVaR OPE should be presented as approximate and not as 95 % guarantees. Widths shrink about 2x from 2000 to 8000 decisions as expected.

## Remaining for Paper 4 (not done)
A cross-check of the estimators against the OBP library (not installed here; its dependency chain was not attempted); a per-arm or Bayesian change detector; real prices, costs and farmer responses; a randomised nudge to identify compliance effects.
