# Learning with missing values for tabular classification: which strategies win, and by how much

**Method / provenance caveat (read first).** WebFetch was blocked for every host tried (arxiv.org, ncbi.nlm.nih.gov, frontiersin.org, proceedings.neurips.cc, xgboost.readthedocs.io all failed DNS resolution in this session), so NO page was opened. Every claim below is labelled **search summary only**: it comes from WebSearch result text (abstract-level or snippet-level). No full-text tables were read, so most effect sizes are "not found". Numbers that appear are quoted exactly as the search summary gave them.

**Corrections to the brief.**
- Le Morvan et al. "What's a good imputation to predict with missing values?" is NeurIPS **2021** (arXiv 2106.00311), not 2020. NeuMiss (NeurIPS 2020) is a different paper by Le Morvan, Josse, Moreau, Scornet, Varoquaux; I did not retrieve it in this session (not verified).
- "A benchmark for data imputation methods" (Frontiers in Big Data, 2021) is by Jäger, **Allhorn, Bießmann**, not Schmid/Bischl.

---

## 1. Native missing-value handling in GBDT (XGBoost, LightGBM, CatBoost, sklearn HGB) and the Josse et al. consistency result

### Takeaway
All major GBDTs learn how to route NaN at each split (XGBoost/HGB/LightGBM learn a direction; CatBoost maps NaN to Min or Max so a missing-vs-rest split is always available). Josse et al. recommend this "missing incorporated in attribute" (MIA) family because it works under both informative and non-informative missingness; benchmark evidence on health data says native handling beats state-of-the-art imputation at far lower cost.

