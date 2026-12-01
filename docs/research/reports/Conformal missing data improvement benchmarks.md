# Conformal prediction under missing inputs and few-shot knowledge priors: how our first-pass results compare with the literature, and what to build next

Report date: 2026-12-01. Scope: Kaggle Crop_recommendation (2,200 rows, 7 numeric features, 22 crops), Paper 3 (conformal sets under missing inputs) and Paper 2 (knowledge priors for few-shot learning).

---

## 0. Reliability caveat and label legend (read first)

This report is a synthesis of four researcher notes in `docs/research/research_notes/Conformal missing data improvement benchmarks/`:
`conformal_with_missing.md`, `learning_with_missing.md`, `fewshot_tabular_priors.md`, `agriculture_evidence_bar.md`. I ran no new searches.

**All four researchers could read only search-result summaries.** Direct fetches of arxiv.org, proceedings.mlr.press, proceedings.neurips.cc, huggingface.co, docs.priorlabs.ai, xgboost/lightgbm readthedocs, and publisher sites all failed. Only GitHub and PyPI pages were opened, and even those came back through a summarizer, not as raw text. A search summary is a model-written paraphrase of a page and can be wrong in detail. No paper's full text, tables or theorems were read by anyone. Consequences:

- Almost every literature claim below is **[search summary only]**. None is upgraded to fact here.
- No experimental table from Zaffran et al. (ICML 2023 or the 2024 follow-up) was obtained. Every comparison with "the literature" is therefore qualitative at best.
- Some source dates in the notes (TabPFN-3 / 3.5, arXiv IDs 26xx.xxxxx, PyPI "10.3.0, Nov 26 2026") are later than the researchers' own prior knowledge. They are reported as the pages state them and not independently checked.

Labels (kept exactly as the notes use them):

| Label | Meaning |
|---|---|
| **VERIFIED** | The researcher opened the page (GitHub README or PyPI) via WebFetch. Note the notes' own caveat: the fetch returns a small-model summary, not raw text, so exact wording and licence text were not seen. Only the TabPFN / TabICL GitHub and PyPI items carry this label. |
| **[search summary only]** | Taken from web-search result text. The underlying page was not opened. |
| **[inference]** | Reasoning by the researcher or by me (the report writer), not a sourced claim. Items I added during synthesis are marked "[inference, writer]". |
| **[my reconstruction]** | Pseudo-code or construction written from standard conformal theory and abstract-level wording, not copied from a paper. Must be checked against the original algorithm boxes before use. The notes use this label; I keep it for every pseudo-code block below. |

**Unsupported claim, do not cite:** a blog/notes page (github.com/Katsurado/math-research-notes) claims CP-MDA-Nested covers only about 85% at a nominal 90%. No peer-reviewed support was found. It is **unverified and must NOT be cited**, in this project or any manuscript.

**Corrections to the brief (from the researchers):**
- Le Morvan et al., "What's a good imputation to predict with missing values?" is **NeurIPS 2021** (arXiv 2106.00311), not 2020. NeuMiss (NeurIPS 2020) is a different Le Morvan et al. paper and was not retrieved.
- The imputation benchmark ("A benchmark for data imputation methods", Frontiers in Big Data 2021) is by **Jäger, Allhorn, Bießmann**, not Schmid/Bischl.

---

## 1. Bottom line

1. **The literature gives us almost nothing to compare our numbers against.** The researchers found no published classification set-size numbers for multi-class conformal under missing covariates. They found no published conformal coverage on the Kaggle crop-recommendation data. They found no published number, in regression or classification, for the "calibrate on clean, deploy on incomplete" coverage drop. Our 0.82/0.60 coverage and 1.4-1.5 / 4.4-5.4 set-size figures are, as far as these searches go, new reference points, not replications. "As far as these searches go" matters: absence in a summary-level pass is not proof of absence.
2. **What the literature does give us is qualitative agreement and a method menu.** Marginal split-conformal on imputed data stays marginally valid but can under-cover for particular missingness masks. Zaffran et al. name the target property mask-conditional validity (MCV) and fix it with CP-MDA-Exact / Nested. A 2024 follow-up (CP-MDA-Nested*) is the only located paper that claims classification sets. All of this is [search summary only].
3. **Our first pass reports marginal and class-conditional coverage but, per the summary we were given, not mask-conditional coverage.** That is the single most important missing diagnostic. A reviewer who knows Zaffran et al. will ask for it first. Our calibrated-on-corrupted result (coverage 0.90-0.92) is the "impute-then-predict-then-calibrate" baseline (method A in section 5.2), which the literature says is marginally valid but not mask-conditionally valid [search summary only].
4. **Paper 2's results are best read as an honest null/negative result.** Independent EcoCrop/AgriField envelopes gave no gain beyond shuffled controls, hard masks hurt, and only a leaky oracle mask helped (about +5 points at 5 shots). That pattern is predicted by the deletion-risk argument for product pooling (section 5.5), and a leaky oracle by construction cannot be claimed as a result. The literature on LLM or knowledge priors in tabular few-shot warns that priors can conflict with data and recommends validating their influence [search summary only].
5. **Ranked next steps** (details in section 5): (1) model-side grid: native-NaN GBDT vs mean+indicator vs masked-augmentation training; (2) mask-conditional conformal by missing-count bucket, then CP-MDA-Exact/Nested; (3) class x mask-bucket Mondrian with merge fallback; (4) post-hoc logit/prior adjustment or class-balanced loss, with smoothed or linearly pooled knowledge priors; (5) TabPFN/TabICL as optional blend members; (6) non-MCAR mechanisms, weighted conformal (Fan et al.) and an abstention policy.

---

## 2. Where our results sit against the published literature

### 2.1 Comparability table

