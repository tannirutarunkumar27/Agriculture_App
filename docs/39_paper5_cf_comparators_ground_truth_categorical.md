# Paper 5 (second batch): counterfactual comparators, a ground-truth attribution benchmark, categorical-aware attribution

Record: `results/paper5_more_s0_ad3c169e_ed4b23b2` (git 98a0e7b, clean tree; config `configs/paper5/paper5_more.yaml`; 5 repeats, 95 % t-intervals over repeats, so rate-type intervals can run past 0/1). Code: `cropdss/exp_paper5_more.py`; `exact_shapley`, grouped `shapley_sampling(groups=)`, `categorical_baseline`, `nearest_example`, `growing_spheres` in `cropdss/explain.py`; tests `tests/test_paper5_more.py`. **No human study is involved**: everything below is computational. Whether any of these explanations help extension officers is still untested.

## 1. Counterfactual comparators (Kaggle XGBoost, 22 crops, toward the second most probable crop; 30 rows x 5 repeats)
Growing Spheres (Laugel et al. 2017) is re-implemented from its description (targeted at a given class; not their code). **DiCE could not be used**: `pip install dice-ml` succeeds but its dependency chain fails at import in this environment (`referencing`/`typing_extensions`), so it was removed and is *not* in the comparison. Plausibility is judged by a support test built on training rows *disjoint* from the ones the constrained search used.

| method | success | L1 cost (feature-scale units) | features changed | plausible (q 0.99 / q 0.9) | still the target after 2 % noise |
|---|---|---|---|---|---|
| greedy + pruning, bounds only (ours) | 0.92 | **0.30** | 1.99 | 0.97 / 0.89 | 0.31 |
| greedy + support constraint (ours) | 0.91 | 0.30 | 1.97 | 0.97 / 0.90 | 0.32 |
| nearest example (retrieval) | **1.00** | 2.60 | 6.79 | 1.00 / 0.97 | **0.97** |
| Growing Spheres | **1.00** | 0.43 | 1.85 | 0.97 / 0.86 | 0.63 |

