# Paper 6 extras: ~630 natural clients, client sampling, subsampled-Gaussian DP accountant, transfer to Manipur

> **Update (docs/30):** the 'learned model loses at 3 of 4 rolling origins' result below was caused by the calendar-year feature. Without it the same ridge beats persistence at 4 of 5 origins (+3.5 % on average), a shrunk/robust version at all 5 (+5.9 to +6.3 %), a central boosted tree by +11 %. The federated/DP numbers below remain valid for the linear model with year.


Run record: `results/federated_national_s0_307897f2_4e8c1c0b/` (clean tree, git `faaa5be`, 3 repeats of the stochastic arms; supersedes the earlier record under the same name, whose headline used outcome-selected "fresh" rows). Code: `cropdss/exp_federated_national.py`,
`dp.rdp_subsampled_gaussian / epsilon_subsampled / sigma_for_epsilon_subsampled / dp_fedavg_sampled`, `federated.fedavg(client_frac=)`, `real_apy.load_panel(state=None)`;
config `configs/real/federated_national.yaml`; tests `tests/test_paper6_extras.py`. Data: the DES crop-wise area-production-yield CSV (not committed; docs/17).

## Setup
Same task as docs/18 (predict the CHANGE in log yield from last year's; persistence predicts 0; linear model, 47 features + intercept) but with the whole country:
138 672 clean district-crop-season-year rows 2008-2018, 685 districts, crops with >= 1 500 rows. Clients = the 629 districts with >= 30 training rows and >= 5 test rows
(train <= 2014: 83 220 rows; test 2017-18: 27 017 rows). Three metrics are reported, all client-averaged MAE of the change in log yield:
* **all rows** (headline): every test row;
* **ex-ante**: rows where last year's value was not itself a carried-forward repeat (`prev_carry` false) — knowable before the target year, so it is a legitimate deployment subset;
* **ex-post fresh** (sensitivity only): rows whose yield differs from last year's. This conditions on the outcome and penalises persistence by construction, so it overstates any model's advantage. The earlier version of this document headlined it ("5.4 % on fresh rows"); that headline is retracted.

## Result 1 - the national panel is a real federation, but the gain over persistence is small and not robust
Train <= 2014, test 2017-18, 629 clients (3 repeats for stochastic arms).
| arm | MAE all rows | MAE ex-ante | gain over persistence, all rows | gain, ex-ante | districts beating persistence (all rows) | MAE ex-post fresh (sensitivity) |
|---|---|---|---|---|---|---|
| persistence | 0.2527 | 0.2599 | 0 | 0 | - | 0.2702 |
| local ridge per district | 0.2849 | 0.2874 | -12.7 % | -10.6 % | 35 % | 0.2899 |
| central ridge (pooled) | 0.2524 | 0.2536 | +0.1 % | +2.4 % | 47 % | 0.2555 |
| FedAvg, all clients | 0.2527 | 0.2538 | -0.0 % | +2.3 % | 47 % | 0.2560 |
| FedAvg, 10 % of clients per round | 0.2542 | 0.2551 | -0.6 % | +1.9 % | 46 % | 0.2571 |
| FedAvg + local fine-tuning | 0.2647 | 0.2665 | -4.8 % | -2.5 % | 39 % | 0.2689 |
| central model shrunk toward persistence (alpha 0.65, chosen on validation years 2015-16) | 0.2419 | 0.2449 | **+4.3 %** | **+5.8 %** | 58 % | 0.2492 |
* FedAvg reaches the central solution with 629 clients (0.2527 vs 0.2524): with enough natural clients federation works, unlike with nine districts (docs/18). Sampling 10 % of clients per round costs 0.0015 MAE.
* **The learned model does not beat persistence on all rows** (+0.1 %) and beats it by only 2.4 % on the ex-ante subset. Fewer than half of districts are served better than "same as last year". The earlier "5.4 % on fresh rows" came from the outcome-selected subset.
* **Rolling-origin check** (train <= t, test t+3 and t+4; central model only): gain over persistence on all rows is -6.1 % (t = 2010, test 2013-14), -13.9 % (2011), -1.6 % (2012) and +4.6 % (2013). The central linear model loses to persistence in three of four origins, so the sign of the 2017-18 result is not reliable. The persistence MAE itself moves from 0.264 to 0.295 across origins.
* A **blend of model and persistence** (shrinkage 0.65, tuned only on validation years) is the only arm that beats persistence clearly (+4.3 % all rows, 58 % of districts), but it was evaluated only at the 2017-18 origin and its rolling-origin behaviour is not yet tested.
* Local-only models and local fine-tuning overfit (worse than persistence): per-district personalisation does not help with about 130 rows per district.
* This is a linear model on lag features without weather. It says nothing about what a better model or covariates could add.

## Result 2 - client-level DP is affordable at this scale, and client sampling is what makes it so
Poisson client sampling q = 0.1 (about 63 clients per round), 60 rounds, delta = 1e-5, clipping norm = 90th percentile of a non-private pilot (NOT charged to the budget).
| target epsilon | noise multiplier with sampling | without sampling (all clients every round) | epsilon by tight conversion (Balle et al. 2020) | MAE all rows | gain over persistence (all rows / ex-ante) | districts beating persistence |
|---|---|---|---|---|---|---|
| 16 | 0.68 | 2.96 | 14.6 | 0.2551 | -1.0 % / +1.5 % | 46 % |
| 4 | 1.40 | 10.04 | 3.46 | 0.2556 | -1.2 % / +1.3 % | 45 % |
| 1 | 4.12 | 37.96 | 0.80 | 0.2588 | -2.4 % / +0.1 % | 44 % |
| none, FedAvg 10 % sampling | - | - | - | 0.2542 | -0.6 % / +1.9 % | 46 % |
| none, clipped + sampled + equal weights (the DP estimator without noise) | - | - | - | 0.2548 | -0.9 % / +1.6 % | 46 % |
* Privacy costs little *relative to the non-private sampled arm* (0.2542 -> 0.2588 at epsilon = 1), but this model is a 48-weight linear regression whose gain over persistence is already about zero, so the result says DP is cheap for a model that adds little, **not** that DP is cheap for yield forecasting.
* The non-private clipped, equal-weight reference (0.2548) separates the *estimator change* (n_k weights to equal weights with a fixed denominator, clipping) from the *noise*: of the 0.0046 MAE gap between FedAvg 10 % and DP epsilon = 1, 0.0006 comes from the estimator change and 0.0040 from noise.
* Clipping sensitivity at epsilon = 4 (clip x 0.25 / 0.5 / 1 / 2 of the pilot value): MAE 0.2507 / 0.2531 / 0.2556 / 0.2571. Tighter clipping is *better* here (it acts as regularisation toward the zero update, i.e. toward persistence), which also means the choice of the uncharged clip norm matters at the same size as the epsilon.
* The accountant is the integer-order subsampled-Gaussian RDP bound; the unit tests compare it with the numerically integrated Renyi divergence (agreement 1e-4), check it reduces to alpha/(2 sigma^2) at q = 1, and check that it is an upper bound on Google's `dp_accounting` RDP accountant. The classical RDP-to-(epsilon, delta) conversion (used to choose sigma) is conservative: the tight conversion gives epsilon = 0.80 / 3.46 / 14.6 for the targets 1 / 4 / 16.
* Guarantee level: client-level (a whole district), add/remove adjacency, Poisson sampling (each client independently each round, matching the accountant); no secure aggregation; no membership audit at this scale; clip norm and feature standardisation are not charged. District aggregates are already public, so the privacy story needs a different threat model (docs/26 B6).

## Result 3 - transfer to Manipur fails
Train on the 621 other-state districts (<= 2014), test on Manipur 2017-18 (363 rows). All rows MAE: persistence 0.0445; target-local ridge 0.1092; others-only central 0.1297; others-only FedAvg 0.1270; all-data central 0.1211; others FedAvg fine-tuned on Manipur 0.1357. (Ex-ante MAE: persistence 0.0449, same ordering.)
Every learned model is about 2.4-3 times WORSE than persistence on Manipur: yield changes in other states are much larger than in Manipur's (mostly carried-forward or smooth) series, so a model trained elsewhere predicts changes that do not occur. Federating or pooling does not rescue a region whose reporting regime differs; consistent with docs/18.

## Status of Paper 6
Buildable-now items are done: federation at natural scale, client sampling, subsampled accountant (classical and tight conversion, cross-checked), DP at several epsilons with a non-private same-estimator reference, clip sensitivity, rolling-origin check, shrinkage, transfer test. Still missing for a research-level paper: a secure-aggregation / systems layer (Flower or equivalent; infeasible in this environment), a stronger model and covariates (weather file), a membership-inference audit on the national model, per-state heterogeneity analysis, and a decision on what the federated deployment would actually protect (district-level aggregates already published by the government are not private).
