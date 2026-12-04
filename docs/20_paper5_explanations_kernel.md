# Paper 5 kernel: verifiable explanations (computational half only)

*Run: `python -m cropdss.run configs/paper5/explain_kaggle.yaml` → `results/explain_kaggle_s0_64422bb9_4a7d3874/metrics.json` (clean SHA `2ae328c`, 10 repeats × 40 explained test rows, 100 permutations).
Code: `cropdss/explain.py`, `cropdss/exp_explain.py`, 9 tests; `HARD_BOUNDS` added to `cropdss/constants.py` (copied from the legacy validator). Model: XGBoost (`xgboost_small`) on the Kaggle table, 22 crops.
**Kaggle is saturated, so this audits the explanation machinery, not agronomic usefulness. Whether explanations help extension officers or farmers needs a user study (ethics route, partners,
agronomist review of wording) that has not been started.***

**What is implemented.** (1) Permutation-sampling **Shapley attributions** for any model output (here the predicted crop's probability): for every sampled permutation a baseline row is drawn from the training data and features are switched on one by one,
so the contributions telescope and *efficiency* (Σφ + E f(baseline) = f(x)) holds **exactly** for any sample size (unit-tested for non-linear interacting functions and float32 models: a float32 differencing bug that broke the check in 1 of 10 records was found by the verifier and fixed).
(2) **Faithfulness** by deletion/insertion curves against random orderings. (3) **Counterfactuals**: greedy multi-scale search then bisection pruning for the smallest scaled-L1 change that makes a target crop recommended, always inside physical `HARD_BOUNDS` (or the observed training range), with an honest `success=False` when none is found.
(4) An **explanation record** (recommendation, probability, conformal set, attributions, counterfactual, knowledge rule trace with provenance) and `verify_record`, which **recomputes every claim** (model output, additivity, counterfactual reaches its target, bounds, rule trace) and returns the failed checks; tampering with any part is caught (tested).

**Results (Kaggle, mean [95 % CI] over 10 repeats).**

| attribution | deletion area (lower = more faithful) | insertion area (higher = better) | gain vs random order (deletion / insertion) |
|---|---|---|---|
| local sampling Shapley | **0.149** [0.143, 0.155] | **0.723** [0.709, 0.737] | +0.248 / +0.325 |
| global permutation importance | 0.273 | 0.558 | +0.124 / +0.159 |
| XGBoost gain importance (global) | 0.298 | 0.536 | +0.100 / +0.137 |
| random ordering (reference) | 0.398 | 0.398 | 0 |

* **Local attributions are far more faithful than global rankings** (removing the top local features collapses the predicted probability about twice as fast); global importances beat random only modestly.
* **Stability:** the feature ranking changes little under 1 % input noise (Spearman 0.981 [0.979, 0.983]) and across sampling seeds (0.944 [0.936, 0.951]), so a user would see essentially the same explanation twice.
* **Counterfactuals** (towards the second most probable crop): found for **88.5 %** [82.0, 94.9] of rows, changing **1.9** features on average at scaled cost 0.29, **always inside the bounds** (100 %). The 11.5 % without a counterfactual are searches that did not succeed within 60 greedy steps, not proofs of infeasibility.
  The physical bounds and the observed training range gave identical results: the minimal changes never come near either limit, so the bounds act as a guarantee, not a constraint that is shaping the answers.
* **Verification:** 100 % of explanation records pass `verify_record` (after the float32 fix); max additivity gap 5e-17.

**Limits.** Sampling Shapley uses the background data as a reference distribution (it can create unrealistic feature combinations); counterfactuals are model-faithful, not causal, and say nothing about agronomic feasibility beyond the bounds; the rule trace here uses data-derived envelopes only to exercise provenance;
no wording, language or presentation was tested with users. **Next:** run the same audit on the real Manipur yield model; add feasibility rules (e.g. NPK combinations) to the counterfactual; draft the user-study protocol and ethics package (`docs/research/reports/Top sources for open research inputs.md` §ethics).
