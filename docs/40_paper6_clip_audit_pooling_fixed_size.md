# Paper 6 (second batch): charging the clip norm, a canary audit of the DP release, state-level partial pooling, fixed-size cohort accounting

Record: `results/paper6_more_s0_fabe0180_4e8c1c0b` (git 636bf55, clean tree; config `configs/real/paper6_more.yaml`). Code: `cropdss/exp_paper6_more.py`; tests `tests/test_paper6_more.py`. Same panel, target and metric as docs/34 (DES national panel, 2008-2018, log yield change, persistence predicts 0, no calendar year, gain over persistence in % of client-averaged MAE, test years T+3 and T+4), except that here a **client is a (state, district) pair** (609 / 629 clients at origins 2012 / 2014, same counts as before). 20 noise repeats, 95 % intervals over noise repeats only (one panel, two origins: they say nothing about other panels or years). The CSV is not committed (`data/external/`), so these records cannot be regenerated from the repository alone.

## 1. Charging the clip norm (or removing the need for a pilot)
docs/34's clip norm was the 0.9-quantile of the clients' vector norms, an uncharged pilot. Three arms at the same total epsilon (shrunk toward persistence by 0.7, gain %, 95 % interval):
- `oracle`: the uncharged pilot, as in docs/34.
- `private_quantile`: the quantile is found by a 14-step noisy bisection on log-norm; its 15 Gaussian count releases and the final release are composed in RDP with 10 % of the precision on the quantile (total epsilon unchanged).
- `public_analytic`: no data-dependent step: numeric features clipped to +-3, target to +-3, at most the 150 most recent rows per client, and C = the worst-case vector norm those rules allow (7 846, i.e. 8-11 times the pilot's C).
- `oracle_rowclip`: the same public row rules with the oracle quantile for C, to separate the effect of the row rules from the effect of C.

| origin | eps | oracle | private quantile | public analytic | oracle + public row rules |
|---|---|---|---|---|---|
| 2012 | 1 | 1.7 [0.9, 2.6] | -1.0 [-4.3, 2.4] | -4.6 [-6.9, -2.4] | 2.8 [2.2, 3.4] |
| 2012 | 4 | 4.5 [4.1, 4.8] | 4.5 [4.2, 4.8] | -0.3 [-1.7, 1.0] | 4.8 [4.5, 5.0] |
| 2012 | 16 | 5.8 [5.6, 5.9] | 5.7 [5.6, 5.9] | 3.1 [2.5, 3.8] | 5.9 [5.8, 6.1] |
| 2014 | 1 | -0.1 [-1.3, 1.0] | -3.8 [-8.1, 0.4] | -7.3 [-10.1, -4.6] | 1.2 [0.2, 2.1] |
| 2014 | 4 | 2.3 [1.8, 2.8] | 2.4 [2.0, 2.9] | -2.0 [-3.6, -0.4] | 2.7 [2.3, 3.2] |
| 2014 | 16 | 3.3 [3.0, 3.5] | 3.3 [3.1, 3.6] | 1.3 [0.5, 2.2] | 3.6 [3.4, 3.8] |

- **At epsilon 4 and 16 charging the clip norm is almost free**: the privately found C is within 1-5 % of the pilot's on average, and the gain is unchanged (2.4 vs 2.3 at 2014, epsilon 4). At **epsilon 1 the private quantile breaks down**: the count noise (about 50 per release, against ~600 clients) makes the bisection unreliable, the average C is 95-125 times too large (rare very large values dominate the mean) and the gain falls below zero with wide intervals. The 10 % precision share is a public constant, not tuned; I did not try other shares.
- **A fully public worst-case clip is clearly worse** (-2.0 to +1.3 at 2014): the noise scales with the worst-case norm, which the real clients rarely approach (the 0.9-quantile of actual norms is 8-11 times smaller).
- **The public row rules themselves help** (last column vs `oracle`: +0.1 to +1.3 points, at every origin and epsilon; the larger gains are at epsilon 1), probably because clipping the extreme features/targets and capping to recent rows is itself a regulariser here. This is an observation about this panel and these two origins, not a tuned or general claim, and it means the "public analytic" arm is penalised only by its large C, not by its row rules.
- Noiseless controls with the same ridge (record): about 5-7 % shrunk at every setting, so the privacy cost is the gap to the control, as in docs/34.

## 2. Canary audit of the release code
> **Correction (2026-12-05, docs/26 E1).** The first run (record `paper6_more_s0_fabe0180_4e8c1c0b`) put each Clopper-Pearson limit at 5 % one-sided, so the bound held only with probability >= 90 % jointly, while the text said "one-sided lower bound". `empirical_epsilon_lower` now takes `alpha` as the JOINT miscoverage (each limit at alpha/2, union bound) and the canary part was re-run alone (`configs/real/paper6_canary.yaml`, record `paper6_more_s0_7bdaecc9_4e8c1c0b`, git 4ec73ea, clean). Every lower bound fell by 0.1-0.2; **the detection pattern is unchanged**. The table below is the corrected one; the other three parts still come from the first record.

A canary client with a vector of norm exactly C is inserted or not; the adversary knows every other client's clipped vector (worst case of add/remove adjacency), projects the released vector on the canary direction, thresholds, and a Clopper-Pearson lower bound on epsilon (95 % joint, each limit at 2.5 % one-sided) is computed (threshold picked on one half of 20 000 + 20 000 trials, bound evaluated on the other half, delta = 1e-5). `exact` = the exact Gaussian-DP epsilon of one Gaussian release at the calibrated noise (lower than the accountant's claim, because the RDP conversion is conservative). Single audit run (no repeats), so no interval over runs.