### Cited Findings
- (search summary only) Josse, Prost, Scornet, Varoquaux (arXiv 1902.06931; journal version with Chen in Statistical Papers 2024): the focus is prediction when values are missing in both train and test. Mean imputation before learning is **consistent when missingness is non-informative**. Test-time multiple imputation and single imputation in prediction are also shown consistent. For trees, they recommend "missing incorporated in attribute" because it handles both informative and non-informative missingness. — [arXiv abs 1902.06931](https://arxiv.org/abs/1902.06931v2), [Springer journal version](https://link.springer.com/article/10.1007/s00362-024-01550-4)
- (search summary only) In the paper's simulations MIA "achieves excellent performance" even under complex missingness mechanisms; for more powerful models (random forests, gradient boosting) "the benefit of conditional imputation compared to MIA is much reduced". Under MNAR, mean imputation also performs well but **adding a mask helps**. — [arXiv 1902.06931 pdf](https://arxiv.org/pdf/1902.06931)
- (search summary only) Perez-Lebel, Varoquaux, Le Morvan, Josse, Poline, GigaScience 2022 "Benchmarking missing-values approaches for predictive models on health databases": 13 prediction tasks (10 classification, 3 regression) on 4 public health databases; gradient-boosted trees (scikit-learn HistGradientBoosting) with native NaN support "predicts better than state-of-the-art imputation with much less computational cost"; when imputing, adding indicator columns matters (linked to data being MNAR). Elaborate imputation can improve over simple strategies but costs more compute. Preprint notes that for linear models conditional imputation is the better choice. — [arXiv 2202.10580](https://arxiv.org/abs/2202.10580), [PubMed](https://www.pubmed.gov/35426912/)
- (search summary only) XGBoost: each tree node has a learned **default direction**; for each split candidate the algorithm tries sending missing values left, then right, and keeps the direction with the better gain; only non-missing entries are scanned. — [XGBoost paper arXiv 1603.02754](https://arxiv.org/pdf/1603.02754)
- (search summary only) LightGBM: missing-value handling is on by default (`use_missing=true`; disable with `use_missing=false`); `zero_as_missing` defaults to false (when true, zeros and unrecorded sparse entries are treated as missing). Exact current defaults should be checked on the Parameters page; the search snippets came from Advanced Topics of v3.x/v4.x. — [LightGBM Advanced Topics](https://lightgbm.readthedocs.io/en/stable/Advanced-Topics.html)
- (search summary only) CatBoost: `nan_mode` in {Forbidden, Min, Max}; default **Min** (NaN treated as below all other values). Min/Max guarantee a split separating missing from non-missing is considered. One third-party tutorial claims default Forbidden, contradicting official docs; trust the docs. — [CatBoost missing values processing](https://catboost.ai/docs/en/concepts/algorithm-missing-values-processing), [CatBoost custom borders / nan modes](https://catboost.ai/docs/en/concepts/input-data_custom-borders)
- (search summary only) scikit-learn HistGradientBoosting: native NaN support; direction learned per split from gain; an extra bin is reserved for missing; if a feature had no NaN during training, NaN at predict time are sent to the child with most samples. — [sklearn HGB classifier docs](https://scikit-learn.org/dev/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html)

### Inferences
- With 22 classes and ~2,200 rows, native NaN in XGBoost/LightGBM/HGB is the zero-cost baseline and, per the above, is not expected to lose to imputation; the strongest evidence is health-data (not agronomy), so it must be verified on your data rather than assumed.
- Important mechanism for a MCAR-simulated study: if training data have no NaN in a feature, native handling has nothing to learn for NaN at test time (HGB docs: goes to larger child; XGBoost similarly follows an arbitrary/default direction). So **train under the same or wider missingness than deployment** (ties to section 3).
- LightGBM with small data: `min_data_in_leaf`/`min_data_in_bin` defaults can interact with sparse NaN bins; not researched here.

### Gaps
- No full-text verification of any of the above; no per-dataset numbers from Perez-Lebel or Josse et al. were retrieved.
- No head-to-head XGBoost vs LightGBM vs CatBoost NaN-handling accuracy comparison under MCAR/MNAR was found.
- LightGBM current default values not confirmed from the Parameters page.

---

## 2. Missing-indicator features and mean/constant imputation: when does the mask help?

### Takeaway
Mask + simple imputation is a strong, cheap default; benefit is largest when missingness is informative (MNAR/MAR related to the label), and it has also been reported to help under MCAR in some settings. For decision trees the indicator can overfit without pruning.

### Cited Findings
- (search summary only) Le Morvan, Josse, Scornet, Varoquaux, NeurIPS 2021: for almost all imputation functions, impute-then-regress with a powerful learner is Bayes-optimal asymptotically, across missingness mechanisms; accurate conditional imputation is not necessary; perfect imputation can produce a discontinuous regression function that is hard to learn; joint learning (NeuMiss-style) beat two-step procedures in finite-sample experiments. — [NeurIPS 2021 abstract](https://proceedings.neurips.cc/paper/2021/hash/5fe8fdc79ce292c39c5f209d734b7206-Abstract.html), [arXiv 2106.00311](https://arxiv.org/abs/2106.00311)
- (search summary only) Le Morvan and Varoquaux, "Imputation for prediction: beware of diminishing returns" (ICLR 2025): on 19 datasets, imputation accuracy matters less with expressive models, much more with linear models/generated linear outcomes; on real data with powerful models better imputation has only a minor effect on prediction; **the missingness indicator helped prediction, even in MCAR scenarios**. — [arXiv 2407.19804](https://arxiv.org/abs/2407.19804)
- (search summary only) Lenz et al., "No imputation without representation" (arXiv 2206.14254): twenty real-life classification datasets (natural missingness), three imputation strategies, range of classifiers: missing-indicators generally increased classification performance; kNN and iterative imputation did not beat mean/mode in most cases; recommended default = missing-indicator + mean/mode imputation; for decision trees pruning is needed to avoid overfitting; later versions give attribute-specific missingness thresholds above which indicators more likely help. — [arXiv 2206.14254](https://arxiv.org/html/2206.14254v4)
- (search summary only) Perez-Lebel et al. (above): when imputing before GBDT, add indicator columns, especially if MNAR. — [arXiv 2202.10580](https://arxiv.org/abs/2202.10580)
- (search summary only) Clinical prediction simulation (arXiv 2206.12295): calibration-in-the-large worsens when imputation models differ between development and deployment; adding a missing indicator can help or hurt calibration depending on the mechanism. — [arXiv 2206.12295](https://arxiv.org/pdf/2206.12295)

### Inferences
- For 7 numeric features and simulated MCAR (the likely case if you mask cells uniformly at random), the indicator carries no label information in expectation, so expect little gain for GBDT; gain appears only if your simulation includes MAR/MNAR (e.g. a feature missing more often for certain classes). Under MCAR with a mask, the indicator mostly tells the model which values are fake, which helps it discount them (Le Morvan & Varoquaux report gains even in MCAR).
- With 22 classes x ~100 rows/class, indicator columns (7 extra) raise variance; use regularised trees.

### Gaps
- No per-mechanism effect sizes (accuracy deltas for mask vs no mask) retrieved. NeuMiss (NeurIPS 2020) not retrieved.

---

## 3. Training-time random-masking augmentation

### Takeaway
Evidence is recent and mostly for deep tabular models, not GBDT; the idea (train on randomly masked copies) is established as a robustness technique but I found no source giving tuned mask-rate distributions for GBDT or small-n tabular data.

### Cited Findings
- (search summary only) MIRRAMS (Lee, Kang, Kim, arXiv 2507.08280): adds extra masking to training data to simulate unseen missingness patterns plus mutual-information regularisation, targeting missingness distribution shift (test missingness unseen); claims consistent gains over SOTA baselines across tabular benchmarks and stable performance across missingness conditions. The paper also notes VIME, UniTabE, SAINT and PMAE use random masking in training for robustness. — [arXiv 2507.08280](https://arxiv.org/html/2507.08280v2)
- (search summary only) Third-party MCAR experiment on 15 OpenML-CC18 datasets (arXiv 2605.06290, "Data Language Models"): from 0% to 70% missingness, ROC-AUC declines by **0.1188 for MIRRAMS**, **0.2820 for XGBoost with mean imputation**, and 0.0603 for the paper's own model. These are that paper's own runs, not independent verification of MIRRAMS, and at 70% missingness, far above your 20-40%. — [arXiv 2605.06290](https://arxiv.org/pdf/2605.06290)
- (search summary only) RoVTL (arXiv 2512.19602) uses random dropping of tabular entries as augmentation during contrastive pretraining (vision-tabular, UK Biobank); AugMask (arXiv 2606.03347) is for diffusion models; neither is a direct GBDT classifier benchmark. — [arXiv 2512.19602](https://arxiv.org/html/2512.19602), [arXiv 2606.03347](https://arxiv.org/pdf/2606.03347)
- (search summary only) A 2026 study on self-supervised pretraining evaluated robustness by masking each test feature value MCAR with probability 30%. — [arXiv 2608.24381](https://arxiv.org/pdf/2608.24381)

### Inferences
- For a GBDT, masking augmentation = appending k masked copies of training rows (NaN injected at rate drawn per copy, e.g. uniform on [0, p_max] with p_max >= max deployment rate) so the trees learn NaN-direction splits on every feature. This is a design suggestion, not a tested recipe from a cited paper. Because Josse et al.'s MIA is consistent when train and test missingness match, augmentation mainly matters when **deployment missingness differs from training** (the MIRRAMS motivation).
- Practical caution for conformal work: masked copies of one row must stay in the same fold/split (group by row id) to avoid leakage into calibration data. This is a general methodological point, not from a source.

### Gaps
- No source found for recommended mask-rate distributions (fixed vs uniform vs Beta), the number of copies, or the effect on GBDT specifically; no results at 20-40% MCAR for mask augmentation with GBDT.

---

## 4. Imputers: mean, KNN, IterativeImputer/MICE, MissForest, generative/deep (GAIN, MIWAE), OT

### Takeaway
For downstream classification, differences among imputers are generally small compared with the choice of adding a mask or using native handling, especially with strong learners; random-forest-based imputers (missForest, MICE-RF) are the most often reported best among classical ones, while deep generative imputers rarely show consistent wins in the sources I found.

### Cited Findings
- (search summary only) Jäger, Allhorn, Bießmann (Frontiers in Big Data 2021): benchmark of classical ML and deep learning imputers on 69 fully observed OpenML datasets with MCAR/MAR/MNAR injected, evaluating imputation quality and downstream task impact, including settings where only test data or both train and test are affected. I could not retrieve the winner statement or numbers. — [PMC8297389](https://pmc.ncbi.nlm.nih.gov/articles/PMC8297389), [PubMed 34308343](https://pubmed.ncbi.nlm.nih.gov/34308343/)
- (search summary only) Buczak, Chen, Pauly (Entropy 2023): binary classification, six life-science datasets, 10/30/50% missing, MCAR and several MAR patterns, imputers = three MICE variants, missForest, Hot Deck, mean; classifiers RF, XGBoost, SVM, regularised logistic regression; result: RF-based imputation (MICE-RF, missForest) "performed particularly well in most scenarios". No MNAR, no KNN, no numbers retrieved. — [MDPI](https://mdpi.com/1099-4300/25/3/521/html), [PMC10048089](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10048089/)
- (search summary only) Lenz et al.: kNN and iterative imputation did not beat mean/mode in most classifier cases (20 datasets, natural missingness). — [arXiv 2206.14254](https://arxiv.org/html/2206.14254v4)
- (search summary only) Le Morvan & Varoquaux ICLR 2025: with powerful models, imputation quality has minor effect on prediction. — [arXiv 2407.19804](https://arxiv.org/abs/2407.19804)
- (search summary only) Shadbahr et al. (Communications Medicine 2023, arXiv 2206.08478): classifiers can perform well even with poor imputation quality, but poor imputation can distort feature importances/explanations. 3 simulated + 3 clinical datasets. — [PMC10558448](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10558448/)
- (search summary only) Grzesiak, Muller, Josse, Näf (arXiv 2511.04833): 73 imputers, 24 datasets, MCAR and MAR; distributional (I-Score) evaluation; "overwhelmingly confirms the superiority of iterative imputation algorithms, especially the methods implemented in the mice R package"; suggests missForest's popularity may have led to unjustified emphasis on single imputation; notes mean/zero imputation may suffice asymptotically for prediction. Note this ranks distributional imputation quality, not classification accuracy. — [arXiv 2511.04833](https://arxiv.org/html/2511.04833v1)
- (search summary only) IMAGIC-500 benchmark (arXiv 2506.08844): deep methods (ReMasker, DSAN, DSN) outperform MissForest under MCAR/MAR/MNAR at high missing ratios; MissForest top at low missingness; MissForest sensitive to missing ratio rather than mechanism. Imputation-quality metric, not classification. — [arXiv 2506.08844](https://arxiv.org/pdf/2506.08844)
- (search summary only) MissBench/TabImpute (arXiv 2510.02625) lists SoftImpute, MissForest, ICE/MICE, GAIN, MIWAE, not-MIWAE, an OT-based method, ForestDiffusion, ReMasker, CACTI, TabPFN, reporting RMSE; results not retrieved. — [arXiv 2510.02625](https://arxiv.org/pdf/2510.02625)
- (search summary only) A 2024 benchmark note: most imputation algorithms are not valid under MNAR and imputation gives less benefit there. — [arXiv 2407.19804v2 html](https://arxiv.org/html/2407.19804v2) (attribution via search summary of related benchmark; treat as weak)
- (search summary only) An unreviewed MSc thesis (Erasmus) reports that under one MNAR type, not imputing at all beat imputing. Indicative only. — [thesis PDF](https://thesis.eur.nl/pub/72979/MSc-Thesis-Final-Version-Sjoerd-van-Velzen.pdf)

### Inferences
- Practical shortlist for sklearn: `SimpleImputer(mean/median, add_indicator=True)` as baseline; `IterativeImputer` (with BayesianRidge, or ExtraTrees to mimic MissForest) as the stronger classical candidate; KNNImputer likely no better than mean (Lenz). GAIN/MIWAE/OT imputers (Muzellec et al. 2020): I found no downstream-classification evidence; not worth implementing for 2,200x7 data.
- The expected ranking spread is small; do not expect more than ~ a few accuracy points between imputers on 7 numeric features (inference from "diminishing returns"; no number found).

### Gaps
- Muzellec et al. (2020, OT imputation) itself was not retrieved; GAIN and MIWAE original papers not retrieved; no numeric downstream-accuracy table for any imputer; no source with 22-class tasks.

---

## 5. Calibration / uncertainty / conformal under missingness

### Takeaway
Conformal marginal coverage survives imputation, but coverage conditional on the missingness mask can fail; calibration of probabilities is affected by train/deploy imputation mismatch. I found no benchmark comparing native vs imputed handling on classification ECE or conformal set size.

### Cited Findings
- (search summary only) Zaffran et al., ICML 2023 "Conformal prediction with missing values": marginal coverage of split conformal holds on imputed data for any missingness distribution and almost all imputation functions; average coverage varies by missingness pattern and can under-cover for some patterns; proposes mask-conditional validity (CP-MDA-Exact/Nested; regression via CQR); masks induce heteroskedasticity (interval/set size varies with observed features); Nested is conservative, Exact needs enough calibration points per mask. — [ICML PDF](https://proceedings.mlr.press/v202/zaffran23a/zaffran23a.pdf), [ar5iv 2306.02732](https://ar5iv.labs.arxiv.org/html/2306.02732), [arXiv 2405.15641](https://arxiv.org/pdf/2405.15641)
- (search summary only) Fan et al., arXiv 2512.14221 (Dec 2025): preimpute-mask-then-correct with reweighted split conformal after multiple imputation of calibration data; claims marginal and mask-conditional validity under general mechanisms (MCAR/MAR/MNAR), narrower intervals than CP-MDA, which is limited to MCAR and conservative. — [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221)
- (search summary only) Clinical simulation (arXiv 2206.12295): calibration-in-the-large degrades when the imputation model differs between development and implementation. — [arXiv 2206.12295](https://arxiv.org/pdf/2206.12295)
- (search summary only) "Beyond Accuracy: an empirical study of uncertainty estimation in imputation" (arXiv 2511.21607) evaluates calibration of imputers' uncertainty across MCAR/MAR/MNAR, not classifier calibration. — [arXiv 2511.21607](https://arxiv.org/pdf/2511.21607)
- (search summary only) A TMLR paper proposes Missing Value Calibration Error (MVCE) for whether collecting missing values would change a prediction. — [Purdue-hosted PDF](https://www.cs.purdue.edu/homes/bb/2026-fall-cs592eai/_TMLR__Could_Collecting_Missing_Values_During_Inference_Change_the_Prediction.pdf)

### Inferences
- The most implementable idea for a classification project: **mask-conditional (Mondrian-style) diagnostics**: report conformal coverage and mean set size stratified by number/pattern of missing features (with 7 features and 20-40% rates, patterns are numerous, so stratify by count of missing). Expect set size to grow with number of missing features; under-coverage for high-missing strata is possible if calibration pool mixes patterns (from Zaffran). Calibration data should be corrupted with the same missingness process as test data.
- Native NaN vs imputation effect on ECE: not found; evaluate empirically.

### Gaps
- No classification-specific conformal-with-missing experiment (set size vs missing rate) retrieved; no ECE comparison native vs imputed; Zaffran numeric interval-length results not retrieved.

---

## 6. Expected effect sizes (accuracy vs missing rate, native NaN vs mean-imputed)

### Takeaway
No source retrieved reports accuracy drop at 20% and 40% MCAR for GBDT native vs mean-imputed on small tabular classification. Only indirect numbers exist.

### Cited Findings
- (search summary only) 15 CC18 datasets, MCAR, 0% to 70% missingness: XGBoost + mean imputation loses 0.2820 ROC-AUC (third-party run in arXiv 2605.06290); not split by 20%/40%, not native NaN. — [arXiv 2605.06290](https://arxiv.org/pdf/2605.06290)
- (search summary only) Buczak et al. use 10/30/50% missing across six datasets with XGBoost and others; qualitative result only retrieved. — [MDPI](https://mdpi.com/1099-4300/25/3/521/html)
- Qualitative only: native handling > state-of-the-art imputation on health data (Perez-Lebel); imputation quality matters little for strong models (Le Morvan & Varoquaux). See sections 1, 2, 4.

### Inferences
- Do not quote numbers to the report; plan to measure them: grid = {native NaN, mean, mean+mask, iterative(+mask), masking-augmented native} x {0, 20, 40% MCAR, plus one MAR/MNAR scheme} with repeated CV (small n: use >=10 repeats, report paired differences with CIs).
- Recommended implementation priority for this project (ranked by evidence strength and cost): (1) native NaN in XGBoost/LightGBM/HGB as baseline; (2) mean+indicator imputation; (3) training-time masking augmentation matched to deployment rate (largest upside when train/deploy rates differ); (4) IterativeImputer (+ExtraTrees) + mask; (5) mask-stratified conformal diagnostics. Skip GAIN/MIWAE/OT.

### Gaps
- Direct 20%/40% MCAR native-vs-mean accuracy numbers: **not found**. 22-class setting: **not found**. MNAR numbers for GBDT: **not found**.