| Our first-pass result | Closest published item | Can we compare numbers? |
|---|---|---|
| Clean split-LAC coverage 0.908 at nominal 0.90, 9% empty sets | Split-conformal finite-sample theory (Vovk; Angelopoulos & Bates, cited in the notes as standard, not re-located in a source). | Coverage within about 1 point of nominal is the expected behaviour [inference]. No Kaggle crop-recommendation conformal coverage exists in the literature found, so there is **no same-dataset comparator**. Empty sets are a known property of the LAC score [inference, writer; the notes only suggest reporting "fraction of empty sets"], so report the rate and consider a variant that always includes the top-1 label. |
| Clean-calibrated sets under 20%/40% missing: coverage 0.82/0.60, set size stays 1 | Zaffran et al. (ICML 2023): coverage "strongly depends on the set of observed predictive features" and "dramatically" under-covers when the most important variable is missing [search summary only]. The researcher's scenario B: scores with missing inputs are stochastically larger, so coverage falls below 1-alpha [my reconstruction]. | **Qualitative agreement only.** The notes state plainly that no published number for this complete-calibration to incomplete-deployment drop was found, in regression or classification. Set size staying at 1 while coverage falls to 0.60 means the model stays confident on imputed inputs (over-confidence); with singleton sets, coverage is roughly accuracy [inference, writer]. |
| Calibrating on equally corrupted data restores 0.90-0.92 coverage; size 1.4-1.5 at 20%, 4.4-5.4 of 22 crops at 40% | Zaffran et al.: impute-then-predict-then-calibrate is marginally valid for any missingness distribution; uncertainty grows with the number of missing values [search summary only; the "more missing values, larger uncertainty" line is from the 2024 paper, arXiv 2405.15641, search summary only]. | Qualitative agreement. **No published classification set-size number under missingness exists to compare 1.4-1.5 or 4.4-5.4 against** (the researchers' explicit finding). No sweep over missingness rate for multi-class tasks was located. |
| Marginal conformal under-covers some classes; class-conditional conformal repairs it at a size cost | Mondrian / class-conditional conformal: P(Y in C | Y=k) >= 1-alpha per class, exact and distribution-free [my reconstruction of standard theory, method H]. Agricultural group-conditional work: Melki et al., ICCV 2023 workshop (weed/crop images) [search summary only, numbers not seen]. | Standard, expected behaviour. No published crop-recommendation number to compare against. |
| Paper 2: envelopes no better than shuffled controls; hard masks hurt; leaky oracle +5 points at 5 shots | TabLLM: knowledge helps when semantics are meaningful; TabLens/LLMTabBench: extra few-shot examples can conflict with prior knowledge and degrade performance; Statsformer: set the prior's influence by validation [all search summary only]. Robust-Bayesian mixture priors against prior-data conflict [search summary only]. | No published number at 5 vs 20 shots for tabular multiclass knowledge priors (researchers' gap). Shuffled-control design is good practice; whether it is standard in this literature was not found [inference]. |

### 2.2 Published numbers the notes did retrieve, and why they are not comparable

All are [search summary only]. None is on classification set size under missingness.

- **Regression, mask-conditional conformal (Fan et al., arXiv 2512.14221):** Bike sharing (15 patterns): MDA-Exact 92.9% coverage with infinite width; MDA-Nested 91.8% coverage, average width 336.3. Worst case over 32 patterns: interval width 33.0 (Exact) vs 34.1 (Nested). Synthetic worst-case mask-conditional coverage vs 90% target: MDA-Exact 89.1% +/- 1.64%, MDA-Nested 90.8% +/- 1.43% (which table this belongs to is uncertain). These are regression interval widths on different datasets and mask sets. They are useful only to show that Exact can return infinite intervals when too few calibration points match a mask, and that Nested costs width.
- **Kong et al. (arXiv 2504.12582):** under MCAR, complete-case coverage near 1.0 at low pattern size and rising with missingness; CQR-MDA-Nested over-covers with longer intervals than CQR-MDA-Exact. The "CC" definition was not confirmed. Regression-framed.
- **Agricultural conformal numbers (not under missingness):** AgroX-MoE-CP yield: about 0.90 coverage at 0.90 nominal, mean width about 1.66 t/ha on a synthetic 1M-record micro dataset (so weak evidence of real-field validity) and about 8.88 t/ha on the FAO panel. HSE-GNN-CP: 80.72% empirical coverage at nominal 80% vs 40.03% uncalibrated. The only classification set sizes in the agricultural material are from the UCR "Crop" satellite time-series dataset with the ERAPS method: alpha=0.05 gives about 0.96 coverage with mean set size 4.68; alpha=0.2 gives about 0.82 with mean set size 1.80. That is a different task and different class count, so **do not place our 4.4-5.4 of 22 next to 4.68**; at most it shows that set sizes of a few labels at high coverage appear in other applied classification work.
- **Crop-recommendation accuracies on the Kaggle set (no missingness, no conformal):** Alam et al. (Results in Engineering 2025) 99.54% with entropy-based uncertainty (one summary says "variance", another "entropy": unresolved); Kumar et al. (COMPUTATIA 2026) 99.39% with MC-dropout/NGBoost; other papers 99.09% (Random Forest) vs 90.9% (Naive Bayes) and 99.9% (ensemble). Single random split, no CIs, as far as the summaries show.
- **Missingness on this dataset:** only an informal KDnuggets blog (20% MCAR, five imputers, mean imputation "won" for prediction but destroyed feature relationships) and a CEUR paper that adds synthetic data to simulate sensor issues. Qualitative, single rate, not peer reviewed.
- **Imputation / augmentation numbers:** on 15 OpenML-CC18 datasets under MCAR from 0% to 70% missingness, ROC-AUC declines by 0.1188 for MIRRAMS, 0.2820 for XGBoost with mean imputation, and 0.0603 for the paper's own model (arXiv 2605.06290). These are that paper's own runs and go far above our 20-40% range. Not usable as a comparator.

### 2.3 What the researchers could not find (state plainly in any manuscript)

- No published classification set-size numbers for multi-class conformal under missing covariates.
- No published Kaggle crop-recommendation conformal coverage.
- No published number for coverage loss when calibrating on complete data and deploying on incomplete data (regression or classification).
- No direct 20%/40% MCAR native-vs-mean-imputed accuracy numbers for GBDT, no 22-class setting, no MNAR GBDT numbers.
- No benchmark of native vs imputed handling on classification ECE or conformal set size.
- No paper on abstention / selective prediction / "ask for more data" for crop recommendation.
- No 5- or 20-shot, 22-class benchmark of TabPFN vs tuned GBDT, and no quantitative knowledge-prior gain at 5 vs 20 shots for tabular multiclass.
- The original ICML 2023 tables and the CP-MDA-Nested* classification scores/datasets/numbers were not retrieved.

---

## 3. Research-level versus groundwork: the bar as the notes describe it

### 3.1 What the literature itself sets as the methodological bar

- Zaffran et al. (ICML 2023) experiment on synthetic, semi-synthetic (meps_19, bio, concrete, bike) and real critical-care data, and report that both methods "dramatically undercover when the most important variable is missing", worse as more features go missing [search summary only]. Their evaluation metrics: marginal coverage, mask-conditional (per mask or per pattern-size) coverage, worst-case coverage over masks, average width [search summary only].
- The 2024 follow-up evaluates several MAR and MNAR mechanisms and cases where Y depends on the mask given X, reporting empirical MCV [search summary only]. Fan et al. (AISTATS 2026 per the evidence note; PMLR v300) report mean +/- standard deviation, interval width and runtime [search summary only].
- Limits that a reviewer will know: CP-MDA guarantees are for MCAR; CP-MDA-Nested* is MCV only at level 2alpha under MCAR; Exact needs many calibration points per mask; Nested is conservative; when Y depends on the mask given X and imputation is poor, Nested* does not empirically ensure MCV [all search summary only]. All non-MCAR validity claims (Kong, Fan, the 2024 MAR/MNAR experiments) are empirical or asymptotic [inference, researcher].

### 3.2 Reviewer-bar synthesis (partly inference; the notes say so explicitly)

