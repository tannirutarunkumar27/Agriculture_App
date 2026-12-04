# Paper 3: published benchmarks, baselines and novelty for conformal prediction sets under missing sensor data (crop recommendation, classification, abstention)

**Source-access statement (read first).** Date of research: 2026-12-04. This session could NOT open arxiv.org, proceedings.mlr.press, openreview.net, ar5iv or export.arxiv.org: WebFetch returned `getaddrinfo ENOTFOUND` and curl returned `CONNECT tunnel failed, 403` from the agent proxy. These hosts must be allowed in the session's network settings for the paper texts to be read. What worked: WebSearch (returns a model-written summary of each page, so every "Cited Finding" below is **[search summary only]**, not verified against the page) and `raw.githubusercontent.com` (READMEs of reference code were read directly; those are marked **[README read]**). Nothing below is a verified quote from a paper PDF. No experimental table from the Zaffran or Fan papers was obtained. Pages not opened: arXiv 2306.02732, 2405.15641, 2512.14221, 2611.01724, 2504.12582, 2612.02928, 2608.07183, 2609.30781, 2509.xxxx tabular-foundation-model papers, the OpenReview PDF `TnZcC7GXI5`, PMLR v202 and v300 pages, Angelopoulos & Bates tutorial, Tibshirani et al. 2019, Romano et al. 2020 (APS), and the Melki et al. agriculture papers. Several arXiv IDs of 2026 papers (26xx.xxxxx) are beyond my training data; they are reported only as the search tool described them.

Built on the earlier notes in `docs/research/research_notes/Conformal missing data improvement benchmarks/` (same access problem there); this file adds the 2026 papers, the reference-code READMEs, agriculture-CP search results, the abstention literature and a novelty assessment against `docs/14` and `docs/21`.

---

## Q1. What exactly do Zaffran et al. (CP-MDA), Fan et al. and related papers claim, and do classification-specific missing-data conformal papers (2023-2026) overlap with our work?

### Takeaway
The foundation is Zaffran et al. (ICML 2023): impute-then-predict conformal is marginally valid but under-covers for some masks; CP-MDA (artificially masking calibration points to match the test mask) gives mask-conditional validity (MCV) under MCAR. The 2024 follow-up (CP-MDA-Nested*) states it covers classification, and Fan et al. (AISTATS 2026) extend validity to non-MCAR mechanisms by weighting; but every retrieved description of the benchmarks is regression (intervals). I found no paper that reports multi-class set sizes versus missing rate on tabular data, but the novelty window is narrowing: multimodal / medical / tabular-foundation-model papers from 2026 now apply CP-MDA-Nested to classification.

