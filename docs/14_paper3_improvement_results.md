# Paper 3 — improving the first-pass results (model-side handling + mask-conditional conformal)

*Runs (all from a clean git tree, numbers only from these files):*
`results/missing_conformal_s0_cd9bb904_4a7d3874` — Kaggle crops, 10 repeats, SHA `d3ef4b0f` (extended grid, re-run at SHA `14ba2b78` with the reference-faithful ports added; it reproduces all 7 560 numbers of the previously committed grid exactly);
`results/missing_conformal_s0_691ac0a6_e3b0c442` — sklearn *digits* (non-agricultural check), 5 repeats, SHA `83e4342a`.
*Configs:* `configs/paper3/missing_models_kaggle.yaml`, `…_digits.yaml`. *Literature context:*
`docs/research/reports/Conformal missing data improvement benchmarks.md` (**all literature claims there are search summaries, unverified**).
Protocol: stratified 50/25/25 train/calibration/test; α = 0.10; LAC score with the arg-max added to empty sets; masks drawn
independently for calibration and test; augmentation (when used) = 3 masked copies per **training** row, per-row rate U(0, 0.5),
applied after the split.

## Why this experiment
The first pass (`docs/10_paper3_conformal_results.md`) used a base model that had **never seen a missing input** (trained on complete rows,
mean-imputed at test). Its headline cost of missing data — sets of 4–5 of 22 crops at 40 % missing — was therefore partly a property of a weak
baseline. The research notes ranked "train for missingness" first, and mask-conditional calibration second (the first thing a reviewer familiar
with Zaffran et al. would ask for). This document tests both.

## Result 1 — masked-augmentation training removes most of the cost of missing data
Kaggle, XGBoost, calibrated on equally corrupted data (`marginal_matched`), 10 repeats. Accuracy; set size (coverage):

| strategy | MCAR 20 % | MCAR 40 % | MNAR 40 % | block 40 % (N,P,K together) | mixed ≤ 60 % |
|---|---|---|---|---|---|
| impute_mean (first-pass baseline) | 0.816; 1.31 (0.90) | 0.606; 3.96 (0.89) | 0.617; 3.53 (0.89) | 0.808; 1.49 (0.89) | 0.703; 2.57 (0.90) |
| impute_aug | 0.951; 1.00 (0.95) | 0.825; 1.21 (0.89) | 0.830; 1.23 (0.90) | 0.949; 1.00 (0.95) | 0.864; 1.12 (0.91) |
| indicator_aug | 0.951; 1.00 (0.95) | 0.829; 1.21 (0.89) | 0.834; 1.23 (0.90) | 0.951; 1.00 (0.95) | 0.868; 1.11 (0.91) |
| native_plain (NaN, trained complete) | 0.722; 2.26 (0.91) | 0.457; 9.21 (0.90) | 0.556; 5.57 (0.90) | 0.685; 2.44 (0.90) | 0.599; 6.44 (0.91) |
| **native_aug** (NaN, masked copies) | **0.955; 1.00 (0.96)** | **0.843; 1.16 (0.89)** | **0.847; 1.17 (0.90)** | **0.964; 1.00 (0.96)** | **0.874; 1.08 (0.90)** |

Paired against the baseline (native_aug − impute_mean, mean [95 % CI] over 10 repeats): set size at MCAR 40 % **−2.80 [−3.00, −2.59]**,
MNAR 40 % −2.36 [−2.66, −2.07], mixed −1.49 [−1.65, −1.33], block −0.49 [−0.62, −0.37], MCAR 20 % −0.31 [−0.36, −0.26];
accuracy +0.24 [+0.22, +0.25] (MCAR 40 %), +0.23 (MNAR), +0.17 (mixed), +0.16 (block), +0.14 (MCAR 20 %). Coverage differences ≈ 0.
Random forest shows the same direction: MCAR 40 % set size 5.12 → 1.26 (accuracy 0.583 → 0.829).
**Non-obvious points**
* Augmentation is what matters; *impute_aug*, *indicator_aug* and *native_aug* are within ~0.02 accuracy of each other at 40 % MCAR (native_aug highest). I have not run a paired test *between* the augmented variants, so no ranking among them is claimed.
* **Native NaN handling without exposure to missingness is model-dependent.** For XGBoost it is *worse* than mean imputation (accuracy 0.457 vs 0.606; set size 9.21 vs 3.96 at MCAR 40 %); for the random forest it is *better* (0.741 vs 0.583; 2.13 vs 5.12). This does not contradict the "native handling wins" literature, which assumes missing values are present at training time (our `native_aug`).
* The improvement persists under MNAR, block and mixed masks, which are partly outside the augmentation family (MCAR, ≤ 0.5), though `mixed` (≤ 0.6) and MNAR were not used in training.

