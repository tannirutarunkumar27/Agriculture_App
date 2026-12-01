# Paper 3 groundwork — conformal crop sets under missing sensors (first results)

*Run:* `python -m cropdss.run configs/paper3/conformal_kaggle.yaml` →
`results/conformal_kaggle_s0_6e0656a6_4a7d3874/metrics.json` (git SHA `9ce4c2d3`, clean tree).
*Protocol:* Kaggle Crop_recommendation (2 200 rows, 22 crops), 20 repeats of a stratified
50 / 25 / 25 train / calibration / test split; random forest and XGBoost (100 trees, untuned);
split conformal at α ∈ {0.01, 0.05, 0.10}; missing sensors = MCAR cells (20 % / 40 %) filled with train means.
All values below are α = 0.10 (target coverage 0.90), mean over 20 repeats, 95 % t-interval in the file.

## What was found

**1. Standard LAC conformal holds its promise on clean data but returns empty sets.**
Clean coverage 0.908 [0.901, 0.915] (RF) and 0.905 (XGB) — on target. But 9.2 % / 9.5 % of the sets are
**empty**: forest probabilities saturate (most calibration samples have p_y = 1.0 exactly), so the
threshold collapses to 0 and any test sample with top probability < 1 gets nothing. An empty answer
is unusable for a farmer.

**2. Adding the arg-max class to empty sets (`lac_nonempty`) fixes that and exposes the real danger.**
Clean: coverage 0.994, every set a singleton (set size 1.00) — conservative, equal to top-1 accuracy.
Under missing sensors *without* recalibration (the "mismatched" case — exactly what a deployed system
would do), coverage falls to **0.816 (20 % missing)** and **0.595 (40 % missing)** for RF
(XGB 0.825 / 0.614), against a promised 0.90 — **while the set size stays at 1.00**. The system keeps
returning one confident crop that is right only ~82 % / ~60 % of the time. The guarantee needs
exchangeability; missingness breaks it silently.

**3. Calibrating on equally corrupted data restores the guarantee, at a visible price.**
LAC "matched": coverage 0.908 / 0.915 (RF) at **mean set size 1.47 (20 % missing) and 5.41 (40 % missing)**
out of 22 crops; singleton share falls from 100 % to 62 % to 8 %. This is the honest uncertainty cost of
missing data, and it is the quantitative basis for an **abstain / "get a soil test" rule** (set size large ⇒
ask for more data).

**4. Randomised APS is more adaptive but larger.** `aps_rand_nonempty`: clean coverage 0.998 (size 1.10);
mismatched 20 % → 0.959 (size 2.69), 40 % → 0.872 for RF but 0.964 for XGB (size 9.66) — model-dependent,
which is itself a finding: *whether a score "survives" shift is not stable across base models.*

**5. Marginal coverage hides weak classes.** Worst-class coverage is only 0.56 (RF, clean LAC) and 0.68–0.69 under matched
calibration although marginal coverage is 0.91 — per-class n ≈ 27 per repeat is small, but the pattern
supports **class-conditional / Mondrian conformal** as a design requirement.

## Caveats (please read before quoting any number)
* **Saturated benchmark.** On clean Kaggle data nearly everything is a singleton at ≥ 99 % accuracy;
  the clean rows say little. The informative rows are the missing-data ones.
* **Simulated missingness only:** MCAR, train-mean imputation, applied independently to calibration and test.
  MAR/MNAR and block missingness (`cropdss.missingness`) are implemented but not yet run here.
* **`lac_nonempty` is conservative by construction** (coverage ≥ nominal when exchangeable); its clean
  coverage 0.994 is not "better than 0.90", it is point accuracy.
* **First pass, untuned base models, one split protocol, no real farm data.** Not a publishable result
  by itself; it is the experimental scaffold for Paper 3 and a motivation for abstention.
* **Two artefacts were found and fixed during this work** (empty LAC sets; degenerate non-randomised APS where
  nearly all 22 crops are returned) and are documented in `tests/test_conformal.py`. The first run's dramatic
  "21 % coverage" under 40 % missing was largely the empty-set artefact; the corrected, comparable number is 59.5 %.
* The test suite also caught an off-by-one in the conformal threshold (`np.quantile(..., "higher")` returned the 92nd
  instead of the 91st order statistic for n = 100, α = 0.1). Fixed to the exact order statistic.

## Consequences for the plan
1. Paper 3's core claim becomes concrete and testable: *conformal sets must be calibrated under the same missingness
   process as deployment, and set size is the uncertainty signal that triggers abstention.*
2. Next experiments: MAR / MNAR / block ("no lab test: N, P, K missing together") missingness; class-conditional (Mondrian)
   conformal; native-missing GBDT vs imputation vs mask-aware models; weighted conformal under covariate shift;
   non-saturated data (real labels, `docs/02_roadmap_and_papers.md`).
3. Serving design (`docs/04_system_design.md`): output the set, its size and the `abstained` flag; never a bare single crop.
