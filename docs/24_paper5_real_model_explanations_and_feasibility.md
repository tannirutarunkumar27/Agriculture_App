# Paper 5 extras: explanations of the real yield model, support-constrained counterfactuals

Run record: `results/explain_real_s0_225227d5_ed4b23b2/` (clean tree, git `cd40a0f`, 5 repeats). Code: `cropdss/exp_explain_real.py`, `explain.support_checker`, `explain.counterfactual(feasible=)`;
config `configs/paper5/explain_real.yaml`; tests `tests/test_userstudy_explain_real.py`. Complements the Kaggle audit in docs/20.

## 1. Explanation audit on the real Manipur yield model
Random forest (100 trees) on the lag features of the real panel, target log yield, train <= 2014, 30 test rows from 2017-18 per repeat explained with local sampling Shapley (60 permutations, training rows as background).
Faithfulness uses f(z) = |model(z) - model(training-mean row)|; "gain" = improvement of the attribution ordering over random orderings (positive = better than random).

| measure | value (95 % interval over 5 repeats) |
|---|---|
| Shapley additivity gap (efficiency) | 0.0 (exact) |
| deletion gain, Shapley / global permutation importance | 0.295 [0.270, 0.320] / 0.274 [0.240, 0.309] |
| insertion gain, Shapley / global permutation importance | 0.253 [0.202, 0.304] / 0.226 [0.192, 0.261] |
| Spearman stability under 1 % input noise | 0.991 [0.986, 0.996] |
| Spearman stability across Shapley sampling seeds | 0.906 [0.894, 0.918] |
| model test RMSE (log yield) vs persistence RMSE | **0.176 vs 0.095** |

Mean |Shapley| share: last year's yield 34 %, season 22 %, same-crop yield in other districts 20 %, crop 10 %, 3-year mean 6 %, trend 3 %, all other features < 3 % (district id 0.2 %).
Reading: (i) the machinery works on a real regression model: exact additivity, local Shapley beats random orderings by a clear margin and beats global importance slightly (intervals of the two overlap for insertion), explanations are stable to input noise. (ii) The explanation is honest about a poor model: last year's yield dominates, and the model is WORSE than persistence (RMSE 0.176 vs 0.095), so a faithful explanation here explains a forecaster that should not be deployed. Faithful is not the same as useful. (iii) Season and crop enter as integer codes, so their Shapley values are attributions to an arbitrary ordinal coding; a categorical-aware method is required before presenting such explanations to users.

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