The agricultural evidence note states the following is "my judgement, not sourced from a venue checklist". No venue-specific reviewer checklist was found, and author guidelines were not opened. Treat the table as **[inference]**, not as a publication rule.

| Element | Groundwork (what we have now) | Research-level bar [inference] |
|---|---|---|
| Data | Kaggle Crop_recommendation only. The Kaggle set alone is "groundwork". The Computers and Electronics in Agriculture guidance, as summarised, says applying an existing technology to a new crop is not innovation [search summary only]. | Two or three datasets, including real field or multi-site data with non-random (spatial / temporal / group) splits. |
| Missingness | One mechanism, 20% and 40% cells (appears MCAR) | Explicit MCAR, MAR, MNAR (and label-dependent masking) at several rates (for example 10-50%) |
| Methods | Split-LAC, calibrate-on-clean vs calibrate-on-corrupted, marginal vs class-conditional | Baselines: naive split CP on imputed data, CP-MDA-Nested*, Fan et al. weighted/mask-conditional CP, plus non-conformal UQ (ensembles, MC-dropout, entropy) |
| Metrics | Marginal coverage, class coverage, set size | Worst-mask and mean-mask coverage, set size, singleton rate, accuracy at fixed coverage, normalised width alongside coverage (PICP can be inflated by widening) |
| Statistics | Not stated in the first-pass summary | Repeated runs with CIs and paired tests |
| Ablations | Not stated | Imputer choice, score function (LAC vs APS), calibration-set size |
| Reporting | Not stated | Honest negative results (MNAR failures, conservative sets). Paper 2's null result fits this norm. |

Venue notes [inference]: a workshop (Climate Change AI, AI for Agriculture) would accept a smaller scope, such as one clean negative or empirical finding with released code, if the evaluation is honest. Negative-result norms in applied agriculture journals: not found.

### 3.3 Practices common in the crop-recommendation literature that a reviewer will not credit [search summary only for the descriptions; the reasoning is inference]

