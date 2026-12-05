# Paper 4 extras (SYNTHETIC economy): estimated propensities, price drift, compliance, cost-rank stability

Run record: `results/paper4_extras_s0_c6b52a40_e3b0c442/` (clean tree, git `faaa5be`, 10 repeats; supersedes `paper4_extras_s0_ae84722d_e3b0c442`, which predates the flexible-propensity, menu-LinUCB and price-only arms). Code: `cropdss/exp_paper4_extras.py`, `ope.estimate_propensities`,
`ArmwiseRidge(discount=...)`; config `configs/paper4/paper4_extras.yaml`; tests `tests/test_paper4_extras.py`.
Everything here uses the synthetic world of `exp_economics.make_world`. These are mechanism checks, not claims about Manipur prices or farmers.
Scale: returns are net return per ha / 100; the Monte-Carlo noise of one OPE estimate is about 0.03-0.06 because each season shares one market draw.

## 1. Off-policy evaluation when the logging propensities were not recorded
Bias (estimate - analytic value, mean over 10 worlds) with 8 000 logged decisions; ridge reward model (well specified). Arms: true propensity; **estimated** = multinomial logit on believed returns, masked to the set; **flexible** = histogram gradient boosting, fitted on one half of the log and evaluated on the other (cross-fit), propensities floored at 0.02 inside the set; **uniform in set** = wrongly assumed.

Logging temperature 0.05:
| target policy | estimator | true | logit | flexible (GBT) | uniform in set |
|---|---|---|---|---|---|
| top1 | IPS | -0.014 | -0.032 | **+0.632** | +0.326 |
| top1 | SNIPS | -0.007 | -0.003 | -0.077 | +0.032 |
| top1 | DR | -0.011 | -0.011 | -0.065 | -0.012 |
| set_belief | IPS | -0.013 | +0.009 | **+0.730** | +0.457 |
| set_belief | DR | -0.012 | -0.012 | -0.097 | -0.020 |
| uniform_set | SNIPS | -0.013 | **-0.077** | -0.092 | +0.111 |
| uniform_set | DR | -0.013 | -0.022 | -0.064 | -0.005 |

Near-deterministic logger (temperature 0.01), 8 000 decisions:
| target policy | estimator | true | logit | flexible (GBT) | uniform in set |
|---|---|---|---|---|---|
| top1 | IPS | -0.002 | -0.024 | **+0.439** | +0.342 |
| top1 | DR | -0.006 | -0.003 | +0.006 | -0.003 |
| uniform_set | SNIPS | -0.005 | -0.066 | -0.080 | +0.122 |
| uniform_set | DR | -0.004 | -0.012 | -0.008 | +0.004 |

Reading (honest, and one result contradicts the earlier hypothesis):
* The logit propensity gives errors within Monte-Carlo noise for IPS and DR, but SNIPS for a target policy that disagrees with the logger (`uniform_set`) stays biased (-0.066 to -0.077, about 3x the noise).
* **The flexible gradient-boosting propensity is much worse than the logit for IPS** (bias +0.4 to +0.7, RMSE up to 1.1), not better. The theory that an estimated propensity can match or beat the true one assumes a well-behaved estimator; here the boosted model is overconfident, many small propensities are floored at 0.02, and the importance weights reach 1/0.02 = 50. This was hypothesised here and isolated in the ablation below. DR largely repairs it (|bias| <= 0.1), another sign that the reward model carries the estimate.
* Wrongly assuming a uniform logger wrecks plain IPS (bias 0.3-0.5); DR stays close because the reward model is well specified.
* Consequence: when propensities are not logged, report DR, with the propensity learner's calibration and the weight distribution, never plain IPS; use a simple well-calibrated propensity model or clip/calibrate a flexible one; keep the support gate (`ope.evaluable`) mandatory. The 0.01 case does not make DR fail in this world.

