# Paper 4 (second batch): forgetting rules, hidden-confounder compliance, Switch-DR / DR-OS and CVaR off-policy evaluation

All numbers are from the committed records `results/paper4_more_s0_24f6eeb2_e3b0c442` (git bd3356f, clean tree; config `configs/paper4/paper4_more.yaml`) and `results/paper4_more_s0_a798ed69_e3b0c442` (git 892c55f, clean; `configs/paper4/paper4_confounded_strong.yaml`). 20 repeats, 95 % t-intervals over repeats. **Everything is on the synthetic economy** (`exp_economics.make_world`): no real prices, costs or farmer responses exist in the repo, so none of this is evidence about real farmers. Code: `cropdss/exp_paper4_more.py`, `SlidingWindowRidge` in `cropdss/bandit.py`, `switch_dr`, `dr_os`, `weighted_cvar` in `cropdss/ope.py`; tests `tests/test_paper4_more.py`.

## 1. Drift: discounting vs a sliding window, with a stationary control
Set-restricted LinUCB, horizon 3000 (60 seasons of 50 fields); at season 30 the crops' mean prices are permuted ("drift") or not ("stationary"). Regret per field against the agronomic expected return, last quarter of the horizon (95 % interval). `oracle_reset` throws the statistics away at the true change point (not available in practice).

| learner | drift: last quarter | drift: post-change quarter | stationary: last quarter |
|---|---|---|---|
| static classifier | 7.24 [5.46, 9.01] | 7.23 | 4.23 [3.54, 4.92] |
| discount 1.0 (no forgetting) | 3.88 [3.08, 4.69] | 6.76 | **1.53** [1.36, 1.71] |
| discount 0.95 | **2.55** [2.07, 3.03] | 5.49 | 2.18 [1.97, 2.38] |
| discount 0.9 | 2.91 [2.42, 3.39] | 4.77 | 2.78 [2.44, 3.13] |
| discount 0.8 | 3.67 [3.21, 4.12] | **4.61** | 4.03 [3.59, 4.48] |
| window 5 seasons | 4.47 [3.94, 5.00] | 5.12 | 5.29 [4.61, 5.97] |
| window 10 | 3.37 [2.89, 3.85] | 4.98 | 3.58 [3.12, 4.03] |
| window 20 | 2.76 [2.30, 3.22] | 5.76 | 2.46 [2.17, 2.75] |
| oracle reset | 2.30 [1.83, 2.77] | 3.70 | 1.53 |

Reading, stated as exactly as the table allows:
- Forgetting helps under drift (best non-oracle last-quarter regret 2.55 vs 3.88 with no forgetting) **and costs under stationarity** (1.53 → 2.18 for the same discount 0.95; 2.46 for window 20; window 5 is worse than not learning at all, 5.29 vs 4.23). No single rate dominates, so a fixed forgetting rate is a bet on the drift rate; a change detector is the open item.
- A sliding window did **not** beat geometric discounting: window 20 (2.76 [2.30, 3.22]) and discount 0.95 (2.55 [2.07, 3.03]) overlap, and in the post-change quarter discount 0.8 is best. There is nothing novel to claim for SW-LinUCB here; it is a baseline.
- Even the oracle reset leaves regret of 2.30 in the last quarter and 3.70 in the post-change quarter, so a good share of the loss after a change is the cost of relearning, not of detecting it.
- Cumulative regret (`cum_regret` in the record): drift 0.95 → 10 896 vs 12 430 without forgetting (-12 %); stationary 8 116 vs 6 767 (+20 %).

## 2. Compliance with a hidden confounder
A hidden farmer factor z_i shifts the realised return of crop c by `hid x gamma_c z_i` (hid in units of the standard deviation of the expected returns); farmers who ignore the advice (probability 1 - c) plant argmax_c(Gumbel + 2 gamma_c z_i), so the crop they take is correlated with the unobserved reward shifter. "taken" learning credits the realised return to the planted crop (selection-biased when hid > 0); "itt" credits it to the recommended crop (an intention-to-treat estimate: ranking is unbiased because the deviation outcome does not depend on the recommendation, but the signal is diluted by c). Last-quarter regret on the recommendation (static classifier: 4.23 [3.54, 4.92]):

| hid | compliance c | taken | ITT |
|---|---|---|---|
| 0 (control) | 1.0 / 0.6 / 0.3 | 1.53 / 1.47 / 1.55 | 1.53 / 2.37 / 5.50 |
| 0.5 | 1.0 / 0.6 / 0.3 | 1.53 / 1.58 / 1.75 | 1.53 / 2.31 / 5.39 |
| 1 | 1.0 / 0.6 / 0.3 | 1.59 / 2.07 [1.74, 2.40] / 2.76 | 1.59 / 2.33 [2.02, 2.64] / 5.58 |
| 2 | 1.0 / 0.6 / 0.3 | 1.75 / 3.99 [3.27, 4.71] / 6.10 | 1.75 / 2.61 [2.12, 3.09] / 5.34 |
| 4 | 1.0 / 0.6 / 0.3 | 2.10 / 7.38 [6.01, 8.76] / 9.80 | 2.10 / 3.38 [2.63, 4.13] / 5.51 |