**Generalisation check (digits, 10 classes, 64 features, 5 repeats, XGBoost):** MCAR 40 % — impute_mean accuracy 0.688, set size 2.35 → native_aug 0.890, 1.03; paired set size −1.32 [−1.58, −1.05], accuracy +0.20 [+0.17, +0.23]. Again native_plain is worse than mean imputation for XGBoost (0.606; 3.19) and better for the forest (0.863 vs 0.756 accuracy).

## Result 2 — marginal calibration hides a mask-conditional coverage deficit; bucket calibration and CP-MDA-Exact repair it
Kaggle, XGBoost, 10 repeats. "Worst bucket" = lowest coverage over missing-count buckets {0,1,2,3,4+} with ≥ 15 test rows (target 0.90):

| scenario | pipeline | method | coverage | mean set size | worst bucket |
|---|---|---|---|---|---|
| MCAR 40 % | impute_mean | clean-calibrated | 0.606 | 1.00 | 0.341 |
| | | marginal (matched) | 0.891 | 3.96 | 0.768 |
| | | bucket (matched) | 0.904 | 4.93 | 0.867 |
| | | CP-MDA-Exact | 0.911 | 5.10 | 0.881 |
| | native_aug | clean-calibrated | 0.843 | 1.00 | 0.650 |
| | | marginal (matched) | 0.894 | 1.16 | 0.749 |
| | | bucket (matched) | 0.917 | 1.54 | 0.868 |
| | | CP-MDA-Exact | 0.929 | 1.54 | 0.893 |
| mixed ≤ 60 % | native_aug | marginal (matched) | 0.903 | 1.08 | 0.655 |
| | | bucket (matched) | 0.955 | 1.50 | 0.914 |
| | | CP-MDA-Exact | 0.947 | 1.51 | 0.888 |

For `native_aug` under mixed missingness the per-bucket coverage of marginal calibration is 1.00, 0.99, 0.97, 0.93, **0.66** for 0, 1, 2, 3, 4+ missing features:
easy rows over-cover and pay for the hard ones, so the *average* looks fine. Bucket calibration removes the deficit at a size cost of ~0.4 crops (1.08 → 1.50);
**CP-MDA-Exact gives the same sizes without needing corrupted calibration data** (it re-masks complete calibration rows per test pattern) but requires a complete calibration set and the MCAR assumption.
Paired set-size reduction of masked training under bucket calibration at MCAR 40 %: −3.39 [−3.64, −3.14]; under CP-MDA-Exact −3.56 [−3.72, −3.41].
On digits (fraction buckets; buckets hold only 20–65 rows, so noisy) the same pattern appears: worst bucket 0.771 → 0.866 (impute_mean, mixed) and 0.849 → 0.886 (native_aug, mixed) with a set-size increase of 1.86 → 2.06 and 1.02 → 1.05.

## Result 3 — extended grid: MAR, LAC vs APS, CP-MDA-Nested, pattern-level coverage
Same run (Kaggle, XGBoost, 10 repeats, α = 0.10). **MAR 40 %** behaves like the other mechanisms: clean-calibrated coverage 0.627 (impute_mean) / 0.868 (native_aug) with worst bucket 0.308 / 0.613 at set size 1.00; matched marginal calibration gives native_aug accuracy 0.868, set size 1.14 (cov 0.915) versus impute_mean 0.627, 3.75 (0.908). Worst-bucket coverage under marginal calibration is 0.72 (native_aug) and 0.76 (impute_mean); bucket calibration lifts it to 0.886 / 0.863 at set sizes 1.39 / 4.80.