## 2. Non-stationary prices (mean price levels permuted across crops at mid-horizon; 3 000 decisions, feedback per 50-decision season)
| policy | regret, quarter right after the change | regret, last quarter | cumulative regret | share of choices outside the conformal set |
|---|---|---|---|---|
| static classifier top-1 | 8.1 | 8.0 | 18 031 | 0 % |
| set-LinUCB, no forgetting (discount 1.0) | 7.7 | 4.2 | 13 508 | 0 % |
| set-LinUCB, discount 0.9 per season | **5.0** | **2.9** | **11 417** | 0 % |
| set-LinUCB, discount 0.7 per season | 4.7 | 4.1 | 14 209 | 0 % |
| LinUCB over the full menu (no set), discount 0.9 | 8.0 | 4.3 | 27 241 | 10.1 % |
| LinUCB over the full menu (no set), discount 0.7 | 15.1 | 13.7 | 53 111 | 21.2 % |
| static price-only (highest believed price, ignores agronomy) | 91.5 | 92.6 | 264 817 | 72.9 % |
Reading: (i) moderate forgetting (0.9) is the best of the set-restricted learners (-15 % cumulative regret versus no forgetting); too much forgetting (0.7) is noisier. (ii) Restricting the arms to the conformal set at the same discount cuts cumulative regret by 58 % (11 417 vs 27 241) and removes all infeasible choices; the menu learner with strong forgetting is worse than the static classifier. (iii) A price-only adviser is infeasible for 73 % of fields. These are properties of the synthetic world, in which agronomic feasibility is built in; they illustrate the mechanism and are not evidence about farmers. Intervals in the run record overlap for several of the single-quarter comparisons, so only the cumulative differences above are large relative to noise.

## 3. Farmer compliance (follows the advice with probability c, otherwise plants a uniformly random crop)
Regret is measured on the RECOMMENDATION (what the adviser should have said), last quarter.
| c | learning from the recommended arm (naive) | learning from the arm actually taken | static top-1 |
|---|---|---|---|
| 1.0 | 1.40 | 1.40 | 3.95 |
| 0.6 | 2.06 [1.73, 2.39] | **1.29 [1.04, 1.54]** | 3.95 |
| 0.3 | 4.83 [4.04, 5.61] | **1.38 [1.14, 1.63]** | 3.95 |
Attributing the realised return of a crop the farmer chose herself to the advice corrupts learning (at c = 0.3 the naive learner is worse than never learning); logging the action actually taken removes the problem here, with essentially no loss at c = 0.3. This requires the app to RECORD what was planted, not what was advised. The synthetic non-compliance is random; real deviations are correlated with farm conditions (confounding), which this simulation does not capture.