Reading:
- ITT regret is flat in `hid` (the confounder does not touch it) but grows sharply as compliance falls (5.50 at c = 0.3 with no confounding, worse than not learning at all). Taken-arm learning is unaffected by low compliance when there is no confounding (about 1.5 throughout) and degrades as the hidden confounder strengthens.
- Within the first run's range (hid <= 1) taken-arm learning is **not** worse than ITT: at hid = 1, c = 0.6 the two intervals overlap (2.07 vs 2.33), and at c = 0.3 taken still wins (2.76 vs 5.58). The crossover appears at hid = 2 for c = 0.6 (taken 3.99 vs ITT 2.61, non-overlapping) and at c = 0.3 at hid = 4 (9.80 vs 5.51); at hid = 2, c = 0.3 the intervals still overlap (6.10 [4.76, 7.45] vs 5.34 [4.49, 6.20]).
- So the practical message is conditional: the ITT attribution is the safe choice only when a strong hidden confounder is plausible and compliance is not very low; otherwise it throws away signal. hid >= 2 means the unobserved shifter has at least twice the spread of the expected returns, which I chose as a stress test, not as an estimate of anything real. Real compliance rates and the dependence of deviation on hidden farm characteristics are unknown (needs real farmer-response data). An instrument (a randomised nudge) would identify the effect without this trade-off; not built.

## 3. More off-policy estimators, and CVaR OPE
Same logged-data setup as docs/22 (conformal-set logging, temperature 0.05, cross-fitted reward model). Bias and RMSE of the policy-value estimate (scaled return) for three evaluated policies; log size 8000, 20 repeats. Estimators under the true, a logistic and a boosted-tree ("gbt") propensity; Switch-DR (tau = 5, 20) and DR with optimistic shrinkage (lambda = 5, 20) follow the cited methods in spirit (written from their descriptions, not checked against the reference implementations).

RMSE, policy `set_belief` (n_log 8000): IPS 0.029 / 0.036 / **1.027** (true / logit / gbt); DR 0.029 / 0.029 / 0.127; Switch-DR(5) 0.029 / 0.029 / 0.029; DR-OS(5) 0.029 / 0.029 / 0.029. For `top1`: gbt IPS 0.78, DR 0.087, Switch-DR(5) 0.027, DR-OS(5) 0.027. For `uniform_set`: gbt IPS 0.594, DR 0.067, Switch-DR(5) 0.028, DR-OS(5) 0.027. The boosted-tree propensity that broke IPS in docs/22 (here: IPS bias +0.48 to +0.61 at 8000 logged decisions) and left DR with a residual error is **repaired** by weight switching/shrinkage: with them the gbt-propensity error is the same as with the true propensity. The price: a small positive bias where weights are legitimately large (`uniform_set`: Switch-DR(5) +0.006, DR-OS(5) +0.005 even under the true propensity, vs -0.003 for DR); the larger tau/lambda (20) removes most of it. Not claimed as new methods; the finding is that, in this setting, the earlier failure is a weight-tail problem that standard remedies fix without calibrating the propensity learner.

**CVaR OPE** (lower tail, level 0.1 of the per-decision return; truth by Monte Carlo on 20 000 fresh decisions with their own price seasons). Self-normalised importance-weighted quantile ("cvar_snips") vs the naive CVaR of the logged rewards:

| policy (CVaR truth) | naive logged | cvar_snips, true b | logit b | gbt b |
|---|---|---|---|---|
| top1 (0.128) | bias -0.053, RMSE 0.060 | -0.001, **0.019** | -0.001, 0.019 | -0.003, 0.029 |
| set_belief (0.092) | -0.018, 0.027 | 0.002, 0.021 | -0.013, 0.026 | -0.051, 0.068 |
| uniform_set (-0.007) | +0.082, 0.086 | 0.002, **0.019** | -0.030, 0.036 | -0.035, 0.050 |

- With the true propensity the importance-weighted CVaR is nearly unbiased and 3-5x better (RMSE) than the naive logged CVaR for `top1` and `uniform_set`; for `set_belief` the naive number happens to be close (the logging policy is similar to that target), so "better than naive" is not general.
- With estimated propensities CVaR OPE is clearly worse than mean OPE: bias -0.03 (logit) to -0.05 (gbt) for the policies with spread-out tails. Clipping the weights at 20 ("cvar_clip") halves the gbt error for `set_belief` (-0.032 vs -0.051) but does not remove it. The tail of the return distribution is the part of the logged data that is thinnest, so CVaR OPE needs a good propensity model more than mean OPE does.
- No confidence intervals for CVaR OPE are built here (a season-clustered bootstrap would be the natural choice); results are bias/RMSE over repeats only.

## Remaining for Paper 4 (not done)
Real prices and input costs, real farmer-response data (needed for any claim beyond the synthetic economy); a change detector for the forgetting rate; a randomised-nudge/instrument design for compliance; CVaR OPE intervals; a policy-value comparison against the OBP implementations of the same estimators.