(The share of real test rows passing the same two tests is 0.99 / 0.90.)
- Our greedy search is the cheapest and about as sparse as Growing Spheres, but fails on 8 % of rows where Growing Spheres (random search) succeeds; Growing Spheres costs about 40 % more. Nearest-example retrieval always succeeds and is deep inside the target class and plausible, but changes almost every feature (6.8 of 7) at about nine times the cost, so it is not an actionable "what to change".
- **Minimal counterfactuals are fragile**: only about a third of our pruned counterfactuals (and under two thirds of Growing Spheres') are still the target crop after 2 % noise on the inputs, because pruning stops exactly at the decision boundary. A counterfactual shown to a user without a margin should not be called a recommendation to change; adding a margin (the `margin` argument already exists) trades cost for robustness and is not evaluated here.
- The support constraint did **not** change plausibility measurably here (0.90 vs 0.89 at q = 0.9) and success only slightly (0.91 vs 0.92). The larger effect reported in docs/24 (0.92 → 0.65 at q = 0.7) was at a much tighter threshold and a different check; the two are not contradictory but the earlier single-number reading "constraint shrinks success" should be read at that threshold only.

## 2. Ground-truth attribution benchmark
y = f*(x) + noise, 8 features, x0..x3 relevant, x4..x7 irrelevant; additive and interaction forms (interaction adds 1.5 x0 x1 + 1.5 x2 x3); independent and correlated (rho 0.6) features; random forest and histogram gradient boosting; 12 rows x 5 repeats per cell; background 50 rows. References by enumeration of all 256 coalitions: interventional Shapley of the **true function** (irrelevant mass 0 by construction) and of the **fitted model**. Ranges below are the minima and maxima of the cell means over the eight (form x rho x model) cells; per-cell values with intervals are in the record.

| explainer | relative L1 error vs the model's exact Shapley | Spearman of \|phi\| with truth f* | top feature agrees with f* | mass on irrelevant features |
|---|---|---|---|---|
| model, exact (ceiling) | 0 | 0.83 - 0.86 | 0.82 - 0.95 | 0.015 - 0.028 |
| sampling Shapley, 10 permutations | 0.36 - 0.74 | 0.77 - 0.84 | 0.57 - 0.82 | 0.022 - 0.036 |
| sampling Shapley, 50 permutations | 0.15 - 0.31 | 0.81 - 0.86 | 0.77 - 0.95 | 0.017 - 0.028 |
| sampling Shapley, 200 permutations | 0.08 - 0.18 | 0.82 - 0.85 | 0.78 - 0.92 | 0.014 - 0.028 |
| interventional TreeSHAP (random forest, same background) | 0.000 | = model exact | = model exact | = model exact |
| global permutation importance (one ranking for all rows) | n/a (different units) | 0.77 - 0.83 | 0.25 - 0.40 | 0.001 - 0.008 |

Reading:
- Sampling error falls roughly as 1/sqrt(permutations) (10 → 200 permutations: about a 4x reduction) and is roughly 1.5-2 times as large for interaction models as for additive ones. At 200 permutations the explainer is within 8-18 % relative L1 of the exact values; at 10 permutations it is 36-74 % off, so quoting a handful of permutations is not safe.
- Beyond about 50 permutations the dominant gap to the truth is the **model**, not the explainer: even the exact Shapley values of the fitted model reach only Spearman 0.83-0.86 and top-feature agreement 0.82-0.95 against f*, and put 1.5-2.8 % of their mass on irrelevant features. A perfect explainer of an imperfect model is not a perfect explanation of the world, which is why Paper 5 must keep "faithful to the model" and "true" apart.
- TreeSHAP reproduces the exact interventional values to numerical precision, so it is a valid independent check for tree models, and it is preferable where it applies.
- The global ranking looks fine on Spearman (0.77-0.83) but cannot say which feature matters for *this* row (top-feature agreement 0.25-0.40 vs 0.8-0.95 for local methods): that is the local-vs-global distinction the faithfulness curves in docs/24 and docs/32 could not separate. Its "relative L1" is not reported because its units differ.

## 3. Categorical-aware attribution (real Manipur panel, crop / season / district; 8 rows x 5 repeats, 10 background rows, 200 permutations)
Same random forest on integer codes and on one-hot columns; 11 players (8 numeric + 3 categorical groups) so exact grouped Shapley values are enumerable.

| quantity | value |
|---|---|
| integer-coded model: sampling vs exact, relative L1 | 0.099 [0.082, 0.117] |
| one-hot model: column-wise Shapley summed per variable vs grouped exact | 0.103 [0.086, 0.121] |
| one-hot model: grouped sampling vs grouped exact | 0.096 [0.083, 0.109] |
| categorical share of attribution, integer codes / one-hot | 0.273 [0.223, 0.322] / 0.239 [0.171, 0.306] |
| rank agreement of the two encodings (Spearman) | 0.87 [0.72, 1.01] |
| deletion gain, mean-row baseline / modal-category baseline | 0.314 / 0.310 |
| insertion gain, mean-row baseline / modal-category baseline | 0.282 / 0.275 |
| mean-row baselines containing a non-existent category code | 100 % of repeats |

Reading: the concern recorded in docs/24 (iv) — that Shapley values of integer-coded crop/season/district are artefacts of the coding — is **not supported** by these numbers: summing one-hot columns, grouped sampling and the integer-coded model give the same group-level attribution within the sampling error (0.10 vs 0.10 vs 0.10), the categorical share does not depend materially on the encoding (intervals overlap), and replacing the non-existent mean category code by the modal category does not change the deletion/insertion gains. What remains true: the mean-row baseline is not a valid field-crop, so the modal-category baseline (`explain.categorical_baseline`) should be used on principle, and neither version attributes to *which* crop or season (per-category-level attribution is not computed). The result is for one random forest on one panel.

## Remaining for Paper 5 (not done)
DiCE (needs an environment where it imports) and other published counterfactual libraries; a margin/robustness-aware counterfactual and its cost; per-category-level attribution; the user study and its ethics approval (the largest gap: no claim about usefulness or reliance is made anywhere); the agronomist actionability table that says which features a farmer can change.
