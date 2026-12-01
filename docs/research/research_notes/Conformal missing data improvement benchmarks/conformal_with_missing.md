# Conformal prediction with missing covariates for multi-class tabular classification (state as of Dec 2026)

**Source-access caveat (read first).** Every WebFetch call failed in this session (`getaddrinfo ENOTFOUND` for arxiv.org, proceedings.mlr.press, ar5iv, pith.science, researchgate, mzaffran.github.io). arxiv.org and proceedings.mlr.press would have to be allowed in the session's network settings for the papers to be opened. Nothing below was verified by opening a paper page. All "Cited Findings" rest on WebSearch result text (an LLM-written summary of the page), so each is labelled **[search summary only]**. No claim is labelled VERIFIED. No experimental number from the original ICML 2023 paper was obtained. Everything marked **[my reconstruction]** is a standard construction written by me, not copied from a paper. Its guarantees follow standard conformal theory (Vovk Mondrian, Tibshirani et al. 2019) and were not re-located in a source this session.

Papers located by search (none opened):
- Zaffran, Dieuleveut, Josse, Romano, ICML 2023 (PMLR 202), "Conformal Prediction with Missing Values": [PMLR PDF](https://proceedings.mlr.press/v202/zaffran23a/zaffran23a.pdf), [arXiv 2306.02732](https://arxiv.org/pdf/2306.02732).
- Zaffran, Josse, Romano, Dieuleveut, "Predictive Uncertainty Quantification with Missing Covariates" (arXiv 2405.15641, 2024): [arXiv](https://arxiv.org/pdf/2405.15641).
- Kong, Liu, Yang, "Fair Conformal Prediction for Incomplete Covariate Data" (arXiv 2504.12582, 2025): [arXiv](https://arxiv.org/pdf/2504.12582).
- Fan, Park, Vo, Brunel, "Weighted Conformal Prediction Provides Adaptive and Valid Mask-Conditional Coverage for General Missing Data Mechanisms" (arXiv 2512.14221, Dec 2025), published as "Mask-Conditional Conformal Prediction: Valid Uncertainty For All Missing Data Mechanisms" (PMLR v300): [arXiv](https://arxiv.org/pdf/2512.14221), [PMLR](https://proceedings.mlr.press/v300/fan26a.html).
- Fan, Park, Vo, Brunel, "Beyond Imputation: Mask-Adaptive Conformal Prediction via Tree Embeddings on General Missing Data Mechanisms" (arXiv 2611.01724, NeurIPS 2026 poster): [arXiv](https://arxiv.org/abs/2611.01724).

---

## 1. State of the art: Zaffran et al. (ICML 2023) and the follow-ups

### Takeaway
Impute-then-predict-then-calibrate gives marginal coverage but can under-cover for particular missingness masks. Zaffran et al. define mask-conditional validity (MCV) and fix it with CP-MDA: calibration points are artificially masked to match the test mask. The 2024 paper generalises this to CP-MDA-Nested*, which explicitly covers classification. The 2025-26 papers (Kong et al.; Fan et al.) extend it beyond MCAR, but their abstracts are regression-framed. I found no paper that reports multi-class set-size benchmarks under missing covariates.

### Cited Findings
- Zaffran et al. (ICML 2023) show that conformal methods with impute-then-predict are marginally valid but tend to under-cover conditionally on some missing patterns. The target property is validity conditional on the mask, called MCV (Mask-Conditional-Validity). — [search summary only] [PMLR](https://proceedings.mlr.press/v202/zaffran23a/zaffran23a.pdf), [arXiv 2306.02732](https://arxiv.org/pdf/2306.02732)
- The ICML paper states that coverage strongly depends on the set of observed predictive features. It builds on quantile-regression-based CP (CQR) applied to impute-then-predict pipelines, and its example is under-coverage when the most important feature is missing. — [search summary only] [PMLR](https://proceedings.mlr.press/v202/zaffran23a/zaffran23a.pdf), [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- CP-MDA (missing data augmentation) artificially masks calibration data to mimic the test point's missingness. Two variants exist. **Exact**: build an ideal calibration set whose points have exactly the same mask as the test point. **Nested**: build a calibration set whose points have at least the same mask as the test point. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221), [arXiv 2306.02732](https://arxiv.org/pdf/2306.02732)
- Guarantees: CP-MDA-Exact is MCV under exchangeability and MCAR (if scores are almost surely distinct, it is exactly mask-conditionally valid with a random calibration size). CP-MDA-Nested is MCV under an extra assumption of stochastic domination of the quantiles. — [search summary only] [arXiv 2306.02732](https://arxiv.org/pdf/2306.02732)
- Practical trade-off, per later papers: Exact can output infinite intervals when too few calibration points match a mask. Nested is conservative (over-coverage, large sets). — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221), [arXiv 2504.12582](https://arxiv.org/html/2504.12582)
- Zaffran et al. 2024 (arXiv 2405.15641): the abstract says they build predictive sets valid conditionally on the missingness pattern, and introduce a generalised framework "CP-MDA-Nested*" that outputs predictive sets in **both regression and classification**. It sits between CP-MDA-Exact and CP-MDA-Nested, tuning the trade-off between coverage variance and conservativeness. Subsampling reduces the over-coverage of plain Nested. — [search summary only] [arXiv 2405.15641](https://arxiv.org/pdf/2405.15641)
- 2024 paper guarantees: under independence of the pattern M from (X, Y), the sets are valid conditionally on any pattern. The paper reports empirical MCV under various MAR and MNAR mechanisms, and to some extent when Y is not independent of M given X. A later paper says CP-MDA-Nested* is proven MCV at level 2α under MCAR. — [search summary only] [arXiv 2405.15641](https://arxiv.org/pdf/2405.15641), [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- The 2024 paper includes hardness results on distribution-free group-conditional coverage; the title of Zaffran's talk is "On the hardness of distribution-free group conditional coverage". The exact theorem was not seen. — [search summary only] [SFdS slides](https://www.sfds.asso.fr/sdoc-14091-404a2fff7a9bb986680f4131f6029305-zaffran_missing_covariates.pdf), [arXiv 2405.15641](https://arxiv.org/pdf/2405.15641)
- Limits, per a Zaffran PhD-defense handout summary: when Y is not independent of the mask given X and imputation is inaccurate, CP-MDA-Nested* does not empirically ensure MCV, and the loss is worse with subsampling. — [search summary only] [handout](https://mzaffran.github.io/assets/files/Talks/Zaffran_PhD_defense_handout.pdf)
- Kong, Liu, Yang (arXiv 2504.12582): a nonexchangeable CP method for missing covariates claimed marginally and mask-conditionally valid, plus a localized kernel-smoothed variant claimed asymptotically conditionally valid. Framed around regression (CQR, CQR-MI, CQR-MDA-Exact comparisons). In their synthetic MCAR experiments CQR-MDA-Nested gave over-coverage and longer intervals than CQR-MDA-Exact. — [search summary only] [arXiv 2504.12582](https://arxiv.org/pdf/2504.12582)
- Fan et al. (arXiv 2512.14221 / PMLR v300): "pre-impute-mask-then-correct" weighted conformal. It reweights calibration data after distributional imputation, claims approximate marginal and mask-conditional validity for general (non-MCAR) mechanisms, and reports narrower intervals than MDA-style mask-conditional methods. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- Fan et al. note that Zaffran's guarantees hold only for MCAR, and that CP-MDA-Exact needs large data while CP-MDA-Nested produces large prediction sets. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- Fan et al. (arXiv 2611.01724, NeurIPS 2026): imputation-free approach. Tree-ensemble embeddings plus the raw mask feed a regularised quantile score. Code: [github.com/jrfan/mask_conditional_coverage](https://github.com/jrfan/mask_conditional_coverage) (synthetic, Concrete, MIMIC; comparisons against MICE+mask and gradient boosting). Only the abstract and third-party summaries were seen. — [search summary only] [arXiv 2611.01724](https://arxiv.org/abs/2611.01724)
- Tabular-foundation-model use: a PR to `tabpfn-extensions` adds a `CP_missing_data` module implementing CP-MDA-Exact for TabPFNRegressor, citing an EurIPS 2025 workshop paper. This is a code proposal, not peer-reviewed. — [search summary only] [PR 231](https://gh.r-mj.com/PriorLabs/tabpfn-extensions/pull/231)
- Other 2026 work (titles seen only): "Conformal Fusion Under Missing Modalities" ([arXiv 2608.07183](https://arxiv.org/pdf/2608.07183)) and "Conformal Prediction and Conditional Coverage for Tabular Foundation Models" ([arXiv 2609.34887](https://arxiv.org/pdf/2609.34887)). Neither was inspected; relevance unknown. — [search summary only]

### Inferences
- The CP-MDA-Nested* paper (2405.15641) is the only located source that explicitly claims classification sets. It is the paper to open first for classification scores. Which score it uses (APS or LAC) was not found.
- Under MCAR, Exact and Nested differ by their calibration set, not by the score. The classification adaptation is therefore mostly a swap of score function (my reconstruction, see §2).
- All non-MCAR validity claims (Kong, Fan, the MAR/MNAR experiments of 2024) are empirical or asymptotic. Nothing located gives a finite-sample mask-conditional guarantee under MNAR.

### Gaps
- No page was opened. The exact masking rules, theorem statements, and constants (e.g. the "2α" statement) are unverified.
- The classification scores, datasets and numbers in 2405.15641 were not found.
- No located paper is a dedicated multi-class missing-feature CP benchmark. I found no 2024-25 paper combining Mondrian by pattern and class-conditional calibration with test-time missingness.

---

## 2. Exact algorithms (all [my reconstruction] unless stated)

Notation: calibration set D = {(X_i, Y_i)}, i = 1..n, with masks M_i ∈ {0,1}^d (1 = missing). Test point (x, m). `fit(·)` is an impute-then-classify pipeline trained on a separate training split. Score s(x, m, y) is for example LAC, 1 − p̂_y(impute(x, m)). A cumulative-mass score such as APS is an alternative (an APS-based variant would need randomisation or an equivalent for exact coverage). Split-conformal quantile: q̂ = the ⌈(1−α)(N+1)⌉-th smallest of N scores (q̂ = +∞ if that rank exceeds N, giving the full label set).

Standard guarantees and sample-size facts from the conformal literature (Vovk; Angelopoulos & Bates; Tibshirani et al. 2019). I did not re-locate these in a source this session.

### A. Baseline: impute-then-predict-then-calibrate
```
train: impute+classifier on train split (with its natural missingness)
calib scores: s_i = s(X_i, M_i, Y_i) using each calibration point's observed mask
q = Quantile_{ceil((1-a)(n+1))}(s_i)
set(x,m) = { k : s(x,m,k) <= q }
```
- Guarantee: marginal, P(Y ∈ C) ≥ 1−α, averaged over the mask distribution (exchangeability). Not conditional on M. Zaffran et al. show it can under-cover on some masks [search summary only].
- Cost: smallest sets of all methods. Failure: masks that are rare or hard (key feature missing) get under-covered while easy masks over-cover.

### B. Complete-calibration to incomplete-deployment mismatch (the scenario you asked about)
```
calibrate on complete rows: s_i = s(X_i, 0, Y_i); q from those
deploy on rows with mask m: set = { k : s(x,m,k) <= q }
```
- Guarantee: none under missingness. Scores with missing inputs are stochastically larger (a less confident model), so coverage falls below 1−α. For LAC, more missing features lower the p̂_y of the true class. Size of drop depends on model and imputer. I found no published number for this (see §3).

### C. Mondrian by exact mask (pattern-stratified)
```
for each calibration point: group g_i = M_i
for test mask m: S_m = {i : M_i = m}; n_m = |S_m|
q_m = Quantile_{ceil((1-a)(n_m+1))}({s_i : i ∈ S_m})   (+inf if n_m < ceil(1/a) - 1)
set = { k : s(x,m,k) <= q_m }
```
- Guarantee: P(Y ∈ C | M = m) ≥ 1−α for every m, exact and distribution-free (Mondrian conformal; exchangeability within cells). Upper bound is 1−α + 1/(n_m+1) if scores are continuous.
- Coverage conditional on a cell with n_m points is Beta(n_m + 1 − l, l), l = ⌊(n_m+1)α⌋ (standard split-conformal result), so variance ≈ α(1−α)/n_m.
- Failure mode: up to 2^d patterns. Rare patterns have n_m < ⌈1/α⌉ − 1 (9 for α = 0.1), giving q = +∞ and the full label set. This is the data-hungry failure described for Exact in the literature [search summary only].
- Note: CP-MDA-Exact (D below) differs in that it re-uses points with fewer missing values.

### D. CP-MDA-Exact (pattern reconstruction from the abstract wording)
The abstract-level description is: an ideal calibration set where every point has exactly the test mask. My reconstruction:
```
for test mask m (missing set A = {j : m_j = 1}):
  S = { i : missing_set(M_i) ⊆ A }          # calibration points with at least the same observed features
  for i in S: X~_i = X_i with features in A set to missing  (so mask = m exactly)
  s_i = s(impute(X~_i), Y_i)  with the SAME imputer and classifier
  q = Quantile_{ceil((1-a)(|S|+1))}({s_i})
```
- Guarantee [search summary only]: MCV under MCAR + exchangeability, with random |S|; M independent of (X, Y) is what makes the artificially masked points distributed like the test point.
- Cost: S is only a subset, so it is data-hungry and can output infinite sets (reported as infinite intervals for the regression case). Implementation note: scores must be recomputed per test mask. Cache by mask, since the number of distinct test masks is usually small.

### E. CP-MDA-Nested (reconstruction)
```
for test mask m:
  for ALL calibration i: M~_i = M_i OR m  (mask the extra features of m onto point i)
  s_i = s(impute(X masked by M~_i), Y_i)
  q = Quantile_{ceil((1-a)(n+1))}(s_i)
```
- Intuition (from "at least the same mask" in the sources): points have at least the test mask's missing features, so scores stochastically dominate those of true-m points. Hence conservative; the guarantee needs stochastic domination of quantiles, matching the search-summary wording.
- Cost: uses all n calibration points (finite sets) but over-covers and gives larger sets. Subsampling variants (CP-MDA-Nested*) reduce over-coverage; the exact rule was not found. In [Zaffran 2024](https://arxiv.org/pdf/2405.15641) it is a tunable bridge between Exact and Nested [search summary only].
- Caveat: my reading of how M~ is built may differ from the paper in detail. Verify against Algorithm boxes in arXiv 2306.02732 before relying on it.

### F. Pooling patterns into buckets (e.g. by number of missing features)
```
bucket(m) = number of missing features |A|  (or min(|A|, K), or a mask-type bucket by feature groups)
Mondrian cells = buckets;  q_b from calibration points in bucket b (using their natural masks)
```
- Guarantee: P(Y ∈ C | bucket = b) ≥ 1−α. Not mask-conditional: coverage within a bucket can differ across masks in the bucket (hard masks under-cover, easy masks over-cover). The mask-conditional guarantee is lost.
- Cost: fewer cells, so finite and smaller sets than C when cells are populated. Failure mode: if informativeness differs strongly between features, bucket-level coverage hides it. Kong et al. use "pattern size" 0-7 reporting [search summary only], which suggests bucketing by missing count is a natural reporting unit.
- Hybrid (my suggestion): bucket calibration by |A| but apply masking augmentation (D/E) inside the bucket to equalise mask distribution.

### G. Weighted conformal under missingness shift (Tibshirani et al. 2019, adapted)
```
w(m) = P_test(M = m) / P_cal(M = m)           # estimate P_cal by frequencies (or a classifier of mask)
p_i = w(M_i) / (sum_j w(M_j) + w(m)),   p_{n+1} = w(m) / (sum_j w(M_j) + w(m))
q = (1-a)-quantile of  sum_i p_i * delta(s_i) + p_{n+1} * delta(+inf)
set = { k : s(x,m,k) <= q }
```
- Guarantee: marginal coverage under the test mask distribution if the shift is a pure covariate shift in the sense that the distribution of (X, Y) given M is unchanged between calibration and test. For a single test mask, w is an indicator of M_i = m and G reduces to Mondrian C. It does not by itself repair scores. For the MCAR case it adds nothing beyond reweighting by mask frequency.
- Failure modes: weights are ratios of estimated probabilities, so rare masks give extreme weights, a small effective sample size, and infinite or large sets.
- Related published work: Fan et al. apply reweighting after distributional imputation and claim approximate marginal and mask-conditional validity for general mechanisms [search summary only]. I did not see their exact weight formula.

### H. Class-conditional (Mondrian by label) + mask-bucket combined
```
cell = (class k, bucket b);  q_{k,b} from calibration points with Y_i = k and bucket(M_i) = b
set(x,m) = { k : s(x,m,k) <= q_{k, bucket(m)} }
```
- Guarantee: P(Y ∈ C | Y = k, bucket = b) ≥ 1−α for each cell (Mondrian). Implies marginal coverage and class-conditional coverage.
- Cost: K × B cells. Per-cell data is about n / (K·B). With K = 10 classes, B = 4 buckets, α = 0.1, one needs at least 9 points per cell to avoid infinite sets, and about 50 or more for stable coverage (Beta variance above). Set sizes increase over marginal calibration, especially for rare classes. Practical fix: merge cells with n_cell below a threshold into a coarser cell; keep the guarantee only at the merged level.
- Failure modes: rare class × rare bucket cells are empty or tiny. For mask-exact cells (K × 2^d) it is hopeless beyond small d.

### Practical recommendation (my judgement, not from a source)
For classification with moderate d: (1) baseline A; (2) bucket F by missing count; (3) CP-MDA-Exact D with fallback to bucket F if |S| is below threshold; (4) CP-MDA-Nested E (with subsampling) as the conservative option; (5) H when class-conditional coverage is required. Report all against the mask-conditional diagnostics in §4.

### Gaps
- The exact masking rules and subsampling rule of CP-MDA-Nested* were not seen; E and D are reconstructed from abstract wording.
- Pseudo-code for the Fan et al. weighting and the Kong et al. kernel-smoothed score was not found.

---

## 3. Published numbers: coverage drop and width versus missingness rate

### Takeaway
I found only a handful of numbers, all regression benchmarks in a later paper (Fan et al.), none for classification and none for the "calibrated on complete, deployed on incomplete" mismatch. The original ICML 2023 numbers were not obtained.

### Cited Findings
- Bike sharing (15 patterns), average coverage / width: MDA-Exact 92.9% coverage with infinite width; MDA-Nested 91.8% coverage with average width 336.3. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- Same work, worst-case table over 32 patterns: MDA-Exact interval width 33.0, MDA-Nested 34.1, with overlapping coverage ranges; Nested is much slower in runtime. The table's dataset and nominal level were not stated in the snippet. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- Synthetic data, worst-case mask-conditional coverage vs 90% target: MDA-Exact 89.1% ± 1.64%, MDA-Nested 90.8% ± 1.43%. (Dataset identity, i.e. which paper table, uncertain.) — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- Kong et al.: under MCAR the "CC" (complete-case) method has coverage near 1.0 at low pattern sizes and rising with missingness; table reports average coverage and interval length by pattern size 0-7. The CC definition was not confirmed. — [search summary only] [arXiv 2504.12582](https://arxiv.org/html/2504.12582)
- Qualitative from ICML 2023 and talk: coverage "strongly depends on the set of observed features" and under-covers for patterns where important features are missing; Exact gives infinite intervals when subsampling leaves too few points. — [search summary only] [PMLR](https://proceedings.mlr.press/v202/zaffran23a/zaffran23a.pdf)
- A blog/notes page claims CP-MDA-Nested can cover only ~85% of nominal 90%. I found no peer-reviewed support; **treat as unverified and do not cite**. — [search summary only] [github notes](https://github.com/Katsurado/math-research-notes)

### Inferences
- Interval widths and coverage across the above numbers come from different datasets and mask sets and are not comparable with each other or with classification set sizes.
- The qualitative trend (set/interval size rises with the number of missing features and with conservative calibration) is consistent across sources, but no sweep over missingness rate was located for classification.

### Gaps
- No number for the complete-calibration to incomplete-deployment coverage drop was found, in regression or classification. This is the one to measure yourself with scenario B in §2.
- No published average set size versus missing rate for multi-class tasks.
- The original ICML 2023 tables (datasets, coverage, length) were not retrieved.

---

## 4. Evaluation protocols

### Takeaway
Papers evaluate on synthetic Gaussian data (linear, sometimes nonlinear) and real data, with MCAR and MAR/MNAR mechanisms. They report average coverage, interval length, and coverage conditional on mask (often per-mask or per pattern size), with repeated runs. Exact repeat counts were not located.

### Cited Findings
- Zaffran talk slide: synthetic Gaussian linear model with ε independent of X, X and ε Gaussian, and MCAR with probability 20% per feature. Repetition count not seen. — [search summary only] [Zaffran slides](https://mzaffran.github.io/assets/files/Talks/CP_NA_MU.pdf)
- 2024 paper: experiments under several MAR and MNAR mechanisms, and cases where Y depends on M given X; reports empirical mask-conditional validity. Mechanism definitions not seen. — [search summary only] [arXiv 2405.15641](https://arxiv.org/pdf/2405.15641)
- Fan et al.: datasets with 4 possible missing covariates, Bike sharing (15 patterns), worst-case over 32 patterns; reports mean ± standard deviation (e.g. 89.1% ± 1.64%), interval width, and runtime. Later paper uses synthetic, Concrete, MIMIC. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221), [arXiv 2611.01724](https://arxiv.org/abs/2611.01724)
- Metrics used: marginal coverage, mask-conditional (per mask or per pattern-size) coverage, worst-case coverage over masks, average width. — [search summary only] [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221), [arXiv 2504.12582](https://arxiv.org/html/2504.12582)

### Suggested protocol (my reconstruction, for classification)
1. Split: train / calibration / test, repeat R times (≥ 100 where affordable, with seeds); report mean ± sd.
2. Missingness (inject on calibration and test, not necessarily train): MCAR (each feature Bernoulli(ρ), ρ ∈ {0.1, 0.3, 0.5}); MAR (probability of missing feature j depends logistically on a fully observed feature); MNAR (probability depends on the feature's own value, e.g. top tail missing); label-dependent masking (P(M|Y)) to stress the independence assumption.
3. Metrics: marginal coverage; coverage conditional on mask and on missing-count bucket; **worst-case coverage over masks with at least n_min test points** (min over masks of empirical coverage, which is noisy for small masks, so report the cell size and use n_min ≥ 30–50); mean set size; fraction of empty sets and of full sets (for classification, singleton rate is a useful extra); class-conditional coverage (min over classes).
4. Compare methods A–H against the oracle where the true mask-conditional calibration is feasible.

### Gaps
- Number of repeats, MAR/MNAR definitions and real datasets of the ICML 2023 paper were not retrieved.
- "Worst-case over masks" definition was inferred from table captions only.

---

## What to open first when network access to arxiv.org / proceedings.mlr.press is allowed
1. arXiv 2405.15641: classification scores, CP-MDA-Nested* algorithm box, hardness theorem, datasets.
2. arXiv 2306.02732: CP-MDA Exact/Nested algorithm boxes, theorems, appendix tables.
3. arXiv 2512.14221 and github.com/jrfan/mask_conditional_coverage: weighting formula and reproducible benchmark code.
4. Angelopoulos & Bates (gentle introduction), Tibshirani et al. 2019, Vovk Mondrian conformal: not searched this session.