## 4. Stability of in-set advice to a wrong cost
Mean-CVaR (lambda 0.5) advice inside the conformal set, cost multiplied by 0.6 ... 1.6 (analyst's cost error):
| multiplier | same crop as at 1.0 | Kendall tau of the in-set crop ranking |
|---|---|---|
| 0.6 | 96.6 % | 0.81 |
| 0.8 | 98.0 % | 0.89 |
| 1.2 | 98.6 % | 0.94 |
| 1.6 | 95.6 % | 0.73 |
The recommended crop changes for only 2-4 % of fields even for large cost errors, because the conformal set already restricts the choice to a few agronomically plausible crops; the full ranking is less stable (tau 0.73-0.81 at the extremes). In this synthetic world the ranking inside the set is dominated by agronomic suitability, so cost errors matter little; a real cost series could change that.

## Status of Paper 4 after this work
Buildable-now items are done: economics, mean-CVaR in conformal sets, contextual bandits, OPE with and without recorded propensities (logit, flexible, near-deterministic logger), drift, compliance, cost-rank stability, menu-LinUCB and price-only baselines. Everything remains synthetic.

**Price data received (Agmarknet market-wise report, 02-Dec-2026, MSP 2026-27).** The file is an all-India, three-day snapshot (30 Nov - 2 Dec) of 24 commodities with price, MSP and arrivals. What it can do: sanity-check the *level* of simulated prices against the market and MSP (ratio of price to MSP ranges from 0.63 ragi, 0.87 sunflower, 0.89 bajra and 0.96 groundnut, all below MSP, to 1.06 wheat, 1.11 maize/cotton, 1.28 soyabean, 1.45 mustard and 1.93 copra), and motivate an MSP price floor as a policy arm. What it cannot do: estimate volatility, cross-crop correlation or regime shifts (three days, no history), nor give Manipur prices (no state breakdown). The 3-day swings are dominated by which markets reported: copra (80 t arrival) +/-42 %, sesame (468 t) +/-45 %, ragi (20 t) +/-27 %, while liquid commodities with arrivals above 20 000 t (maize, wheat, cotton, soyabean) move 0.5-1.5 %. Paddy (Common) shows a 19 % range with arrivals from 440 000 t down to 147 000 t, and prices 30 % above MSP, which is likely composition rather than market price — weighting of the report is not documented in the file, so treat it as unverified. Calibration needs the multi-year monthly modal-price series (CEDA cleaned Agmarknet, DES Farm Harvest Prices) listed in `docs/research/reports/Manipur covariates and price download recipes.md`.

Missing for a research-level paper: Manipur price and cost series, real logged advice/outcome data or an approved field trial, calibration of the synthetic price process to real volatility, real baselines (Kisan-style classifier with price feature, Markowitz/CVaR programming, Gautron-style CVaR Thompson sampling, OBP estimators incl. Switch/DRos/MRDR, validation of the harness on the Open Bandit Dataset).


## Propensity ablation: why the boosted-tree propensity broke IPS (record `paper4_extras_s0_d7879302_e3b0c442`, 10 worlds, 8 000 logged decisions, cross-fitted)
Code: `exp_paper4_extras._part_propensity_ablation`, learners in `ope._propensity_model`, config `configs/paper4/propensity_ablation.yaml`. The record was written at git `696f19d`; the code it ran is unchanged since `4045eab` (only Paper 6 files changed between), tree clean. Learner x probability floor; bias = estimate - analytic policy value; E[w] = mean importance weight of the set-belief target on the logged actions (equals 1 under a correct propensity).

| learner (floor 0.02) | IPS bias top1 (RMSE), logger temp 0.05 | IPS bias uniform-set | E[w] | mean abs log(b_hat/b) on taken action |
|---|---|---|---|---|
| true propensity | -0.014 (0.03) | -0.010 (0.03) | 1.00 | 0 |
| logit | -0.032 (0.04) | +0.011 (0.03) | 1.04 | 0.07 |
| boosting (150 it., default) | **+0.632 (0.88)** | **+0.512 (0.62)** | **2.11** | 0.20 |
| boosting, floor 0.1 | +0.128 (0.18) | +0.059 (0.09) | 1.30 | 0.15 |
| shallow regularised boosting | -0.011 (0.03) | +0.010 (0.03) | 1.04 | 0.07 |
| boosting + sigmoid calibration | +0.009 (0.03) | +0.010 (0.03) | 1.07 | 0.09 |

(Logger temp 0.01: default boosting +0.44 / +0.36, E[w] 1.84; the regularised and calibrated learners stay within 0.01 of zero.)

Reading: (1) the cause is **overconfident, under-regularised propensity estimates**, not cross-fitting or the learner family: the default boosted model puts too little mass on actions the logger actually took, so the mean importance weight is about 2 instead of 1. (2) A shallow, early-stopped boosted model or a calibrated one removes the bias completely (|bias| <= 0.02, same RMSE as the true propensity); raising the floor only mitigates it (a floor of 0.1 still leaves +0.13). (3) E[w] is a free, label-free diagnostic: values far from 1 flag a bad propensity model before any outcome is used. (4) DR stays within about 0.02 of truth for every learner except default boosting at temp 0.05 (-0.065), consistent with the earlier finding. (5) Not repaired by any estimated propensity: SNIPS for a target that disagrees with the logger (uniform-set: -0.05 to -0.09, also for the logit); with the TRUE propensity the bias is below 0.015, so this is a propensity-estimation effect. (6) Synthetic world, one logger family, ridge reward model well specified; the propensity learners were not tuned, only the two settings above were tried.