### Cited Findings
- Zaffran, Dieuleveut, Josse, Romano, "Conformal Prediction with Missing Values" (ICML 2023, arXiv 2306.02732): marginal coverage holds on imputed data for any missingness distribution and almost all imputation functions, but average coverage varies with the missing pattern, and conformal methods tend to under-cover conditionally on some patterns. The target is MCV (Mask-Conditional-Validity). CP-MDA (missing data augmentation) gives intervals valid conditionally on patterns despite their exponential number. CP-MDA-Exact is MCV under exchangeability + MCAR; a nested-masking variant needs an extra assumption (stochastic domination of the quantiles). Also: a quantile regression trained on imputed data is Bayes-optimal for pinball risk. — [search summary only] [ICML poster](https://icml.cc/virtual/2023/poster/23530), [arXiv](https://arxiv.org/pdf/2306.02732), [PMLR PDF](https://proceedings.mlr.press/v202/zaffran23a/zaffran23a.pdf)
- A search summary of the same paper says its approaches "also encapsulate other regression base models, and even classification", but another search summary says classification is "only mentioned in passing" and that the search found "no source that specifically covers classification with mask-conditional coverage". — [search summary only] [arXiv 2306.02732](https://arxiv.org/pdf/2306.02732)
- Zaffran, Josse, Romano, Dieuleveut, "Predictive Uncertainty Quantification with Missing Covariates" (arXiv 2405.15641, May 2024): introduces CP-MDA-Nested*, "a generalized framework ... outputting predictive sets in both regression and classification". It subsamples calibration points (e.g. those with at most two more missing values than the test point), a compromise between Exact (strict, data-hungry) and Nested (conservative). Under i.i.d. data and M independent of (X,Y) it reaches MCV at level 1-2alpha; empirically it keeps MCV under various MAR and MNAR mechanisms; the author's defense handout says it fails to empirically ensure MCV when Y is not independent of M given X and imputation is inaccurate. Subsampling to at most two more missing values shortens intervals by 5.5% marginally and 10% on fully observed points relative to Nested (regression). Experiments compare CQR against CP-MDA-Exact and Nested. — [search summary only] [arXiv 2405.15641](https://arxiv.org/pdf/2405.15641), [handout](https://mzaffran.github.io/assets/files/Talks/Zaffran_PhD_defense_handout.pdf), [slides](https://www.sfds.asso.fr/sdoc-14091-404a2fff7a9bb986680f4131f6029305-zaffran_missing_covariates.pdf)
- I could not find in any retrieved summary which classification score (LAC/APS) or which classification dataset 2405.15641 uses; whether it reports classification experiments at all is UNVERIFIED. — [search summary only]
- Reference code for ICML 2023: `prediction.py` holds CP-MDA-Exact and CP-MDA-Nested; `generation.py` generates synthetic data and missing values; `datasets.py` preprocesses the real data of the "semi-synthetic" experiments (datasets cleaned from the CQR repository of Romano et al.); notebooks `CP_NA_Synthetic.ipynb` and `CP_NA_Semi-synthetic.ipynb`. MIT licence. The README mentions no classification code. — [README read](https://raw.githubusercontent.com/mzaffran/ConformalPredictionMissingValues/main/README.md)
- Fan, Park, Vo, Brunel, "Mask-Conditional Conformal Prediction: Valid Uncertainty For All Missing Data Mechanisms" (arXiv 2512.14221, first titled "Weighted Conformal Prediction Provides Adaptive and Valid Mask-Conditional Coverage for General Missing Data Mechanisms"; PMLR v300, AISTATS 2026): "preimpute-mask-then-correct": reweights the calibration set after (multiple) imputation; claims marginal and mask-conditional validity for general mechanisms (not only MCAR); shorter intervals than MDA-style methods. Experiments: synthetic data and UCI real data under MCAR, MAR, MNAR; metrics are interval width and worst-case mask-conditional coverage. MDA-Exact may give infinite width for some masks; MDA-Nested over-estimates uncertainty. A snippet reports worst mask-conditional coverage around 89% without correction. — [search summary only] [arXiv](https://arxiv.org/abs/2512.14221), [PMLR](https://proceedings.mlr.press/v300/fan26a.html)
- Fan et al. code: scripts per setting (`run_MCAR_concrete.sh`, `run_MAR_concrete.sh`, `run_MCAR_synthetic.sh`, `run_MARMNAR_synthetic.sh`), notebooks for Concrete and synthetic results, an ablation "impute without correction", and a notebook on density-ratio estimator quality vs coverage. Regression only (Concrete, synthetic). — [README read](https://raw.githubusercontent.com/jrfan/Mask-Conditional-Conformal-Prediction/main/README.md)
- Fan et al., "Beyond Imputation: Mask-Adaptive Conformal Prediction via Tree Embeddings on General Missing Data Mechanisms" (arXiv 2611.01724, NeurIPS 2026): argues exact MCV for all patterns can make sets overly conservative/uninformative; avoids explicit imputation; coverage conditional on each coordinate's missingness with approximate guarantees and non-asymptotic bounds. Code README: experiments on synthetic, Concrete and MIMIC (300 feature columns, 3000 training pool, 1000 calibration rows, 2331 test rows from a top-50-mask test file), tree-count ablation, MICE-plus-mask table, LightGBM/XGBoost/CatBoost comparison; comparisons to Zaffran Exact/Nested and Fan Weighted CP / ARC CP are run from the external repos. — [search summary only] [arXiv](https://arxiv.org/pdf/2611.01724); [README read](https://raw.githubusercontent.com/jrfan/mask_conditional_coverage/main/README.md)
- Kong, Liu, Yang, "Fair Conformal Prediction for Incomplete Covariate Data" (arXiv 2504.12582; Statistics and Computing 2025 per one summary): nonexchangeable CP and a localized (kernel-smoothed score) variant claimed marginally and mask-conditionally valid (localized also asymptotically conditionally valid); regression framing; tables by pattern size 0-7. The authors are Kong, Liu and Yang (one earlier note used the wrong third author). — [search summary only] [arXiv](https://arxiv.org/pdf/2504.12582)
- **Classification overlaps from 2026 (novelty risk):**
  - "Conformal Prediction with Nested Modality Masks" (arXiv 2612.02928, Dec 2026): extends CP-MDA-Nested to modality masks; evaluates on AV-MNIST, CMU-MOSEI, UR-FUNNY; reports CP-MDA-Nested* giving large sets on AV-MNIST (average 7.85 and 6.50 labels in two settings) with guarantee 1-2alpha. — [search summary only] [arXiv](https://arxiv.org/pdf/2612.02928)
  - "Conformal Fusion Under Missing Modalities" (arXiv 2608.07183): argues naive split-conformal calibration has no guarantee under missing modalities and recomputing quantiles for every modality subset is combinatorial; details not seen. — [search summary only] [arXiv](https://arxiv.org/pdf/2608.07183)
  - "Conformal Calibration for Multi-Modal Regression with Missing Modalities" (Azizi, PMLR v329, 2026): disagreement score + Mondrian variant; regression. — [search summary only] [PMLR](https://proceedings.mlr.press/v329/azizi26a.html)
  - "Missingness-Aware Conformal Prediction Under Cross-Hospital Distribution Shift" (arXiv 2609.30781, You, Ou, Shi, Dai): Mondrian calibration grouped by whether a selected measurement is recorded (eICU, MIMIC-IV; mortality prediction, three predictors). Gains are mixed: median reduction of 1.9 percentage points in average worst-group coverage gap in six dataset-predictor settings; calibration by predicted risk gives smaller gaps on a broader panel; gain shrinks and reverses for one predictor on eICU per-hospital evaluation. — [search summary only] [arXiv](https://arxiv.org/abs/2609.30781)
  - OpenReview `TnZcC7GXI5` "Conformal Prediction for Tabular Prior-Data Fitted Networks with Missing Data": a summary says CP-MDA "successfully corrects the coverage across different missing patterns, even with small calibration sets" (TabPFN; likely regression). Full text not opened; a separate search for the title found nothing, so identity/venue UNVERIFIED. — [search summary only] [OpenReview](https://openreview.net/pdf?id=TnZcC7GXI5)
  - Other adjacent conformal-with-incomplete-inputs work: "Conformal Prediction with Cellwise Outliers: A Detect-then-Impute Approach" (ICML 2025, regression intervals), "Conformal Prediction with Corrupted Labels: Uncertain Imputation and Robust Re-weighting" (arXiv 2505.04733, test-time missing features with privileged information). — [search summary only] [arXiv 2505.04986](https://arxiv.org/pdf/2505.04986), [arXiv 2505.04733](https://arxiv.org/pdf/2505.04733)
- One search for "classification missing features conformal 2025" found "no specific 2025 method for classification prediction sets under test-time missingness"; the nearest hits were 2611.01724 and 2505.04733. — [search summary only]

### Inferences
- Our "classification analogues of CP-MDA Exact/Nested" are legitimately an extension of regression reference code; Zaffran 2024 claims classification sets for Nested*, so we must say the classification extension is not ours, only the tabular-agriculture application and the empirical study. UNVERIFIED until 2405.15641 is read.
- Fan et al. are the strongest competitor to our "marginal weighted conformal" baseline; ours is a marginal logistic-ratio analogue, while theirs targets mask-conditional validity, so our "weighted conformal fails on worst bucket" finding is not a statement about their method.
- The 2026 multimodal/medical papers show the idea "mask-conditional conformal for classification" is active; a reviewer will probably know them.

### Gaps
- Could not read any of the primary papers; every guarantee statement (1-2alpha, stochastic domination) is second-hand. Classification scores, datasets and numbers of 2405.15641 unknown.
- Fan et al.'s weight formula and whether they have any classification experiment: unknown.
- Whether 2612.02928 uses LAC or APS and its coverage numbers: unknown.

---

## Q2. Which benchmarks, datasets and metrics are standard so our tables are comparable?

### Takeaway
Standard metrics are marginal coverage, mask-conditional coverage (per mask or per number of missing features), worst-case coverage over masks, interval width / set size, and runtime; datasets are synthetic Gaussian plus UCI regression sets (Concrete, Bike sharing, CQR-cleaned sets) and MIMIC. No standard classification missing-data benchmark was found, so our crop tables are not directly comparable to any published number.

### Cited Findings
- Fan et al. metrics: interval width and worst-case mask-conditional coverage (mean +/- sd over repeats), runtime; Bike sharing with 15 patterns, worst-case over 32 patterns; reported figures include MDA-Exact 92.9% coverage with infinite width and MDA-Nested 91.8% coverage with average width 336.3 on Bike; synthetic worst-case coverage vs a 90% target of 89.1% +/- 1.64% (Exact) and 90.8% +/- 1.43% (Nested). The attribution of each number to a specific table was not confirmed. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221) (carried over from earlier notes `conformal_with_missing.md`)
- Zaffran 2023 experiments: synthetic (Gaussian linear model, MCAR 20% per feature per a talk slide) and semi-synthetic (CQR-cleaned UCI datasets, per README). — [README read](https://raw.githubusercontent.com/mzaffran/ConformalPredictionMissingValues/main/README.md); [slides](https://mzaffran.github.io/assets/files/Talks/CP_NA_MU.pdf) [search summary only]
- Fan et al. (NeurIPS 2026) use ten replications (indices 0-9) by default and report coordinate-wise coverage, observed-pattern coverage versus calibration count, and a tree-count ablation. — [README read](https://raw.githubusercontent.com/jrfan/mask_conditional_coverage/main/README.md)
- Kong et al.: coverage and interval length by pattern size 0-7. — [search summary only] [arXiv 2504.12582](https://arxiv.org/html/2504.12582)
- Set-size reference points for classification (non-missing): RAPS on ImageNet (ResNet-152, 100 random splits of ImageNet-Val of size 20K), APS vs RAPS average set size 19 vs 2 for a ResNeXt-101 at alpha = 10% (arXiv v1 text per search summary); APS has exact coverage via randomisation; APS is RAPS with lambda = 0. — [search summary only] [RAPS arXiv 2009.14193](https://arxiv.org/pdf/2009.14193), [Angelopoulos blog](https://people.eecs.berkeley.edu/~angelopoulos/blog/posts/conformal-classification)
- Nested* on AV-MNIST: average 7.85 / 6.50 labels (10 classes), i.e. a published multi-class set size under mask-conditional calibration (multimodal, different task). — [search summary only] [arXiv 2612.02928](https://arxiv.org/pdf/2612.02928)

### Inferences
- Our protocol (10 repeats, worst missing-count bucket, worst pattern with at least 100 rows) matches the style of the literature (mean +/- sd over about 10 repeats, worst-case coverage) but the worst-bucket definition is ours; add worst-pattern with a stated minimum n and per-pattern Exact-validity checks.
- Runtime is reported by Fan et al. (Nested "much slower" per summary) and we do not report it; cheap to add.
- To be comparable on "interval width vs set size", report singleton rate, empty/full-set rate and AV-MNIST-style average label count.

### Gaps
- Original ICML 2023 table values, datasets and repeat counts: not retrieved.
- No published set size vs missing-rate curve for tabular classification: none found, so we cannot place our 3.96 -> 1.16 number against prior art.

---

## Q3. Is there published work on conformal prediction for crop recommendation / precision agriculture / yield? What do they report?

### Takeaway
Conformal prediction appears in agriculture for image classification (weeds/crops) and yield forecasting, but I found none for tabular crop recommendation, and none on missing sensor data. Crop-recommendation UQ papers use entropy/ensembles/MC-dropout on the Kaggle set with 99%+ accuracy and no coverage guarantee.

### Cited Findings
- Melki et al., "Group-Conditional Conformal Prediction via Quantile Regression Calibration for Crop and Weed Classification" (ICCV Workshops 2023, arXiv 2308.15094): group-conditional conformal sets using environmental metadata; 90% coverage target at alpha = 0.1. — [search summary only] [arXiv](https://arxiv.org/abs/2308.15094v1), [ICCVW PDF](https://openaccess.thecvf.com/content/ICCV2023W/CVPPA/papers/Melki_Group-Conditional_Conformal_Prediction_via_Quantile_Regression_Calibration_for_Crop_and_ICCVW_2023_paper.pdf)
- Precision weeding pipeline with a conformalised image classifier guaranteeing detection of at least 90% of weeds (arXiv 2501.07185). — [search summary only] [arXiv](https://arxiv.org/html/2501.07185v1)
- Crop yield forecasting with a cross-scale mixture-of-experts and distribution-free conformal calibration (Qureshi et al., Journal of Computing and Information Sciences, a lesser-known venue). — [search summary only] [PDF](https://journals.iub.edu.pk/index.php/JCIS/article/download/4398/2593/17914)
- The search found no paper applying conformal prediction to crop recommendation. — [search summary only] (same search as above)
- Crop-recommendation UQ on Kaggle (earlier note): Alam et al., Results in Engineering 2025 vol. 26 art. 105505, 99.54% accuracy with ensemble entropy uncertainty; Kumar et al., COMPUTATIA 2026 with stacked ensemble + MC-dropout + NGBoost, 99.39%; a KDnuggets blog on 5 imputation methods at 20% MCAR on the same dataset. None report conformal coverage or graded missing rates. — [search summary only] [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2590123025015750), [Atlantis](https://www.atlantis-press.com/proceedings/computatia-26/126025672), [KDnuggets](https://www.kdnuggets.com/we-tried-5-missing-data-imputation-methods-the-simplest-method-won-sort-of)
- Adjacent: "Evaluating the Reliability of Cross-Building Load Forecasting Under Distribution Shift and Sensor Missingness" (Applied Sciences 2026) and a conformal selective triage with cost-aware deferral (Scientific Reports 2026) exist outside agriculture. — [search summary only] [MDPI](https://www.mdpi.com/2076-3417/16/16/7984), [Nature Sci Rep](https://www.nature.com/articles/s41598-026-40637-w)

### Inferences
- The agricultural-tabular niche appears empty in the sources searched; this supports an "application first" claim but the absence is from a limited search (short queries, no Scholar/Scopus).
- The Kaggle set is saturated (99%+), which is why our set-size gains come from missing-sensor handling rather than accuracy; reviewers in agriculture often discount this dataset as synthetic-like (see `docs/` datasets note). Comparison point is only qualitative.

### Gaps
- Did not search Google Scholar-type indexes (Scopus, Web of Science) for "conformal" + "soil" / "fertilizer recommendation" / "crop suitability"; a negative result is not proven.
- Melki et al. numbers (set size, coverage) not retrieved.

---

## Q4. What is novel in our Paper 3, and what is the honest novelty risk?

### Takeaway
Novel candidates are empirical and application-level: the interaction of masked training with conformal set size in multi-class tabular data, the clean-calibration under-coverage and worst-bucket diagnosis, a head-to-head with a mask-weighted marginal baseline, and the null abstention result. No new method or theory is claimed; risk of "incremental/empirical only" is high and the classification extension of CP-MDA is already claimed by Zaffran 2024.

### Cited Findings
- (Our own claims, from committed records) Set size under MCAR 40% falls from 3.96 (impute_mean) to 1.16 (native_aug) at coverage 0.89 and worst-bucket coverage 0.749 under marginal calibration; bucket and Exact-style calibration reach worst-bucket 0.868-0.893 at set size about 1.54 — `docs/14_paper3_improvement_results.md`. Clean-calibrated native_aug gets 0.843 coverage and a worst bucket of 0.650 at MCAR 40%. — `docs/14` Result 2.
- (Our own) Mask-weighted marginal repairs MCAR rate-shift marginal coverage 0.849 -> 0.894 but the worst bucket is 0.754; mask-conditional methods reach 0.85-0.90 at 40-50% larger sets. — `docs/21` section 1.
- (Our own) Abstention: conformal set size AURC 0.020 = 1-max-prob 0.020, ensemble mutual information 0.018 with overlapping intervals; missing-sensor count alone 0.026. — `docs/21` section 2. `max_rate` ablation 0.25/0.5/0.75 indistinguishable. — `docs/21` section 3.
- Published context for the abstention claim: set size is discussed as an uncertainty/abstention proxy (arXiv 2508.07556: abstain explicitly with empty sets or implicitly with oversized sets); Selective Conformal Risk Control (arXiv 2512.12844) calibrates acceptance and set size jointly; a medical-imaging paper argues size-1 sets give no coverage guarantee (arXiv 2506.18162); a triage benchmark recommends reporting set size, abstention frequency and singleton accuracy together (arXiv 2608.17712). The search found no paper comparing set-size abstention against softmax confidence by AURC. — [search summary only] [2508.07556](https://arxiv.org/pdf/2508.07556), [2512.12844](https://arxiv.org/pdf/2512.12844), [2506.18162](https://arxiv.org/pdf/2506.18162), [2608.17712](https://arxiv.org/pdf/2608.17712)
- Published context for "masked training": Fan et al. report an ablation "impute without correction" and the NeurIPS 2026 paper compares gradient boosting libraries (LightGBM, XGBoost, CatBoost); neither summary shows training-time mask augmentation as a studied variable for sets. — [README read](https://raw.githubusercontent.com/jrfan/mask_conditional_coverage/main/README.md) (inferred from README table of entrypoints)

### Inferences (novelty ledger)
- **Plausibly novel (not found in any retrieved source):** (i) quantified masked-training x conformal set-size effect in multi-class tabular data (-2.8 crops at MCAR 40%); (ii) the native-NaN XGBoost without missingness exposure being worse than mean imputation, while RF is better (model-dependent); (iii) the null result that conformal set size is no better than max-prob for abstention by AURC; (iv) agricultural tabular setting.
- **Not novel / at risk:** CP-MDA for classification (Zaffran 2024 claims it; multimodal 2026 follow-ups use it); weighted conformal under covariate shift (Tibshirani 2019; Fan 2026 do it for masks); "train on masked data" (general ML practice); Mondrian-by-bucket (standard).
- **Highest risk:** a reviewer who knows Zaffran 2024 and Fan 2026 will treat the paper as an applied benchmark, not a method contribution. The honest framing is an empirical study with negative/null results; theory-free.
- Our weighted baseline is a marginal logistic-ratio analogue, not Fan et al.'s method (self-declared in `docs/21`); do not claim to beat or reproduce them.

### Gaps
- Not able to verify that no paper studies masked training x conformal sets (search coverage limited to WebSearch summaries).
- Our Exact/Nested ports remain unverified against the original algorithm boxes; the correction note in `docs/14` stands.

---

## Q5. What is still missing for a publishable paper, and which improvements would most strengthen results?

### Takeaway
Missing: real sensor missingness or at least a real shift dataset, a second agricultural tabular dataset, faithful baselines (Zaffran Exact/Nested code, Fan weighted/ARC, Mondrian by exact pattern), runtime, theory-light justification, and code release. Most valuable cheap additions: pattern-level Mondrian baseline, adopting the published metric set, and a correctly implemented Fan-et-al. comparison.

### Cited Findings
- Reference implementations exist and are MIT-licensed for CP-MDA (mzaffran) and Fan et al. (jrfan), so baselines can be run or ported against the authors' code. — [README read](https://raw.githubusercontent.com/mzaffran/ConformalPredictionMissingValues/main/README.md), [README read](https://raw.githubusercontent.com/jrfan/Mask-Conditional-Conformal-Prediction/main/README.md)
- The NeurIPS 2026 repo states that the numbered entry points do not launch Exact, Nested, Weighted CP or ARC CP: those baselines are run from their own repos (authors' practice of comparing with the original code). — [README read](https://raw.githubusercontent.com/jrfan/mask_conditional_coverage/main/README.md)
- Fan et al. include a density-ratio estimator quality vs coverage analysis, which is exactly the weakness (effective sample size 0.26 in our mask-shift run) of our weighted baseline. — [README read](https://raw.githubusercontent.com/jrfan/Mask-Conditional-Conformal-Prediction/main/README.md) (notebook name `Quality_density_ratio_Discussion.ipynb`)
- Cross-hospital paper shows missingness-grouped Mondrian can be outperformed by grouping on predicted risk and gains can reverse across sites. — [search summary only] [arXiv 2609.30781](https://arxiv.org/abs/2609.30781)
- Newer methods emphasise that exact mask-conditional validity can be too conservative and propose tree-embedding mask-adaptive scores without imputation. — [search summary only] [arXiv 2611.01724](https://arxiv.org/pdf/2611.01724)

### Inferences (ranked improvements)
1. **Verified baselines:** run the Zaffran `prediction.py` logic and Fan et al. code as reference for Exact/Nested/Weighted; at least check the classification analogue against their unit behaviour (coverage and infinite-set behaviour). Clone via the session GitHub proxy only if repos are added; direct fetch via raw.githubusercontent works for README only (the API said repo access is not enabled).
2. **Mondrian-by-exact-pattern** baseline (with fallback to bucket when n_pattern < ceil(1/alpha)-1): the obvious reviewer question; implementable in a few lines.
3. **Second agricultural dataset and real missingness:** e.g. real regional soil/weather data (Manipur pipeline in repo), or a public IoT sensor dataset with natural dropouts; without it, results are about simulated MCAR/MAR/MNAR on a saturated 2,200-row set.
4. **Non-MCAR stress for Exact:** label-dependent masks (M depends on Y), where all published methods lose guarantees.
5. **Metrics:** add runtime, singleton/empty/full-set rate, per-pattern worst with n_min, class-conditional coverage, and a Nested*-style subsampled variant.
6. **Abstention:** add Selective Conformal Risk Control style joint calibration, MC-dropout, and report risk-coverage curves; current claim is a null result so keep it modest.
7. **Release code and run records** (README-style entrypoints as in Fan et al.) and state the effective-sample-size of weighted baselines.
8. **Theory-light:** a short proposition that bucket-Mondrian is exactly bucket-conditionally valid and a remark on 1-2alpha for Nested*, citing Zaffran; no new theorems claimed.

### Gaps
- Could not read any venue guidance on whether an empirical-only conformal paper will be accepted; likely applied venues (agriculture/AI-in-agriculture journals, workshop track) rather than ICML/NeurIPS (inference).
- No retrieved source states a minimum number of datasets for mask-conditional CP papers; the 2026 papers use synthetic + 1-2 real sets (Concrete, Bike, MIMIC) per README/summary.

---

### Not verified / do not cite without checking
- All numbers in Q1-Q3 from Fan et al., Kong et al., 2612.02928 and 2609.30781 are search summaries.
- Tibshirani et al. (2019) weighted conformal, Vovk Mondrian conformal, Romano et al. (2020) APS, and Angelopoulos & Bates tutorial were not retrieved this session apart from RAPS summaries; the general facts used above (weighted conformal for covariate shift; Mondrian gives group-conditional validity) are from background knowledge and are UNVERIFIED here.
- A GitHub notes page claiming CP-MDA-Nested covers ~85% of nominal 90% (from an earlier note) is unverified and should not be cited.
