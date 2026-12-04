# Paper 4 extras (SYNTHETIC economy): estimated propensities, price drift, compliance, cost-rank stability

Run record: `results/paper4_extras_s0_ae84722d_e3b0c442/` (clean tree, git `76fa49e`, 10 repeats). Code: `cropdss/exp_paper4_extras.py`, `ope.estimate_propensities`,
`ArmwiseRidge(discount=...)`; config `configs/paper4/paper4_extras.yaml`; tests `tests/test_paper4_extras.py`.
Everything here uses the synthetic world of `exp_economics.make_world`. These are mechanism checks, not claims about Manipur prices or farmers.
Scale: returns are net return per ha / 100; the Monte-Carlo noise of one OPE estimate is about 0.03-0.06 because each season shares one market draw.

## 1. Off-policy evaluation when the logging propensities were not recorded
Bias (estimate - analytic value, 95 % interval over 10 worlds); logging temperature 0.05, 8 000 logged decisions; ridge reward model (well specified).

| target policy | estimator | true propensity | estimated (multinomial logit on believed returns, masked to the set) | wrongly assumed "uniform in set" |
|---|---|---|---|---|
| top1 | IPS | -0.014 [-0.037, 0.010] | -0.032 [-0.053, -0.010] | +0.326 [0.246, 0.405] |
| top1 | DR | -0.011 | -0.011 | -0.012 |
| set_belief | IPS | -0.013 | +0.009 | +0.457 [0.351, 0.564] |
| set_belief | SNIPS | -0.012 | -0.023 [-0.044, -0.002] | -0.010 |
| uniform_set | SNIPS | -0.013 | **-0.077 [-0.091, -0.063]** | +0.111 |
| uniform_set | DR | -0.013 | -0.022 [-0.037, -0.007] | -0.005 |

Reading: (i) with an estimated propensity, IPS/DR errors are mostly within Monte-Carlo noise, but not always: self-normalised IPS for a policy that disagrees with the logger (`uniform_set`) is clearly biased (-0.077, about 3x the noise level) and DR picks up a smaller significant bias (-0.022 at n = 8 000). (ii) Assuming the wrong propensity wrecks plain IPS (bias 0.3-0.5, ten times the noise) while DR stays close because the reward model is well specified here: the double robustness is doing the work. (iii) Consequence for the paper: when propensities are not logged, report DR with the propensity model's diagnostics, never plain IPS, and treat the support/positivity gate (`ope.evaluable`) as mandatory. Only one logging temperature (0.05) was run here; the 0.01 near-deterministic case, where propensity estimates matter most, is not covered.

## 2. Non-stationary prices (mean price levels permuted across crops at mid-horizon; 3 000 decisions, feedback per 50-decision season)
| policy | regret, quarter right after the change | regret, last quarter | cumulative regret |
|---|---|---|---|
| static classifier top-1 | 8.1 [5.0, 11.2] | 8.0 | 18 031 |
| set-LinUCB, no forgetting (discount 1.0) | 7.7 [5.4, 10.1] | 4.2 [2.9, 5.5] | 13 508 |
| set-LinUCB, discount 0.9 per season | **5.0 [3.7, 6.2]** | **2.9 [2.2, 3.6]** | **11 417** |
| set-LinUCB, discount 0.7 per season | 4.7 [4.0, 5.5] | 4.1 [3.4, 4.8] | 14 209 |
Moderate forgetting (0.9) recovers fastest overall; too much forgetting (0.7) reacts at once but is noisier afterwards. The difference between 1.0 and 0.9 after the change is suggestive (intervals overlap), the last-quarter and cumulative advantage of 0.9 is larger. All set-restricted policies stayed inside the conformal set (0 % choices outside).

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
Buildable-now items are done: economics, mean-CVaR in conformal sets, contextual bandits, OPE with and without recorded propensities, drift, compliance, cost-rank stability. Everything remains synthetic. Missing for a research-level paper: Manipur price and cost series (see `docs/research/reports/Manipur covariates and price download recipes.md`), real logged advice/outcome data or an approved field trial, and calibration of the synthetic price process to real volatility.
