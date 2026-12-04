# Paper 6 extras: ~630 natural clients, client sampling, subsampled-Gaussian DP accountant, transfer to Manipur

Run record: `results/federated_national_s0_307897f2_4e8c1c0b/` (clean tree, git `618e656`, 3 repeats of the stochastic arms). Code: `cropdss/exp_federated_national.py`,
`dp.rdp_subsampled_gaussian / epsilon_subsampled / sigma_for_epsilon_subsampled / dp_fedavg_sampled`, `federated.fedavg(client_frac=)`, `real_apy.load_panel(state=None)`;
config `configs/real/federated_national.yaml`; tests `tests/test_paper6_extras.py`. Data: the DES crop-wise area-production-yield CSV (not committed; docs/17).

## Setup
Same task as docs/18 (predict the CHANGE in log yield from last year's; persistence predicts 0; linear model, 47 features + intercept) but with the whole country:
138 672 clean district-crop-season-year rows 2008-2018, 685 districts, crops with >= 1 500 rows. Clients = the 629 districts with >= 30 training rows and >= 5 test rows
(train <= 2014: 83 220 rows; test 2017-18: 27 017 rows). Fresh-row MAE excludes rows whose reported yield equals last year's (administrative carry-forward flatters persistence).

## Result 1 - the national panel is a real federation, but the gain over persistence is small
| arm | client-averaged MAE, fresh rows | share of districts beating persistence |
|---|---|---|
| persistence (predict no change) | 0.2702 | - |
| local ridge per district | 0.2899 | 41 % |
| central ridge (pooled) | 0.2555 | 55 % |
| FedAvg, all clients, 60 rounds | 0.2560 [0.2555, 0.2564] | 55 % |
| FedAvg, 10 % of clients per round | 0.2571 [0.2545, 0.2598] | 54 % |
| FedAvg + local fine-tuning | 0.2689 [0.2666, 0.2713] | 46 % |
* Federated training reaches the central solution (0.2560 vs 0.2555) with 629 clients: with enough natural clients FedAvg works, unlike with nine districts (docs/18). Sampling 10 % of clients per round costs only 0.0011 MAE.
* Models learned from pooled data beat persistence by only 5.4 % on fresh rows and in just over half the districts; 45 % of districts would be served worse than by "same as last year". Local-only models and local fine-tuning overfit (worse than persistence): a per-district personalisation does not help with ~130 rows per district.
* This is a linear model on lag features. It says nothing about what a better model or weather covariates could add.

## Result 2 - client-level DP is affordable at this scale, and client sampling is what makes it so
Poisson client sampling q = 0.1 (about 63 clients per round), 60 rounds, delta = 1e-5, clipping norm = 90th percentile of a non-private pilot (NOT charged to the budget).
| epsilon | noise multiplier with sampling | noise multiplier WITHOUT sampling (all clients every round) | fresh MAE | share beating persistence |
|---|---|---|---|---|
| 16 | 0.68 | 2.96 | 0.2581 | 54 % |
| 4 | 1.40 | 10.0 | 0.2586 | 53 % |
| 1 | 4.12 | 38.0 | 0.2617 [0.2587, 0.2648] | 52 % |
| none (FedAvg) | - | - | 0.2560 | 55 % |
Even epsilon = 1 gives 0.2617: it keeps about 60 % of the non-private gain over persistence (0.2702 - 0.2617 = 0.0085 vs 0.2702 - 0.2560 = 0.0142); epsilon = 4 keeps about 82 % and epsilon = 16 about 85 %. With nine Manipur clients the same guarantee was unusable (docs/19). The accountant is the integer-order subsampled-Gaussian RDP bound; the unit tests compare it with the numerically integrated Renyi divergence (agreement to 1e-4) and check it reduces to alpha/(2 sigma^2) at q = 1. The conversion to (epsilon, delta) is the standard one, so the epsilons are valid but slightly conservative. Guarantee level: client-level (a whole district's data), add/remove adjacency, Poisson sampling assumed (the implementation samples each client independently each round, matching the accountant); no secure aggregation, no formal membership audit at this scale yet.

## Result 3 - transfer to Manipur fails
Train on the 621 other-state districts (<= 2014), test on Manipur 2017-18 (363 rows, fresh-row MAE; persistence 0.0536):
target-local ridge 0.1132, others-only central 0.1331, others-only FedAvg 0.1302, all-data central 0.1243, others FedAvg fine-tuned on Manipur 0.1394 (wide interval 0.112-0.167).
Every learned model is about 2-2.5x WORSE than persistence on Manipur: yield changes in other states are much larger than in Manipur's (mostly carried-forward or smooth) series, so a model trained elsewhere predicts changes that do not occur. Federating or pooling does not rescue a region whose reporting regime differs; the result matches docs/18 (the Manipur-only central model is also worse than persistence).

## Status of Paper 6
Buildable-now items are done: federation at natural scale, client sampling, subsampled accountant, DP at several epsilons, transfer test. Still missing for a research-level paper: a secure-aggregation / systems layer (Flower or equivalent; infeasible in this environment), a stronger model and covariates (weather file), a membership-inference audit on the national model, per-state heterogeneity analysis, and a decision on what the federated deployment would actually protect (district-level aggregates already published by the government are not private).