**Score ablation (marginal, matched).** Randomised APS over-covers and costs size: native_aug MCAR 40 % LAC 1.16 (cov 0.894) vs APS-rand 1.97 (0.954); mixed 1.08 (0.903) vs 1.90 (0.968); MAR 1.14 (0.915) vs 1.95 (0.970); impute_mean MCAR 40 % 3.96 vs 7.80. Part of the extra coverage comes from adding the arg-max to otherwise-empty sets. APS does raise worst-bucket coverage (0.89–0.93) but LAC + bucket calibration reaches ≈ 0.87–0.91 at far smaller sets, so **LAC is kept as the default**.

> **Correction (2026-12-01, after reading the authors' reference code).** The method labelled "CP-MDA-Nested" below (results key `cp_mda_nested`) is **not** the published CP-MDA-Nested. The reference code uses no sampled-mask augmentation or superset filtering; it masks every calibration row *and* the test point by the union of the row's own mask and the test pattern. What I ran is a **sampled-mask superset-selection variant** (my own baseline). Likewise, my CP-MDA-Exact is the special case of *complete* calibration rows; the reference also uses incomplete calibration rows whose mask is included in the test mask. Also, arXiv 2405.15641 (Nested\*) is by Zaffran et al.; "Fan et al." is arXiv 2512.14221 (mask-conditional weighted CP, regression code only). Paper texts themselves were not readable from here. Read the table below as "Exact-style (complete rows)" vs "superset-augmentation variant".

**CP-MDA-Exact-style vs superset-augmentation variant ("Nested" in the table) vs bucket.**

| pipeline | scenario | method | coverage | size | worst bucket | worst pattern |
|---|---|---|---|---|---|---|
| native_aug | MCAR 40 % | bucket | 0.917 | 1.54 | 0.868 | 0.973 |
| | | CP-MDA-Exact | 0.929 | 1.54 | 0.893 | 0.973 |
| | | CP-MDA-Nested | 0.989 | 2.29 | 0.981 | 0.990 |
| native_aug | mixed ≤ 60 % | bucket | 0.955 | 1.50 | 0.914 | 0.948 |
| | | CP-MDA-Exact | 0.947 | 1.51 | 0.888 | 0.948 |
| | | CP-MDA-Nested | 0.992 | 2.23 | 0.978 | 0.983 |
| impute_mean | MCAR 40 % | bucket | 0.904 | 4.93 | 0.867 | 0.839 |
| | | CP-MDA-Exact | 0.911 | 5.10 | 0.881 | 0.902 |
| | | CP-MDA-Nested | 0.949 | 6.63 | 0.907 | 0.982 |

The superset-augmentation variant is **conservative here** (coverage 0.95–0.99, ≈ +0.7 crops over Exact) because it only uses calibration rows whose augmented mask contains the test pattern; Exact and bucket sit closest to the 0.90 target. It is an upper-bound-style baseline of my own; the real CP-MDA-Nested (union masking) has not been implemented yet.

**Pattern-level coverage** is computed only for patterns with ≥ 100 pooled test rows, so it covers the *frequent* patterns (e.g. 6–8 for MCAR/mixed, 14 for MAR, 2 for block). It is therefore an optimistic, selected view (worst-pattern 0.92–0.98 for native_aug marginal) and does not reach the rare, hard patterns; the worst-*bucket* numbers above remain the stricter diagnostic.

## Result 4 — calibration-set size ablation (XGBoost, 10 repeats, α = 0.10)
Calibration set subsampled to 55 / 110 / 275 rows (full = 550; `results/missing_conformal_*` with `cal_size` in the config). Coverage; set size; worst missing-count bucket:

| pipeline · scenario · method | 55 rows | 110 | 275 | 550 |
|---|---|---|---|---|
| native_aug · MCAR 40 % · marginal | 0.931; 1.42; 0.825 | 0.925; 1.27; 0.799 | 0.906; 1.20; 0.762 | 0.894; 1.16; 0.749 |
| native_aug · MCAR 40 % · bucket | 0.955; **5.12**; 0.907 | 0.952; 2.28; 0.901 | 0.929; 1.86; 0.883 | 0.917; 1.54; 0.868 |
| native_aug · MCAR 40 % · CP-MDA-Exact-style | 0.938; 1.60; 0.906 | 0.938; 1.56; 0.899 | 0.932; 1.53; 0.897 | 0.929; 1.54; 0.893 |
| native_aug · mixed ≤ 60 % · bucket | 0.978; 6.25; 0.932 | 0.967; 1.89; 0.912 | 0.951; 1.46; 0.891 | 0.955; 1.50; 0.914 |
| native_aug · mixed ≤ 60 % · CP-MDA-Exact-style | 0.958; 1.56; 0.917 | 0.951; 1.56; 0.893 | 0.951; 1.49; 0.903 | 0.947; 1.51; 0.888 |
| impute_mean · MCAR 40 % · bucket | 0.931; 9.56; 0.855 | 0.913; 6.12; 0.851 | 0.903; 5.26; 0.835 | 0.904; 4.93; 0.867 |
| impute_mean · MCAR 40 % · CP-MDA-Exact-style | 0.920; 5.29; 0.891 | 0.903; 4.89; 0.871 | 0.913; 5.11; 0.883 | 0.911; 5.10; 0.881 |

**Reading.** The CP-MDA-Exact-style method is almost insensitive to calibration size (set size 1.53–1.60 from 55 to 550 rows): it re-masks *complete* rows per test pattern, so every pattern uses all calibration rows. Bucket calibration splits the calibration set into groups and degrades sharply with few rows (size 1.54 → 5.12 at 55 rows, because small buckets get conservative thresholds). Marginal calibration gets *more* over-covering as the set shrinks but its worst-bucket deficit (0.75–0.83) does not go away. The comparison is caveated: Exact-style has the advantage of complete calibration rows (not the realistic deployment case), and my implementation is the complete-row special case of the reference algorithm.

### Result 3b — reference-faithful CP-MDA ports (`cp_mda_exact_ref`, `cp_mda_nested_ref`)
Implemented from the authors' regression code (calibration rows used *as naturally incomplete*; Exact keeps rows whose missing set is included in the test pattern, Nested masks every row by the union of its own mask and the test pattern; LAC score with arg-max added to empty sets; the code's linear-interpolation quantile). Classification has no reference implementation, so these are **classification analogues of the reference logic**, not reproductions of a published classification algorithm; the papers were not read. XGBoost, 10 repeats, MCAR 40 % / mixed ≤ 60 %. Coverage; set size; worst bucket:

| pipeline · scenario | bucket | Exact (complete rows, mine) | **Exact-ref** | Nested superset variant (mine) | **Nested-ref** |
|---|---|---|---|---|---|
| native_aug · MCAR 40 % | 0.917; 1.54; 0.868 | 0.929; 1.54; 0.893 | 0.933; 1.70; 0.899 | 0.989; 2.29; 0.981 | 0.988; 2.27; 0.976 |
| native_aug · mixed | 0.955; 1.50; 0.914 | 0.947; 1.51; 0.888 | 0.949; 1.52; 0.891 | 0.992; 2.23; 0.978 | 0.987; 1.94; 0.966 |
| impute_mean · MCAR 40 % | 0.904; 4.93; 0.867 | 0.911; 5.10; 0.881 | 0.913; 5.39; 0.886 | 0.949; 6.63; 0.907 | 0.947; 6.55; 0.904 |
| impute_mean · mixed | 0.925; 4.08; 0.872 | 0.925; 4.06; 0.872 | 0.926; 4.09; 0.877 | 0.961; 5.24; 0.904 | 0.959; 5.02; 0.906 |

**Reading.** The faithful ports confirm the earlier picture: Exact-style methods sit near the target (0.91–0.95) at set size close to bucket calibration; Nested is conservative (0.95–0.99 coverage, +0.4–0.8 crops) because union masking only adds missingness to calibration rows. Using naturally incomplete calibration rows (Exact-ref) costs a little size (1.54 → 1.70 at MCAR 40 %, native_aug) but needs no complete calibration set; with complete rows the three Exact/Nested implementations coincide (unit-tested). The sampled-mask superset variant I built first behaves almost like the real Nested here; it stays in the grid only for continuity of numbers.

## Result 5 — shift on the simulated AgriField panel (`results/shift_panel_s0_d861d8b1_aa4d2ee3`, SHA `5f82900`, 5 repeats)
Task: identify the crop (52 classes) from N, P, K, temperature, humidity, pH, rainfall and soil moisture; random forest (100 trees); 18 980 field-days (stride 5); α = 0.10; LAC. **Simulated data**, so this describes the simulator, not fields. A non-saturated task (accuracy ≈ 0.15 against 0.019 chance), so sets are large. Coverage; mean set size (of 52); worst-class coverage:

| condition | coverage [95 % CI] | set size | worst class |
|---|---|---|---|
| random rows (same fields in train/cal/test: leaky reference) | 0.929 [0.926, 0.933] | 23.7 | 0.83 |
| leave-district-out (mean over 5 districts) | 0.925 [0.921, 0.928] | 24.0 | 0.80 (worst district 0.920) |
| **temporal, stale calibration** (train + calibrate Dec–Jun, test Sep–Nov) | **0.778** [0.774, 0.782] | 21.9 | **0.41** |
| temporal, recent calibration (months Jul–Aug) | 1.000 | **52.0 (all crops)** | 1.00 |

**Reading.** (1) Leaving a district out changes nothing (0.925 vs 0.929), as expected: the simulator applies the same rules in every district (`docs/01` §2.1c). (2) A **seasonal shift breaks the guarantee**: 0.778 coverage against 0.90 promised, with the worst crop at 0.41, while the set size stays 22: nothing in the output warns the user. (3) Calibrating on the months right before the test period restores validity only trivially: this random forest gives the full 52-crop set (the true-class probabilities after the shift are near zero, so the threshold saturates). An earlier exploratory run with XGBoost (not committed) gave coverage 0.78 at 18 crops for recent calibration, so **how well recent calibration works depends on the model**; no ranking of models is claimed. Coverage above 0.90 in the exchangeable rows (0.93) comes from adding the arg-max to empty sets and ties among saturated forest scores. (4) What this motivates: shift-aware calibration (weighted/online conformal) and the continual-learning loop of `docs/15` rather than a static calibration set; real multi-season data are needed to test it.

## How to read the first-pass numbers now
* Docs 10's "4.4–5.4 crops at 40 % missing" describes a model never trained on missing inputs. With masked training the same matched-coverage target costs ≈ 1.2 crops (marginal) or ≈ 1.5 crops (bucket-conditional) on this dataset.
* The "silent failure" finding stands and is *stronger* in one respect: even the best pipeline, if calibrated on complete data, reaches only 0.843 coverage at MCAR 40 % with a worst bucket of 0.650 while the set size stays 1.00.

## Honest status against the "research-level" bar
Compared with the reviewer-bar table in the research report (which is inference, not a venue checklist):

| Element | Now |
|---|---|
| Datasets | Kaggle crops + one non-agricultural bundled set (digits). Still **no real field data and no non-random (spatial/temporal) split**. |
| Missingness | MCAR, MAR, MNAR, block, mixed. |
| Baselines | impute-then-calibrate, bucket-Mondrian, reference-code-faithful CP-MDA-Exact/Nested analogues (Result 3b; papers unread). a superset-augmentation variant (my own; **not** the reference Nested). **No Fan et al. (arXiv 2512.14221) weighted/mask-conditional method, no non-conformal UQ baseline; neither reconstruction is checked against its paper.** |
| Metrics | Marginal and worst-bucket coverage, set size, singleton share, accuracy; repeats with t-intervals and paired differences. Pattern-level coverage for frequent patterns only (≥ 100 rows); no accuracy-at-fixed-coverage curve. |
| Ablations | Training strategy and score function (LAC vs APS) done. Calibration-set size done (Result 4). Not done: augmentation rate range. |
| Novelty | **Limited:** "train on masked data" is established; the contribution is the quantified effect on conformal set size, the mask-conditional diagnostic and honest negative findings. The literature search found no published multi-class set-size numbers under missingness to compare against. |

**Verdict: still groundwork, now with a credible method comparison.** To reach the bar: a real or spatially-split dataset, the weighted (Fan et al.) baseline, both CP-MDA reconstructions verified against the papers, and the calibration-size / augmentation-range ablations.

## Caveats
Simulated missingness only; train-mean imputation for imputed variants; one untuned XGBoost preset and one RF preset; augmentation range chosen once (≤ 0.5), not tuned; ten (Kaggle) / five (digits) repeats; no multiple-comparison correction across the many cells; `bucket_matched` over-covers somewhat (0.917–0.955) because small groups get conservative thresholds; CP-MDA-Exact's guarantee needs MCAR and was only run for MCAR 40 % and mixed (as was CP-MDA-Nested).
