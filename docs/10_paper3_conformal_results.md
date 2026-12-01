# Paper 3 groundwork — conformal crop sets under missing sensors (results)

*Run:* `python -m cropdss.run configs/paper3/conformal_kaggle.yaml` →
`results/conformal_kaggle_s0_fd550283_4a7d3874/metrics.json` (git SHA `f8d1e310`, clean tree).
This run **supersedes** the first one (`…6e0656a6…`): the MCAR numbers reproduce bit-for-bit, and it adds MAR, MNAR,
block missingness and class-conditional conformal.
*Protocol:* Kaggle Crop_recommendation (2 200 rows, 22 crops), 20 repeats of a stratified 50 / 25 / 25 train /
calibration / test split (**25 test rows per crop per repeat**); random forest and XGBoost (100 trees, untuned); split
conformal at α ∈ {0.01, 0.05, 0.10}; missing cells filled with train means. Missingness kinds: **MCAR**; **MAR**
(probability rises with temperature, which is always observed); **MNAR** (a value's own size drives its chance of being
missing); **block** (N, P, K missing *together* — "no lab soil test"). For `block` the rate is the **share of rows** without a
soil test (so only 3/7 of cells), which is not comparable to the cell-level rate of the other kinds. Values below are RF,
α = 0.10 (target coverage 0.90), means over 20 repeats (95 % intervals are in the file).

> **Update (2026-12-01).** The first-pass base model was never trained on missing inputs, so the set sizes quoted below as "the cost of missing data" (4.4–5.4 of 22 crops at 40 % missing) are largely a property of that weak baseline. With masked-augmentation training the same matched-coverage target costs ≈ 1.2 crops (≈ 1.5 with bucket-conditional calibration). See `docs/14_paper3_improvement_results.md`. The coverage-failure and class-conditional findings below still stand.

## What was found

**1. Standard LAC conformal holds its promise on clean data but returns empty sets.**
Clean coverage 0.908 (RF), 0.905 (XGB) — on target — but 9.2 % / 9.5 % of the sets are **empty**: forest probabilities saturate
(most calibration samples have p_y = 1.0 exactly), the threshold collapses to 0 and any test sample with top probability < 1 gets
nothing. All later rows use the "add the arg-max class to empty sets" variant (`*_nonempty`), which can only raise coverage.

**2. Without recalibration, missing sensors break the guarantee silently — whatever the missingness kind.**
Coverage of the non-empty LAC set with a clean-calibrated threshold (target 0.90), set size stays **1.00** throughout:

| missing | MCAR | MAR | MNAR | block (share of rows) |
|---|---|---|---|---|
| 20 % | 0.816 | 0.823 | 0.817 | 0.861 |
| 40 % | 0.595 | 0.614 | 0.613 | 0.727 |

The system keeps returning one confident crop that is right only 60–86 % of the time. At equal cell-level rate the *kind*
of missingness (MCAR / MAR / MNAR) makes little difference to coverage; losing N, P, K together costs less than losing the
same share of rows' cells at random because the other four features still carry most of the class information (block rows
affect only 3 of 7 columns). Per-kind differences should not be over-read: single base model, imputation by train mean.

**3. Calibrating under the same missingness restores marginal coverage, and the cost is set size.**
Matched LAC: coverage 0.903–0.915 for every kind; mean set size 1.4–1.5 crops (20 % cell-level), **4.4–5.4 of 22 crops (40 %)**,
and for block 1.12 (20 % of rows) / 1.91 (40 %). Singleton share falls from 100 % to 62–67 % to 8–15 % (cell-level), 89 % / 53 %
(block). Set size is therefore a measurable uncertainty signal for an "abstain / get a soil test" rule.

**4. Marginal coverage hides badly covered crops; class-conditional conformal repairs them at a price.**
*Noise floor first:* with 25 test rows per crop, the *minimum* of 22 empirical per-class coverages is biased low even for a perfect
method — a binomial calculation gives an expected minimum of **0.773 when the true per-class coverage is 0.90**, 0.854 at 0.95.
So "worst-class coverage" must be read against ~0.77–0.85, not against 0.90.
Matched calibration, worst-class coverage (marginal → class-conditional): MCAR 40 % 0.68 → 0.76; MNAR 40 % 0.63 → 0.78;
MAR 40 % 0.65 → 0.75; **block 40 % 0.48 → 0.81**. The marginal values are clearly *below* the noise floor (some crops are
genuinely under-covered); the class-conditional values sit at/near it (consistent with per-class coverage ≈ 0.90–0.95).
Price: sets grow, e.g. MCAR 40 % 5.41 → 7.46 crops and singleton share 8 % → 0 %; block 40 % 1.91 → 2.09; class-conditional overall
coverage is 0.93–0.95 (conservative because of the per-class thresholds and the non-empty rule). XGBoost shows the same pattern
(worst-class 0.51–0.64 → 0.74–0.76).

**5. Randomised APS** (`aps_rand_nonempty`, in the file) is larger and model-dependent; non-randomised APS is degenerate on
saturated probabilities (documented in `tests/test_conformal.py`) and is not used.

## Caveats (read before quoting any number)
* **Saturated benchmark.** On clean Kaggle data nearly every set is a singleton at ≥ 99 % accuracy; the informative rows are the
  missing-data ones. All missingness is **simulated**; imputation is train-mean (a mask-aware or native-missing model may behave
  very differently — Paper 3's planned comparison).
* **Not comparable rates:** block's rate is the share of *rows* lacking N, P, K; the others are cell-level shares.
* **`*_nonempty` is conservative by construction** (clean coverage 0.994 equals point accuracy; it is not "better than 0.90").
* **Worst-class coverage is a noisy, biased-low statistic** at 25 test rows per crop (see item 4); do not compare it to the nominal level.
* One split protocol, untuned base models, no real farm data, no multiple-testing correction across the many cells tabulated.
* Three defects were found and fixed along the way (all documented in `tests/test_conformal.py`): an off-by-one in the conformal threshold
  (`np.quantile(…, "higher")` returned the 92nd instead of the 91st order statistic for n = 100, α = 0.1), empty LAC sets, and a degenerate
  non-randomised APS. The first run's "21 % coverage" under 40 % MCAR was largely the empty-set artefact; the corrected figure is 59.5 %.
  (An earlier version of this document also said "n ≈ 27 per class"; the correct figure is 25.)

## Consequences for the plan
1. Paper 3's core claim is concrete and testable: **conformal sets must be calibrated under the deployment missingness process; set size is
   the uncertainty signal that triggers abstention; class-conditional calibration is needed because marginal coverage hides weak crops.**
2. Still to do: native-missing GBDT and mask-aware models vs imputation; weighted conformal under covariate shift; selective-risk /
   abstention curves (coverage–size trade-off as a policy); non-saturated real data (`docs/research/reports/Research plan inputs and data access.md`).
3. Serving design (`docs/04_system_design.md`): return the set, its size and the `abstained` flag, never a bare single crop.
