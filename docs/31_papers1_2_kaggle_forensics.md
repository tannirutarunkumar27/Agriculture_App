# 31 — Papers 1-2: forensic test of the Kaggle crop table (why 99.5 % is a ceiling of the table, not of agronomy)

Record: `results/kaggle_forensics_s0_f428d3fb_4a7d3874/` (clean tree, git `b9927ca`; 5 x 5-fold CV). Code `cropdss/exp_kaggle_forensics.py`, config `configs/paper1/kaggle_forensics.yaml`, tests `tests/test_kaggle_forensics.py`. Data: `KG-Hybrid/data/raw/Crop_recommendation.csv` (2 200 rows, 22 crops x 100, 7 features, no duplicates).
Why: the research report (`docs/research/reports/Beating baselines and sharpening novelty.md`, literature evidence snippet-level / UNVERIFIED) found that "the table looks synthetic" is already said informally by others, and that a quantitative test with a simulated null is the part that could still be new. Provenance itself could not be checked (kaggle.com not reachable here), so everything below is about the **data's statistical structure**, not about who made it.

## Results
| test | real table | reference |
|---|---|---|
| random forest, 5x5-fold CV accuracy | 0.9951 [0.9940, 0.9962] | within-class-permuted null 0.9930 [0.9913, 0.9947]; difference +0.0021 [-0.0002, +0.0044] |
| Gaussian naive Bayes accuracy | 0.9948 [0.9938, 0.9959] | permuted null 0.9937; naive Bayes minus forest -0.0003 [-0.0011, +0.0006] |
| within-class feature correlations (22 classes x 21 pairs = 462) | mean abs r 0.0755, largest 0.29; 4.3 % of pairs with p < 0.05; **0 significant after Holm** | independence: mean abs r 0.0802 (95th percentile 0.0848); 5 % expected below 0.05 |
| within-class marginal shape (154 class-feature samples) | 106 closer to a uniform on their own range than to a normal; mean excess kurtosis -1.17 | uniform -1.2, normal 0 |
| data SIMULATED from the per-class ranges, independent uniform draws, 100 rows per class | forest 0.9951 [0.9940, 0.9962], naive Bayes 0.9946 | equals the real table |
| data simulated from per-class means and sds, independent normal | forest 0.9833, naive Bayes 0.9927 | lower than the real table for the forest |

## Reading
1. **All the class information in the table sits in the per-class marginals.** Destroying every within-class dependence (independent permutation of each feature inside each class) leaves accuracy unchanged within noise, naive Bayes (which assumes independence) matches the forest, and no within-class correlation survives multiplicity correction. A model that "learns agronomic interactions" has nothing to learn here.
2. **An independent-uniform generator over each crop's own ranges reproduces the real accuracy to the fourth decimal (0.9951), a normal generator does not** (forest 0.9833). The marginals lean uniform (106 of 154; kurtosis -1.17). This is **consistent with** data produced by sampling each feature independently within per-crop ranges, which is also what the literature snippets suggest (the uploader reportedly describes the table as augmented; UNVERIFIED). It does not prove it: agronomic ranges themselves would produce range-separated classes.
3. Consequences for the papers: (a) high accuracy on this table cannot be used as evidence of model quality, calibration quality or knowledge benefit, because 99.5 % is the table's ceiling for a model with no joint structure; (b) knowledge priors can only help where the ranges are mis-specified or data are scarce, which the learning-curve experiments (docs/16, `fewshot_priors`) test; (c) any claim of "learned interactions" or interaction-based explanations on this table must be backed by the permutation null.
4. **Limits.** Fold-level intervals treat the 25 folds as independent (optimistic; they are used only to show that real and null overlap). The marginal-shape census fits ranges and moments on the same samples. The test cannot see whether the ranges themselves were copied from field data. One table only.

## Novelty note
"The table is synthetic" is not new (UNVERIFIED snippets: a 2026 provenance/calibration manuscript, informal Naive-Bayes-matches-forest remarks). What this adds is the quantitative, reproducible battery with a permutation null, a Holm-corrected correlation test and generator nulls under one run record, so a reviewer can re-run it. Read the 2026 manuscript before claiming it as new.
