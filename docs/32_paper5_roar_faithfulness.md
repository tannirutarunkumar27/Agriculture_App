# 32 — Paper 5: ROAR / ROAR-KAR retraining check (a non-circular faithfulness test)

Record: `results/roar_s0_5e8ad7f2_ed4b23b2/` (clean tree, git `577f58a`, 3 repeats). Code `cropdss/exp_roar.py`, config `configs/paper5/roar.yaml`, tests `tests/test_roar.py`.
Why: docs/24 found local sampling Shapley no better than global permutation importance under deletion/insertion (0.295 vs 0.298). Both curves use the same fixed model and value function as Shapley itself, so a tie there is partly structural (the research report, snippet-level evidence: removal tests have an out-of-distribution problem, Hase et al. 2021; ROAR retrains, Hooker et al. 2019). Here the model is **retrained** after the ranked features are replaced by their training mean (ROAR: remove the top-k per row; KAR: keep only the top-k per row).
Rankings: `local_shap` (per-row interventional TreeSHAP), `global_perm` (one order from permutation importance on held-out training rows), `global_shap` (mean |TreeSHAP|), `random` (fresh order per row). Tasks: Kaggle crop table (random forest, accuracy) and the DES national yield panel (random forest regressor on 8 lag features, MAE of log yield, test 2017-18). The retrained forests use 800 sampled training rows per repeat and 50 trees, so absolute scores are lower than the full-data baselines (Kaggle 0.995 -> 0.988 subsample; yield MAE 0.281 -> 0.294).

## Results (mean of 3 repeats; difference = local - global_perm with 95 % t interval over repeats)
Kaggle, KAR (keep only the top-k features; higher accuracy = ranking found the sufficient features):
| k | local TreeSHAP | global perm. | random | local - global |
|---|---|---|---|---|
| 1 | **0.717** | 0.316 | 0.209 | **+0.401 [+0.348, +0.454]** |
| 2 | 0.933 | 0.713 | 0.405 | +0.221 [-0.155, +0.596] |
| 3 | 0.987 | 0.917 | 0.593 | +0.070 [-0.037, +0.178] |
| 4-6 | 0.99 | 0.98-0.99 | 0.77-0.95 | <= +0.016 (intervals include 0) |

Kaggle, ROAR (remove the top-k; a better ranking gives LOWER accuracy): local 0.958 / 0.923 / 0.885 / 0.707 / 0.476 / 0.212 for k = 1..6 against global perm 0.975 / 0.918 / 0.825 / 0.660 / 0.344 / 0.146 and random 0.954 / 0.897 / 0.788 / 0.602 / 0.406 / 0.228: **removing the locally top-ranked features hurts no more than removing random ones (k = 1: +0.004 [-0.006, +0.013] above random; k = 2: +0.026 [+0.003, +0.049], i.e. slightly LESS damage than random, the wrong direction for a good ranking), and differences between local and global removal have intervals containing 0** at every k.
Yield: ROAR and KAR curves of local and global orders are within noise at every k (e.g. KAR k = 7: local 0.300 vs global 0.293, difference +0.006 [+0.003, +0.009] i.e. global slightly better); both are far better than random at small k (KAR k = 1: 0.35 vs 0.77).

## Reading (honest)
1. **On the Kaggle table the local ranking is more faithful than a global one in the KAR sense:** the single feature that local TreeSHAP keeps per row recovers 0.72 accuracy, a global top-1 recovers 0.32 (interval of the difference excludes 0). This is expected from the table's structure (docs/31): each crop is identified by the ranges of different features, so a per-row ranking can pick the feature that separates that row's crop, whereas a global order cannot. The earlier deletion/insertion tie therefore **understated** the local-global gap on this table; it should not be quoted as "local explanations add nothing".
2. **In ROAR (removal) the local ranking is not better than random removal** at small k on the Kaggle table: removing one or two features barely hurts any retrained model because other features carry the class (redundancy), so removal-based ROAR cannot confirm the ranking here. ROAR is insensitive on this table; KAR is the informative variant.
3. **On the yield panel local and global rankings are equivalent** (the model is dominated by last year's yield; ranking is nearly identical for every row), consistent with docs/24 (Shapley ~ global importance 0.295 vs 0.298).
4. Three repeats give wide intervals at middle k; only the Kaggle KAR k = 1 contrast is clear. Integer-coded features were not used in the yield task (the categorical codes are excluded), so docs/24's concern about integer codes is avoided here, not resolved.
5. TreeSHAP here is interventional with 20 background rows (cost control); the explained model is the random forest, not the XGBoost model of docs/24.

## Consequence for Paper 5
Claim the faithfulness audit as: (a) deletion/insertion alone cannot separate local from global attributions (circular); (b) retraining-based evidence shows local attributions matter on a table where different classes use different features (Kaggle KAR), and do not on a panel dominated by one feature (yield). Do not claim local Shapley is "better" in general. Open: ROAR on more models/datasets with more repeats, a synthetic ground-truth benchmark, conditional/on-support replacement, categorical-aware attribution.