- Single random split, 99%+ accuracy, no CIs. Near-ceiling accuracy means model differences are within noise, so an accuracy headline will not be seen as novel [inference, researcher].
- Augmenting with CTGAN then evaluating risks synthetic-to-test leakage if the split is made after augmentation [this is the search summary's inference, not a finding of those papers].
- In the neighbouring yield-prediction literature, random-vs-spatial CV over-optimism is documented (wheat yield, EGU24-22153; counter-view that spatial CV can be too pessimistic) [search summary only].

### 3.4 Where our work is genuinely differentiated (candidate claims, each still to be earned)

- Mask-stratified conformal set size for a 22-class tabular problem is, per the searches, not in the literature. Our 4.4-5.4 of 22 at 40% missing is a concrete reference point, if reproduced across repeats and a second dataset.
- The "clean calibration silently over-confident, set size stays 1, coverage 0.60" demonstration is a clean practical message for sensor-failure settings [inference, writer].
- An abstention policy ("return a set, abstain when the set exceeds k crops or key sensors are missing", with a risk-coverage curve) is not evidenced in the agricultural literature found [inference]; selective-classification and learning-to-defer keywords were suggested but not searched.
- A pre-registered null result for knowledge priors with shuffled controls, if the leaky oracle is reported as a leakage diagnostic and not as a gain.

---

## 4. What the notes say about model-side handling of missing values (evidence for ranked item 1)

All [search summary only] unless marked.

- **Native NaN in GBDT.** XGBoost learns a default direction per node by trying missing-left and missing-right and keeping the better gain (arXiv 1603.02754). scikit-learn HistGradientBoosting reserves a bin for missing and learns direction per split; **if a feature had no NaN in training, NaN at predict time go to the child with most samples** (sklearn docs). CatBoost `nan_mode` in {Forbidden, Min, Max}, default Min per official docs (one third-party tutorial says Forbidden: trust the docs). LightGBM missing handling is on by default (`use_missing=true`); current defaults not confirmed from the Parameters page.
- **Josse, Prost, Scornet, Varoquaux (arXiv 1902.06931):** mean imputation before learning is consistent when missingness is non-informative; for trees they recommend "missing incorporated in attribute" (MIA); under MNAR, mean imputation also performs well but adding a mask helps; for random forests and gradient boosting the benefit of conditional imputation over MIA is much reduced.
- **Perez-Lebel et al. (GigaScience 2022; arXiv 2202.10580):** 13 tasks (10 classification) on 4 health databases; HistGradientBoosting with native NaN predicts better than state-of-the-art imputation at much lower compute; when imputing, add indicator columns (especially under MNAR). Health data, not agronomy.
- **Le Morvan et al., NeurIPS 2021 (arXiv 2106.00311):** with a powerful learner, impute-then-regress is asymptotically Bayes-optimal for almost all imputation functions; accurate conditional imputation is not necessary; joint learning (NeuMiss-style) beat two-step procedures in finite-sample experiments.
- **Le Morvan and Varoquaux, ICLR 2025 (arXiv 2407.19804):** on 19 datasets, imputation quality matters little with expressive models; **the missingness indicator helped prediction even in MCAR scenarios.**
- **Lenz et al. (arXiv 2206.14254):** 20 real classification datasets; missing indicators generally helped; kNN and iterative imputation did not beat mean/mode in most cases; for decision trees, pruning needed to avoid overfitting.
- **Imputer benchmarks:** Jäger, Allhorn, Bießmann (Frontiers 2021): 69 OpenML datasets with MCAR/MAR/MNAR; winner statement and numbers not retrieved. Buczak, Chen, Pauly (Entropy 2023): RF-based imputers (MICE-RF, missForest) performed particularly well in most scenarios; no MNAR, no kNN. Grzesiak et al. (arXiv 2511.04833): ranks distributional imputation quality, favours iterative (mice) methods; not a classification-accuracy ranking. Practical shortlist per the notes: `SimpleImputer(mean, add_indicator=True)`; `IterativeImputer` (BayesianRidge or ExtraTrees); skip GAIN/MIWAE/OT for 2,200 x 7 data.
- **Masking augmentation:** MIRRAMS (arXiv 2507.08280) adds extra masking in training to simulate unseen missingness patterns plus mutual-information regularisation, aimed at test missingness differing from training. Evidence is for deep tabular models, not GBDT. No recommended mask-rate distribution or number of copies was found.
- **Calibration under imputation mismatch:** a clinical simulation (arXiv 2206.12295) reports calibration-in-the-large worsens when imputation differs between development and deployment, and that adding a missing indicator can help or hurt depending on mechanism.

Researchers' inferences worth keeping: under simulated MCAR the indicator carries no label information in expectation, so gains for GBDT are expected to be small unless the simulation includes MAR/MNAR; with 22 classes and about 100 rows per class, 7 extra indicator columns raise variance, so use regularised trees; native NaN handling has nothing to learn if training had no NaN, so train under the same or wider missingness than deployment.

---

## 5. Ranked implementation list

Ranking criterion: (evidence strength x research value) / cost, with each item building on the one before. All "expected benefit" statements are [inference]: **no source gives an effect size for this exact setting**, as the notes repeat. Each item should be tested with repeated splits and paired comparisons (conformal work: at least 100 repeats where affordable, with seeds, mean +/- sd per the researcher's protocol; learning work: at least 10 repeats with paired differences and CIs).

Common simulation facts used below [inference, writer]: with 7 features and iid cell masking at rate rho, the number of missing features per row is Binomial(7, rho). Under rho = 0.2, bucket probabilities for 0,1,2,3,4,5,6,7 missing are about 0.210, 0.367, 0.275, 0.115, 0.029, 0.004, 0.0004, 0.00001. Under rho = 0.4 they are about 0.028, 0.131, 0.261, 0.290, 0.194, 0.077, 0.017, 0.002. There are 2^7 = 128 exact masks. At alpha = 0.1 a Mondrian cell needs at least ceil(1/alpha) - 1 = 9 calibration points to avoid an infinite threshold (the notes' figure). This arithmetic assumes the first pass masked cells independently at the stated rate, which the summary does not say explicitly; check.

### 5.1 Rank 1. Model-side grid: native-NaN GBDT vs mean-imputation-plus-indicator vs masked-augmentation training

**Why first:** cheapest, evidence is the strongest of the six, and a better or better-matched base model shrinks the set sizes that every later conformal step reports. It also separates "the model is bad at missing inputs" from "the conformal method is bad".

**Algorithm (design, not a tested recipe from a cited paper):**
```
Arms (all trained on a train split; conformal calibration on a separate split):
  A1  native NaN GBDT (HistGradientBoosting and/or XGBoost / LightGBM), trained on CLEAN data
  A2  mean imputation, no indicator
  A3  mean imputation + missing indicator (SimpleImputer add_indicator=True)
  A4  native NaN GBDT trained on masking-augmented data
  A5  (optional) IterativeImputer (+ExtraTrees) + indicator
Masking augmentation (A4):
  for each training row, append k copies with NaN injected cell-wise at rate r ~ Uniform[0, p_max], p_max >= max deployment rate (0.4+)
  keep all copies of a row in the same fold/split (group by row id) so copies never leak into calibration
Grid: {A1..A5} x missing rate {0, 20%, 40%} MCAR, plus one MAR or MNAR scheme
```
The grouping rule is a general methodological point, not from a source.

**Expected benefit [inference]:** A4 should help most when deployment missingness differs from training (the MIRRAMS motivation) and A1 trained clean should degrade because it has never seen NaN. Indicator gains under pure MCAR should be small but have been reported (Le Morvan & Varoquaux). Imputer choice should matter little with GBDT (diminishing returns). Do not quote numbers: the notes found none for 20%/40% native-vs-mean accuracy.

**Risks:**
- The strongest native-NaN evidence is health data, not agronomy.
- Augmentation has no cited GBDT evidence and no recommended rate distribution; p_max and k are tuning parameters that can overfit with about 100 rows per class.
- Indicator columns add variance at this sample size; decision trees without pruning can overfit the indicator.
- LightGBM `min_data_in_leaf` / `min_data_in_bin` defaults may interact with sparse NaN bins (not researched).
- If the first pass trained on clean data and imputed at test time, any improvement here changes the base scores, so all conformal numbers must be regenerated (same calibration protocol).

**How to test:** accuracy, log-loss and ECE at 0/20/40%, paired differences across at least 10 repeated stratified splits with CIs; then run the same split-LAC conformal pipeline (calibrate on equally corrupted data) and compare mean set size at matched coverage 0.90 and singleton rate. Success criterion: a CI-excluding reduction in set size at 40% without coverage loss. ECE under native vs imputed handling was not found in the literature, so report it as an exploratory result.

### 5.2 Rank 2. Mask-conditional conformal: bucket by number of missing features, then CP-MDA-Exact / Nested

**Why second:** this is the gap a reviewer who knows Zaffran et al. will name first, and it directly extends the existing calibrated-on-corrupted result. The pseudo-code below is **[my reconstruction]** from the researcher's notes (abstract-level wording and standard Mondrian theory). **It must be checked against the algorithm boxes of arXiv 2306.02732 and arXiv 2405.15641 before it is relied on or described as the published method.**

Notation: calibration rows i = 1..n with masks M_i (1 = missing); test point (x, m); s = nonconformity score, for example LAC = 1 - p_hat_y(impute(x, m)); split-conformal quantile = the ceil((1-alpha)(N+1))-th smallest of N scores, or +infinity (full label set) if that rank exceeds N.

**A. Baseline (this is our current "calibrate on corrupted data")** [my reconstruction]
```
calibration scores s_i from each row's natural mask; q = Quantile_{ceil((1-a)(n+1))}(s_i)
set(x, m) = { k : s(x, m, k) <= q }
guarantee: marginal over the mask distribution only
```

**F. Bucket Mondrian by missing count** [my reconstruction]
```
bucket(m) = min(|A|, K) where A = set of missing features
cells = buckets; q_b from calibration rows in bucket b
set(x, m) = { k : s(x, m, k) <= q_{bucket(m)} }
guarantee: P(Y in C | bucket = b) >= 1 - alpha
NOT mask-conditional: masks inside a bucket can still differ (hard masks under-cover, easy over-cover)
```
Per the arithmetic above, bucketing 0-1-2-3-4+ at rho = 0.2 and 0-2 / 3 / 4+ at rho = 0.4 keeps cells well populated if the calibration set has several hundred rows [inference, writer; calibration size not given in the summary].

**D. CP-MDA-Exact** [my reconstruction]
```
for test mask m with missing set A:
  S = { i : missing_set(M_i) subset of A }          # calibration rows observed on at least the features m observes
  for i in S: mask the features in A on row i so its mask equals m exactly
  s_i = s(impute(masked X_i), Y_i)  with the SAME imputer and classifier
  q = Quantile_{ceil((1-a)(|S|+1))}({s_i})
```
Reported guarantee [search summary only]: MCV under MCAR and exchangeability. Reported cost [search summary only]: data-hungry, can output infinite sets when too few calibration points match.

**E. CP-MDA-Nested** [my reconstruction; the researcher flags that the exact construction may differ in detail]
```
for test mask m:
  for ALL calibration rows i: M~_i = M_i OR m   # extra masking so every row has at least m's missing features
  s_i = s(impute(X masked by M~_i), Y_i)
  q = Quantile_{ceil((1-a)(n+1))}({s_i})
```
Reported guarantee [search summary only]: MCV under an extra stochastic-domination assumption; conservative (over-coverage, larger sets). CP-MDA-Nested* (the version that covers classification) subsamples to sit between Exact and Nested; **its exact subsampling rule was not found**, so do not implement it from this report.

**Two simulation-specific observations [inference, writer]:**
- Our corpus is clean data with injected missingness, so the *complete* calibration rows are available. Then Exact can mask every calibration row to exactly m (S = all rows) and is the "oracle-ish" mask-conditional reference under MCAR. In real deployment, calibration rows are themselves incomplete and S shrinks; there Exact becomes data-hungry and Nested (which uses all rows but masks further) is the realistic competitor. Run both calibration regimes (complete-then-mask and incomplete) and report both.
- Scores must be recomputed per test mask. With at most 128 masks and 2,200 rows, cache by mask.

**Expected benefit [inference]:** mask-conditional coverage close to nominal for each tested mask where our current baseline A over-covers easy masks and under-covers hard ones; larger sets for hard masks, smaller for easy ones (heteroskedasticity from masks). Whether Nested over-covers by a lot for classification is unknown (the 2405.15641 classification numbers were not retrieved).

**Risks:**
- Reconstruction error (above) and scope: the guarantees are MCAR-only; for MAR/MNAR they are empirical or asymptotic.
- Exact: infinite or full label sets for rare masks. Nested: over-coverage and big sets; the notes say Exact needs enough calibration points per mask.
- Per-mask coverage is noisy with few test points: use n_min at least 30-50 test points per mask when reporting worst-case.
- The "85% coverage of Nested" claim must not be cited (section 0).

**How to test:**
1. In simulation, fix the mask: mask every test row with exactly the same m, for m in each of the 7 single-feature-missing masks, the 21 pairs, and a few heavy masks, so each mask has the full test set as its n (rows are repeated across masks; group-bootstrap by row). Report per-mask coverage and set size.
2. Compare A, F, D, E against nominal 0.90: marginal coverage; coverage by missing-count bucket; worst-case over masks with n_min at least 30-50; mean set size; fraction of empty and of full sets; singleton rate.
3. Identify the most important feature by permutation importance and report coverage when it alone is missing: this is the Zaffran "under-cover when the key variable is missing" test.
4. At least 100 repeated splits for the conformal estimates.

### 5.3 Rank 3. Class x mask-bucket Mondrian

**Why third:** it combines our two existing findings (class under-coverage; mask-dependent size) into one object. It is the notes' "method H" and the notes found no 2024-25 paper that combines Mondrian-by-pattern and class-conditional calibration with test-time missingness (a gap in the researchers' search, not proof).

**Algorithm** [my reconstruction]:
```
cell = (class k, bucket b); q_{k,b} from calibration rows with Y_i = k and bucket(M_i) = b
set(x, m) = { k : s(x, m, k) <= q_{k, bucket(m)} }
guarantee: P(Y in C | Y = k, bucket = b) >= 1 - alpha for each cell (Mondrian), which implies marginal and class-conditional coverage
practical fix: merge cells with n_cell below a threshold into a coarser cell; the guarantee then holds only at the merged level
```
Note a subtlety: for a Mondrian-by-class set, the test point's own class is unknown at prediction time, so the set is built by comparing each candidate label k against q_{k, bucket}. Check this construction against the Mondrian-conformal references (Vovk; not searched).

**Expected benefit [inference]:** closes the class-coverage gap seen in marginal conformal across mask levels, at a size cost larger than either extension alone.

**Risks:**
- Data starvation. Roughly 2,200 / 22 = 100 rows per class in total, and the calibration split is a fraction of that. Per the notes, at least 9 points per cell are needed at alpha = 0.1 to avoid an infinite threshold, and about 50 or more for stable coverage (Beta variance approx alpha(1-alpha)/n_cell). With 22 classes x 3-5 buckets, most cells will be tiny at realistic calibration sizes, so the merge fallback will do most of the work. Report the fraction of cells that fall back.
- For Paper 2's rare classes (5-20 rows in total), class-conditional calibration is impossible at alpha = 0.1 because even the whole class has fewer than the needed calibration points [inference, writer from the 9-point rule]. Do not promise class-conditional coverage for few-shot classes.

**How to test:** minimum per-class coverage, mean class-coverage gap, mean set size, fraction of infinite/full sets, fraction of merged cells; compare to marginal calibration and to class-only Mondrian; at least 100 repeats.

### 5.4 Rank 4. Post-hoc logit/prior adjustment or class-balanced loss for few-shot, with smoothed or linearly pooled knowledge priors

**Evidence ranking in the notes (section 5 of the few-shot note, all [search summary only] and all unquantified for our setting):** (1) post-hoc prior/logit adjustment or per-class threshold tuning on out-of-fold probabilities; (2) class-balanced or inverse-frequency weighted GBDT loss with relaxed `min_data_in_leaf` / `min_child_weight` (Luo, Yuan, Xu, Neurocomputing 2025, arXiv 2407.14381); (3) TabPFN/TabICL (section 5.5 below); (4) the validated knowledge prior. SMOTE and hard monotone constraints are **not** recommended as primary: evidence for SMOTE with strong tree classifiers is mixed ("To SMOTE, or not to SMOTE?", 73 datasets, vs a 2026 45-task preprint reporting benefit on average), and 5 seed points in 7-D add little information.

**Headroom:** base GBDT rare-class recall is 0.74 at 5 shots and 0.95 at 20 shots, so at 20 shots at most 0.05 is available and any gain is below noise; the realistic target is 5 shots (headroom 0.26) [the notes' own statement].

**Post-hoc logit adjustment** [search summary only]: Menon et al. (ICLR 2021, arXiv 2007.07314) post-hoc form s_y(x) = f_y(x) - tau * log(pi_y), consistent for balanced error at tau = 1. The researcher flags that the formula was recalled by the summarizer: **confirm sign and notation in Sec. 4.2 of the paper**. The benchmarks there are image long-tail sets, not tabular (researcher's recollection only).

**Knowledge-prior pooling, and the deletion-risk argument** (the following is the researcher's analysis, [inference], not from a paper; the notes found no paper that tests p * margin^lambda itself):

*Product pooling:* p'_c is proportional to p_c * m_c(x)^lambda, equivalently log p'_c = log p_c + lambda * log m_c(x) - log Z. lambda = 0 recovers the base model. It is a log-linear (product-of-experts) pool and equals a per-sample logit adjustment whose offset is x-dependent, in the same family as Menon et al.

*Deletion risk:* if the knowledge margin m_c(x) is 0 (or tiny) for the true class c, then p'_c = 0 (or tiny) for any lambda > 0, regardless of how confident the base model is. This is the defining weakness of product pooling. It is the mechanism by which a wrong prior removes the true class, and it is exactly what a hard envelope mask does (m_c in {0, 1}). That matches our Paper 2 finding that **hard masks hurt** [inference, writer].

*Smoothing bound:* replace m_c by m~_c = (m_c + alpha) / (1 + K*alpha), K = 22 classes (a Laplace/Dirichlet pseudo-count). Then log m~_c >= log(alpha / (1 + K*alpha)) = -B, so a prior can shift a class's log-odds by at most lambda*B, and the base model overrides the prior whenever its log-odds gap exceeds lambda*B. Choose alpha and lambda so lambda*B stays moderate (the researcher suggests capping the maximum penalty around 2-3 nats). Worked arithmetic [inference, writer]: for K = 22 and alpha = 0.05, B = ln((1 + 1.1)/0.05) = ln 42, about 3.74 nats, so a 2-3 nat cap means lambda about 0.5-0.8. A tighter statement for the argmax decision, my arithmetic to be rechecked: relative to any rival class, the prior can move log-odds by at most lambda * ln(max m~ / min m~), which for margins in [0, 1] is at most lambda * ln((1 + alpha)/alpha), about 3.04 nats at alpha = 0.05 times lambda.

*Linear pooling alternative:* p' = (1 - w) * p + w * q_c(x). The true class keeps at least (1 - w) * p_c, so an arbitrarily wrong prior cannot delete it. This is the "robust mixture prior" idea from the Bayesian prior-data-conflict literature [search summary only: Egidi mixture priors; robust meta-analytic-predictive priors; power priors; no direct evaluation at about 5 rows per class]. It is more conservative than product pooling: product can sharpen when the prior is right, mixture cannot. Retaining mass for the true class is also what an LAC score (1 - p'_y) needs [inference, writer]; but mixture pooling still does not guarantee top-1 survives if q lifts rivals.

*Selecting lambda or w:* with rare classes at 5 shots a plain validation split holds about 1 row per rare class, so lambda is noisy. Use repeated or nested stratified K-fold (or leave-one-out for rare classes), optimise log-loss or macro-recall on out-of-fold probabilities, optionally with a per-group lambda (rare vs common) under a shrinkage penalty; require that lambda = 0 lies outside the CI of improvement before adopting a non-zero value. Apply the prior to calibrated out-of-fold probabilities (class-weighted GBDT is not calibrated to the true prior; use temperature or Dirichlet calibration). This is the same "validate the prior's influence" logic as Statsformer [search summary only].

**Algorithm sketch** [my reconstruction, writer]:
```
out-of-fold calibrated probs p (K classes) from base GBDT [with class-balanced loss and relaxed min_data_in_leaf, or plain]
adjusted log-score: z_c = log p_c - tau * log pi_c + lambda * log m~_c(x)       # smoothed product pooling
  or  p' = (1 - w) * p + w * q(x)                                              # linear pooling
tune tau, lambda (or w) by nested stratified CV on macro-recall over rare classes and log-loss; fallback lambda = 0
```

**Expected benefit [inference]:** a modest rare-class-recall gain at 5 shots, from the tau term (output-level correction) more than from the knowledge term. Our own Paper 2 result suggests the knowledge term has no demonstrated benefit beyond shuffled controls; smoothing/mixing should at best remove the harm seen with hard masks.

**Risks:** tau-adjustment trades common-class recall and precision for rare-class recall; class weights can be defeated by `min_child_weight` / `min_data_in_leaf` limits making rare classes unreachable by splits; the prior term can still be uninformative; selection noise on about 1 test row per rare class; stacking tau, class weights and prior terms double-counts the same correction.

**Interaction with conformal sets [inference, writer]:** if the adjusted scores feed Paper 3's LAC score, fit tau and lambda on the training/validation folds only, never on the calibration fold, or exchangeability is broken.

**How to test:** repeated stratified CV with an inner loop for tau/lambda/w; metric = macro-recall over rare classes with bootstrap or repeated-CV CIs, plus log-loss and common-class recall; paired difference against base GBDT and against a shuffled-prior control (the same control already used in Paper 2); report at 5 and 20 shots. A difference of a few points will not be significant at about 1 test row per rare class (the notes' warning).

### 5.5 Rank 5. TabPFN / TabICL as optional blend members

All of the following is [search summary only] unless labelled VERIFIED (and VERIFIED here means the GitHub/PyPI page was fetched via a summarizer; licence text itself was not seen).

- **What it is:** TabPFN is a transformer pre-trained on synthetic tabular tasks that classifies by in-context learning with no gradient training on our data. Independent small-sample evidence: TabPFN often beats CatBoost up to about 1,000 training rows (arXiv 2311.10609). The vendor reports (TabPFN-2.5, arXiv 2511.08667) a 100% win rate against *default* XGBoost on classification with at most 10,000 rows and 500 features; this is not tuned-vs-tuned. **No benchmark uses 5 or 20 shots per class on a 22-class problem**, so any few-shot gain is a hypothesis.
- **Class limit.** TabPFN v2's stated comfort zone is at most 10,000 samples, 500 features and 10 classes (Ye, Liu, Chao, arXiv 2502.17361). 22 classes exceed it. Options: `ManyClassClassifier` in `tabpfn-extensions` (ECOC wrapper; docs summary lists 10 for TabPFN-2.5/2.6 and 160 for TabPFN-3; `n_estimators_redundancy` default 4 multiplies cost), or TabPFN-3 (retrieval-decoder, hard ceiling of 160 classes per its report). The GitHub README (VERIFIED, via summarizer) says no built-in class limit and points to `many_class`; **the class limit of v3.5 specifically is unverified**, and the 160 figure belongs to TabPFN-3.
- **Licence.** Code is Apache-2.0. Weights are licensed separately: TabPFN-2.5, 2.6, 3, 3.5, 3.5-Fast are **non-commercial**; TabPFN-2 weights use the "Prior Labs License" (Apache 2.0 plus an attribution requirement) (GitHub and PyPI, both VERIFIED via summarizer). Search text on the 2.6 licence: non-commercial means testing, evaluation or research without commercial gain, excludes production deployment and interaction with end users; commercial use needs an Enterprise licence [search summary only]. Licence versions disagree between sources (arXiv says v1.0, HF card says v1.1): **read the actual LICENSE file**. If the Agriculture_App is a commercial or production system, 2.5+ weights are not usable without a commercial licence [inference, researcher].
- **Access/offline:** weights are downloaded from Hugging Face on first use, with a browser login at ux.priorlabs.ai to accept the licence; headless/CI uses `TABPFN_TOKEN`. Works offline once cached; `TABPFN_MODEL_CACHE_DIR` (default `~/.cache/tabpfn/` on Linux); keep the original filename since the version is inferred from it (all VERIFIED, via summarizer).
- **CPU:** GPU strongly recommended. On CPU the sample limit is 5,000 for TabPFN-3 / 3.5 / 3.5-Fast and 1,000 for older versions; override with `TABPFN_ALLOW_CPU_LARGE_DATASET=true` (VERIFIED, via summarizer). About 2,200 rows exceeds the 1,000-row default for older versions but is under 5,000 for v3/v3.5 [inference, researcher]. No CPU timing numbers were found.
- **Majority-class bias:** statistically significant bias toward majority classes under imbalance (arXiv 2505.16226). Loss-based fixes (class weights, focal loss) are not applicable to in-context learners; decision-level fixes (threshold, prior correction, DistPFN-style posterior rescaling) and context composition are (arXiv 2605.21742; DistPFN, PMLR v306). The binary-task result favouring thresholding does not transfer automatically to 22 classes (multiclass results not found).
- **TabICL** (`pip install tabicl`; VERIFIED, via summarizer): classification-only; `support_many_classes=True` handles more than 10 classes automatically; runs on CPU; pre-training covered 300-48K rows and 2-100 columns; the README says "permissive license" without naming it, so **check the LICENSE file**. TabICL v1 reported on par with TabPFN v2 over 200 TALENT classification datasets; the "beats tuned XGBoost/CatBoost/LightGBM on about 80% of TabArena" claim is the authors' own. An offline local-checkpoint workflow is the researcher's inference from README parameters, not documented. TabICL is the candidate if the TabPFN weight licence is a blocker.
- **Missing-value behaviour of TabPFN/TabICL:** **not covered by the notes.** Check before using either in the missingness experiments. A pull request to `tabpfn-extensions` (PR 231) adds a `CP_missing_data` module implementing CP-MDA-Exact for TabPFNRegressor, citing an EurIPS 2025 workshop paper; it is a code proposal, not peer-reviewed.

**Algorithm (blend member)** [my reconstruction, writer]:
```
p_blend = sum_j w_j * p_j   with weights w_j >= 0, sum 1 (linear pooling of GBDT and TabPFN/TabICL), w chosen by nested CV on log-loss
apply post-hoc prior/threshold correction (5.4) to p_blend because PFNs are majority-biased
use p_blend in the conformal score; keep conformal calibration disjoint from weight selection
```
**Expected benefit [inference]:** largest by mechanism at 5 shots; unmeasured for 22 classes. **Risks:** licence (decide before building), class-limit handling, CPU cost (ManyClassClassifier multiplies sub-estimators), majority bias, an extra heavy dependency in an app; also CARTE (graph/string-based) is unlikely to be relevant for 7 purely numeric features [inference, unverified]. **How to test:** paired against tuned GBDT and against the 5.4 post-hoc fix on the same repeated stratified splits, at 5 and 20 shots, macro-recall over rare classes plus conformal set size at fixed coverage; run once with a licence-safe TabICL arm. Mark this item optional: if the licence blocks it, stop here.

### 5.6 Rank 6. Beyond MCAR: non-MCAR mechanisms, weighted/mask-conditional conformal (Fan et al.), and an abstention policy

**Why last but necessary for the research-level claim:** the notes' bar (section 3.2) requires explicit MCAR/MAR/MNAR mechanisms; the CP-MDA guarantees hold only under MCAR.

**Algorithm:**
- Mechanisms [my reconstruction, researcher's protocol]: MCAR (each feature Bernoulli(rho), rho in {0.1, 0.3, 0.5} or our 0.2/0.4); MAR (probability that feature j is missing depends logistically on a fully observed feature); MNAR (probability depends on the feature's own value, for example a tail missing); label-dependent masking P(M | Y) to stress the independence assumption. Inject on calibration and test, not necessarily train.
- Weighted conformal under mask shift (Tibshirani et al. 2019, adapted) [my reconstruction]:
```
w(m) = P_test(M = m) / P_cal(M = m)    (estimate P_cal by frequencies or a mask classifier)
p_i = w(M_i) / (sum_j w(M_j) + w(m)),   p_{n+1} = w(m) / (sum_j w(M_j) + w(m))
q = (1-a)-quantile of  sum_i p_i * delta(s_i) + p_{n+1} * delta(+infinity)
```
For a single test mask, w is an indicator and this reduces to exact-mask Mondrian. Rare masks produce extreme weights and small effective sample size.
- Fan et al. (arXiv 2512.14221; PMLR v300; AISTATS 2026 per the evidence note): "pre-impute-mask-then-correct" weighted conformal that reweights calibration data after distributional imputation, claims approximate marginal and mask-conditional validity for MCAR/MAR/MNAR and narrower intervals than MDA-style methods [search summary only]. Their imputation-free follow-up (arXiv 2611.01724, NeurIPS 2026 poster per the note) uses tree-ensemble embeddings plus the raw mask; code at github.com/jrfan/mask_conditional_coverage (synthetic, Concrete, MIMIC) [search summary only]. **Their exact weight formula and kernel details were not seen**, so port from the released code and paper, not from this report. These papers are regression-framed; extending to classification sets is an adaptation, not a replication.
- Abstention [inference]: return the set, abstain (or request a re-measurement) when |set| exceeds k crops or key sensors are missing, evaluated with a risk-coverage curve and selective-risk metrics. No agricultural precedent found.

**Expected benefit [inference]:** moves the work from groundwork towards the stated bar. **Risks:** MNAR/MAR validity is empirical or asymptotic (no located finite-sample guarantee); implementation fidelity to papers we could not read; label-dependent masking can break the independence assumption entirely; a second dataset and non-random splits (also in the bar) are outside the scope of this item and need data we do not yet have.

**How to test:** repeat the 5.2 evaluation under each mechanism; report where each method fails (negative results are part of the bar). Compare against Fan et al.'s released code on their regression benchmarks first as a sanity check of our port.

---

## 6. Cross-cutting evaluation protocol for items 2-6 (researcher's suggested protocol, [my reconstruction] / [inference])

1. Split train / calibration / test, repeat R times (at least 100 where affordable, seeded); report mean +/- sd. Keep every masked or augmented copy of a row in one split.
2. Metrics: marginal coverage; coverage conditional on mask and on missing-count bucket; **worst-case coverage over masks with at least n_min test points** (n_min at least 30-50, since small masks are noisy); mean set size; fraction of empty and full sets; singleton rate; class-conditional coverage (minimum over classes); normalised width or size alongside coverage so coverage is not inflated by widening.
3. Add the oracle where true mask-conditional calibration is feasible (complete calibration rows masked on demand).
4. For learning-side comparisons use paired differences with CIs across at least 10 repeated splits.
5. Report what the first pass did not: the model's training missingness regime, the imputer, calibration-set size and number of repeats (not in the summary we were given).

---

## 7. Researchers' internal inconsistencies and open conflicts

- Alam et al. (Results in Engineering 2025): "variance" vs "entropy" for the uncertainty measure (two summaries disagree).
- CatBoost `nan_mode` default: official docs say Min, one third-party tutorial says Forbidden (trust the docs).
- TabPFN-2.5 licence version: arXiv says v1.0, HF card says v1.1.
- Which table the synthetic 89.1% +/- 1.64% / 90.8% +/- 1.43% worst-case figures belong to (Fan et al.) is uncertain.
- Fan et al. venue: the conformal note says PMLR v300 only; the evidence note says AISTATS 2026.
- Menon et al. formula: the search text itself says it is from the summarizer's memory.
- MDPI maize-yield spatial-CV item ("match uncertain"); Zaffran 2024 "2alpha" statement (constants unverified).

---

## 8. Verify before citing

Nothing below should enter a manuscript until the primary source has been opened.

**Core conformal-with-missingness claims**
1. Zaffran et al., ICML 2023 (PMLR v202; arXiv 2306.02732): MCV definition, CP-MDA-Exact and Nested algorithm boxes, theorems (MCAR, exchangeability, random calibration size, stochastic-domination condition), appendix tables (datasets, coverage, length). Also confirm that the statement "dramatically undercover when the most important variable is missing" is in the paper.
2. Zaffran et al. 2024 (arXiv 2405.15641): that CP-MDA-Nested* covers classification, which score it uses (APS or LAC), the subsampling rule, the hardness theorem, the "2alpha" MCV level, classification datasets and numbers, and the claim that Nested* does not ensure MCV when Y depends on M given X with poor imputation (currently a PhD-defense-handout summary).
3. Fan et al. (arXiv 2512.14221, PMLR v300, AISTATS 2026): weight formula, the bike-sharing and worst-case tables, venue; and arXiv 2611.01724 (NeurIPS 2026) plus the code repository.
4. Kong, Liu, Yang (arXiv 2504.12582): kernel-smoothed score; definition of the "CC" baseline.
5. Standard theory not re-located in any source this session: Vovk Mondrian conformal, Tibshirani et al. 2019, Angelopoulos & Bates. Check the Beta-distribution coverage formula and the 9-point (ceil(1/alpha) - 1) minimum used above.
6. Titles seen but not inspected: "Conformal Fusion Under Missing Modalities" (arXiv 2608.07183), "Conformal Prediction and Conditional Coverage for Tabular Foundation Models" (arXiv 2609.34887). Relevance unknown.

**Missing-value learning claims**
7. Josse et al. (arXiv 1902.06931 / Statistical Papers 2024), Perez-Lebel et al. (GigaScience 2022), Le Morvan et al. (NeurIPS 2021, arXiv 2106.00311), Le Morvan & Varoquaux (ICLR 2025), Lenz et al. (arXiv 2206.14254), Jäger/Allhorn/Bießmann (Frontiers 2021), Buczak et al. (Entropy 2023), Grzesiak et al. (arXiv 2511.04833), MIRRAMS (arXiv 2507.08280) and the third-party ROC-AUC numbers (arXiv 2605.06290): effect sizes, per-mechanism numbers, winner statements.
8. Documentation facts: LightGBM missing-value defaults, XGBoost/LightGBM multiclass monotone-constraint semantics, sklearn HGB behaviour for NaN at predict time when absent in training (currently search summaries of docs).

**Few-shot / priors / foundation models**
9. Menon et al., ICLR 2021 (arXiv 2007.07314): sign and notation of the post-hoc formula; tabular applicability.
10. Luo, Yuan, Xu (arXiv 2407.14381): effect sizes; "To SMOTE, or not to SMOTE?" (arXiv 2201.08528) vs the 2026 preprint (arXiv 2608.16147); the PFN imbalance and DistPFN papers.
11. TabPFN licence files (v2 "Prior Labs License", 2.5/2.6/3/3.5 non-commercial text and version), Hugging Face model cards, class limits for v2.6 and v3.5, CPU runtimes, `many_class` behaviour; TabICL licence name and offline procedure; whether TabPFN/TabICL accept NaN inputs.
12. Egidi mixture priors and other robust-prior sources: that they support the linear-pooling safeguard as described. No direct evaluation at about 5 rows per class exists in the notes.

**Agriculture evidence**
13. Alam et al. (Results in Engineering 2025, art. 105505), Kumar et al. (COMPUTATIA 2026; exact title unverified), AgroX-MoE-CP (J. Computing & Information Sciences; synthetic micro dataset), HSE-GNN-CP (Information 17(2):141), ERAPS (arXiv 2206.07851), Melki et al. (ICCV 2023 workshop), Research Square rs-10698325 (preprint; spatial hold-out lead): full-text protocols, repeats, CIs and numbers. Check whether the Kaggle-based papers inject any noise or missingness.
14. Dataset provenance: the Kaggle crop-recommendation data is described as IoT-collected in some papers, which the researchers did not verify. Do not claim it is real or synthetic without checking the dataset page.
15. Any venue checklist (Computers and Electronics in Agriculture Guide for Authors, ESWA, KBS): not opened; section 3.2 is inference.

**Unsupported, do not cite:** the "CP-MDA-Nested covers only about 85% of a nominal 90%" claim (Katsurado/math-research-notes), and the KDnuggets blog result beyond calling it an informal single-rate anecdote.

**Corrections to carry into the reference list:** Le Morvan et al. imputation paper = NeurIPS 2021; imputation benchmark = Jäger, Allhorn, Bießmann (Frontiers in Big Data 2021).

---

## 9. Hosts to allow in the session's network settings, or open by hand

The notes name these as failing DNS resolution or being unreachable:

- **Papers:** arxiv.org (and ar5iv.labs.arxiv.org, export.arxiv.org), proceedings.mlr.press, proceedings.neurips.cc, alphaxiv.org, openaccess.thecvf.com, ceur-ws.org, link.springer.com, sciencedirect.com, mdpi.com, atlantis-press.com, pmc.ncbi.nlm.nih.gov / ncbi.nlm.nih.gov / pubmed.ncbi.nlm.nih.gov, frontiersin.org, journals.iub.edu.pk, opus.lib.uts.edu.au, researchsquare.com, scholar.its.ac.id, par.nsf.gov, edepot.wur.nl, thesis.eur.nl.
- **Talks and author pages:** mzaffran.github.io (slides and PhD-defense handout), sfds.asso.fr, github.com/jrfan/mask_conditional_coverage (partly reachable; GitHub was the one host that worked, but not for this repo in the notes).
- **Docs and licences:** huggingface.co (model cards, weights), docs.priorlabs.ai, priorlabs.ai, xgboost.readthedocs.io, lightgbm.readthedocs.io, scikit-learn.org, catboost.ai, scancode-licensedb.aboutcode.org.
- **By hand (cannot be automated):** accepting the TabPFN licence at ux.priorlabs.ai (browser login; headless use needs `TABPFN_TOKEN`), and reading each LICENSE file (TabPFN weights, TabICL) yourself.
- **Source for the informal items:** kdnuggets.com, github.com/Katsurado/math-research-notes (only to confirm the 85% claim is unsupported, not to cite it).

---

## Appendix. Where each section's material comes from

| Section | Source note |
|---|---|
| 2, 5.2, 5.3, 5.6, 6 | `conformal_with_missing.md` (sections 1-4), `agriculture_evidence_bar.md` (sections 2, 4) |
| 3 | `agriculture_evidence_bar.md` (sections 1-5, overall calibration), `conformal_with_missing.md` |
| 4, 5.1 | `learning_with_missing.md` (sections 1-6) |
| 5.4, 5.5 | `fewshot_tabular_priors.md` (sections 1-5) |
| Writer-added arithmetic and structure marked [inference, writer] | Binomial bucket probabilities; smoothing-bound numbers; the observation that complete calibration rows make Exact an oracle-style reference in simulation; the observation that class-conditional calibration is infeasible for 5-20-row classes; the interaction rule for fitting adjustments away from the calibration fold |
