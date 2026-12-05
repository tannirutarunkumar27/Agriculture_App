# Paper 5 extras: explanations of the real yield model, support-constrained counterfactuals

> **Update (docs/32):** deletion/insertion is circular with Shapley's value function. A retraining check (ROAR/KAR) shows local TreeSHAP is more faithful than a global order on the Kaggle table (keep-top-1 accuracy 0.72 vs 0.32) and equivalent on the yield panel; read the Shapley-vs-global result below with that in mind.


Run record: `results/explain_real_s0_225227d5_ed4b23b2/` (clean tree, git `faaa5be`, 5 repeats; supersedes the earlier record under the same name, which used in-sample permutation importance and a single mean-row baseline). Code: `cropdss/exp_explain_real.py`, `explain.support_checker`, `explain.counterfactual(feasible=)`;
config `configs/paper5/explain_real.yaml`; tests `tests/test_userstudy_explain_real.py`. Complements the Kaggle audit in docs/20.

## 1. Explanation audit on the real Manipur yield model
Random forest (100 trees) on the lag features of the real panel, target log yield, train <= 2014, 30 test rows from 2017-18 per repeat explained with local sampling Shapley (60 permutations, training rows as background). Global permutation importance is now computed on the validation (gap) years, not in-sample.
Faithfulness uses f(z) = |model(z) - model(baseline row)|; "gain" = (mean value under random orderings) - (value under the attribution ordering) for deletion, and the reverse sign for insertion, so positive = the attribution is better than random. Two baselines: the training-mean row and a randomly drawn training row.

| measure | training-mean baseline | random-training-row baseline |
|---|---|---|
| deletion gain, local Shapley | 0.295 | 0.416 |
| deletion gain, global permutation importance | 0.298 | 0.400 |
| insertion gain, local Shapley | 0.253 | 0.482 |
| insertion gain, global permutation importance | 0.259 | 0.475 |

| other measure | value |
|---|---|
| Shapley additivity gap (efficiency) | 0.0 (exact; by construction of permutation sampling, a correctness check not a finding) |
| agreement with interventional TreeSHAP (Spearman / relative L1) | 0.928 / 0.246 |
| Spearman stability under 1 % input noise | 0.991 |
| Spearman stability across Shapley sampling seeds | 0.906 |
| model test RMSE (log yield) vs persistence RMSE | **0.176 vs 0.095** |

Mean |Shapley| share: last year's yield 34 %, season 22 %, same-crop yield in other districts 20 %, crop 10 %, 3-year mean 6 %, trend 3 %, all other features < 3 % (district id 0.2 %).
Reading: (i) the machinery works on a real regression model: exact additivity, agreement with an independent TreeSHAP implementation (Spearman 0.93), stability to noise. (ii) **Local Shapley is not better than global permutation importance on deletion/insertion** (0.295 vs 0.298, 0.253 vs 0.259 with the mean-row baseline; the same under random-row baselines). The earlier reading "local Shapley beats global importance slightly" is retracted — the previous comparison used in-sample global importance. These metrics share a background-replacement value function with Shapley, so they are not independent evidence of faithfulness; ROAR-style retraining is still to do. (iii) The explanation is honest about a poor model: last year's yield dominates, and the model is WORSE than persistence (RMSE 0.176 vs 0.095), so a faithful explanation here explains a forecaster that should not be deployed. Faithful is not the same as useful. (iv) Season and crop enter as integer codes, so their Shapley values are attributions to an arbitrary ordinal coding (22 % + 10 % of total attribution); a categorical-aware method is required before presenting such explanations to users. Intervals over the five repeats are in the run record.

## 2. Counterfactuals constrained to plausible conditions (Kaggle XGBoost crop model)
Counterfactual toward the second most probable crop; physical HARD_BOUNDS always applied; optional constraint = the counterfactual must lie within the q-quantile of training rows' own 5th-nearest-neighbour distance (standardised). 20 test rows x 5 repeats.

| constraint | success rate | mean cost (L1 in feature scales) | share passing the tightest (q = 0.7) support test |
|---|---|---|---|
| bounds only | 0.92 | 0.281 | 0.65 |
| + support q = 0.99 | 0.91 | 0.286 | 0.66 |
| + support q = 0.9 | 0.83 | 0.274 | 0.72 |
| + support q = 0.7 | 0.65 [0.50, 0.80] | 0.286 | 1.00 |
Reading: unconstrained counterfactuals pass the lenient test (q = 0.99) almost always, but about a third fall outside the tight q = 0.7 envelope (which only 71 % of real test rows satisfy); forcing plausibility reduces the success rate (0.92 -> 0.65 at q = 0.7) without raising the cost, i.e. some "closest other-crop" explanations exist only in sparsely observed regions. The constraint measures resemblance to observed data, NOT agronomic feasibility or whether a farmer can act on a feature (pH, rainfall and humidity are not decision variables); an actionability list per feature is still to be defined with agronomists.

## Status of Paper 5
Computational kernel (docs/20), real-model audit and plausibility-constrained counterfactuals are done and tested. The core scientific claim of the paper - that explanations / uncertainty displays change farmer or extension-officer decisions appropriately - needs a human study: toolkit and protocol are in `cropdss/userstudy.py` and `docs/25_user_study_protocol.md`; NO human data exist.