| claimed eps | exact eps of the claim | correct implementation: empirical lower bound | canary NOT clipped (norm 5C) | noise halved |
|---|---|---|---|---|
| 1 | 0.74 | 0.12 | **2.72** (true eps of this arm 4.48; exceeds the claim) | 0.73 (true eps 1.59; above the exact 0.74 only in the earlier, looser bound; not above the claim 1.0) |
| 4 | 3.25 | 2.18 | **6.74** (true 23.2; exceeds the claim) | **4.05** (true 7.29; exceeds the claim) |
| 16 | 14.01 | 5.78 | 7.90 (true 140.8; **not detected**) | 7.02 (true 35.3; **not detected**) |

Reading: the correct implementation never exceeds the claimed or exact epsilon and, at epsilon 4, is about one unit below the exact value (2.18 vs 3.25; the earlier "within one unit" no longer holds with the stricter bound), so the calibration of sigma and the clipping/sum/noise path behave as claimed. The audit has power against the two bugs I injected at epsilon 1-4 (a missing clipping step; half the noise at epsilon 4), but **cannot resolve epsilon 16**: a test with 20 000 trials can certify at most about ln(20 000) = 9.9 before the confidence correction, and it misses both bugs there. It checks the implementation of one mechanism against a worst-case adversary who knows all other clients; it is not a proof of privacy, says nothing about the uncharged pilot, the standardisation, or the final-model attacks, and a stronger audit (more trials, or the full model pipeline) would be needed for large epsilon.

## 3. State-level partial pooling
Each state's weights are the pooled solution plus a ridge correction fitted on that state's statistics: w_s = w_G + (A_s + lambda_s I)^-1 (b_s - A_s w_G), lambda_s = kappa x (typical per-direction curvature of a state's X'X). kappa -> infinity is the pooled model. Gain over persistence (%, shrunk 0.7 unless stated; non-private values are single numbers on the fixed test rows, so no interval):

| model | origin 2012 | origin 2014 |
|---|---|---|
| non-private pooled (global) | 6.7 | 3.8 |
| non-private partial pooling, kappa 0.1 / 1 / 10 | 6.6 / 8.0 / 8.1 | 5.1 / 5.9 / 5.2 |
| non-private, kappa chosen on the validation years | 8.1 (kappa = 10) | 5.2 (kappa = 10) |
| private, global only, eps 4 (docs/34 release) | 4.5 [4.1, 4.8] | 2.3 [1.8, 2.8] |
| private, global from the two-block release, eps 4 | 4.0 [3.5, 4.4] | 1.9 [1.2, 2.5] |
| private partial pooling, kappa 10, eps 4 | -0.1 [-0.9, 0.8] | -3.5 [-4.5, -2.6] |
| private partial pooling, kappa 10, eps 16 | 4.3 [3.8, 4.7] | 1.0 [0.5, 1.6] |

- **Non-privately, state structure helps by about 1.4 points at both origins** (8.1 vs 6.7; 5.2 vs 3.8) with kappa picked on validation years. The validation choice landed on the largest kappa in the grid (10), so a still larger kappa was not tried; the gain is for this panel and these two origins.
- **Privately, partial pooling loses at every epsilon**, by 1.5-8 points depending on epsilon and kappa (at epsilon 4: 4.6 points at 2012 and 5.8 at 2014 for kappa 10, more for smaller kappa; at epsilon 1 the loss is 7-11 points): the per-state sums need their own noise (the two-block release has sensitivity sqrt(2) C, which already costs 0.5 points on the global part), and a state with ~16 clients carries a signal far smaller than the noise. This design does not make state-level modelling private-affordable at these budgets; coarser groups (regions) or a smaller dimension are untested.

## 4. Fixed-size cohorts, accounted without any amplification credit
docs/23's DP-FedAvg samples clients with Poisson sampling and uses a subsampled-Gaussian accountant; production systems usually draw fixed-size cohorts, for which that accountant does not apply directly. Here a fixed-size cohort (63 of 629 clients, 60 rounds) is accounted with **no** amplification (plain Gaussian composition, valid for any cohort rule). Noise multipliers needed:

| epsilon | Poisson-amplified sigma | no amplification sigma | ratio |
|---|---|---|---|
| 1 | 4.12 | 37.96 | 9.2x |
| 4 | 1.40 | 10.04 | 7.2x |
| 16 | 0.68 | 2.96 | 4.4x |

Gain over persistence at origin 2014 (3 repeats, uncharged clip pilot): Poisson-amplified -1.3 / -0.3 / -0.2 % (epsilon 1 / 4 / 16); fixed-size, no amplification -65.4 [-96.7, -34.1] / -6.8 [-10.9, -2.8] / -1.3 [-3.1, 0.6] %. The row "fixed-size with the Poisson sigma" (about -1 %) is **not a valid privacy claim** and is shown only to confirm that cohort selection itself does not change utility; the entire difference comes from the accounting. So dropping the Poisson assumption costs 4-9 times the noise and, at epsilon <= 4, turns an ineffective model into a clearly harmful one. (The one-shot release of docs/34 needs no sampling assumption at all, which is an additional argument for it.) A fixed-size accountant with amplification (e.g. sampling without replacement under replace-one adjacency) was not derived or implemented.

## Remaining for Paper 6 (not done)
Weather / NDVI covariates and a real federation (blocked on data and partners); DP-FTRL and a published adaptive-clipping implementation as comparators; a private standardisation step; a coarser-than-state partial-pooling design; a longer audit (or model-level audit) for large epsilon; a fixed-size accountant with amplification. Nothing here supports a claim beyond this panel's two origins.
