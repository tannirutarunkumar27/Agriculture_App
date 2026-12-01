# Evidence bar for missing-sensor robustness and uncertainty quantification in crop recommendation / yield prediction (2020-2026)

**Verification status (read first).** WebFetch was blocked for every host tried (opus.lib.uts.edu.au, journals.iub.edu.pk, mdpi.com, ceur-ws.org, arxiv.org all failed DNS resolution in this session). No page or abstract was opened directly. Every claim below is therefore **"search summary only"**: it comes from WebSearch result text, which is a model-written summary of the page and can be wrong in detail. Numbers must be re-checked against the full papers before being cited in a manuscript. Where the user asked for accuracy at each missing rate, coverage, etc. and nothing was found, it says "not found".

## 1. Crop-recommendation papers on missing sensor values, noise, imputation or uncertainty (Kaggle 2,200-row dataset)

### Takeaway
I found no peer-reviewed crop-recommendation paper that reports accuracy at graded missing rates (MCAR/MAR/MNAR) together with conformal coverage on the Kaggle dataset. The UQ work that exists uses entropy, MC-dropout, or NGBoost and reports 99%+ accuracy. Missingness is only studied informally (blog) or in adjacent IoT papers on other datasets. This looks like a real gap, but absence in a search-summary pass is not proof of absence.

### Cited Findings
- Alam, Esichaikul, Lameesa, Ahmed, Gandomi, "An approach for crop recommendation with uncertainty quantification based on machine learning for sustainable agricultural decision-making", Results in Engineering 2025, vol. 26, art. 105505. Ensemble ML plus entropy-based uncertainty; reports 99.54% accuracy; says "low-uncertainty models show strong reliability in noisy environments". Dataset: 2,200 samples, 7 agro-climatic features, 22 crops. One summary says the authors use "variance" while another says "entropy", which is an unresolved inconsistency. No conformal coverage, no graded missing rates found. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2590123025015750); [ITS summary](https://scholar.its.ac.id/en/publications/a-machine-learning-based-approach-to-quantifying-uncertainty-for-/); [UTS repository PDF](https://opus.lib.uts.edu.au/bitstream/10453/195230/2/An%20approach%20for%20crop%20recommendation%20with%20uncertainty%20quantification%20based%20on%20machine%20learning%20for%20sustainable%20agricultural%20decision-making.pdf). Status: search summary only.
- Atul Kumar et al., "Hybrid Uncertainty Aware Model for Precision Crop..." (COMPUTATIA 2026 proceedings, Atlantis Press). Stacked ensemble of XGBoost, LightGBM, CatBoost, TabNet with MC-Dropout; NGBoost uncertainty inside a cost-sensitive loss "that minimizes risky recommendations"; 99.39% accuracy on Kaggle Crop Recommendation (2,200 samples, 22 crops). Missingness and coverage not found in the summary. — [Atlantis Press](https://www.atlantis-press.com/proceedings/computatia-26/126025672). Status: search summary only; exact title and details unverified.
- A KDnuggets blog compared five imputation methods on the Kaggle crop recommendation data with 20% MCAR missingness (simulated sensor failure); mean imputation "won" for prediction but destroyed feature relationships. Informal, single rate, not peer reviewed. — [KDnuggets](https://www.kdnuggets.com/we-tried-5-missing-data-imputation-methods-the-simplest-method-won-sort-of). Status: search summary only.
- One paper (CEUR-WS, vol. 3992 p05) describes the Kaggle set as small, balanced, with no missing values, and adds synthetic data to simulate real-world sensor issues; another paper on this dataset used median imputation. Details of results not seen. — [CEUR p05](https://ceur-ws.org/Vol-3992/p05.pdf). Status: search summary only.
- IoT / edge imputation (not Kaggle crop recommendation, other datasets): kNN and missForest embedded on a Raspberry Pi had imputation times shorter than sampling periods, and "correctly impute up to 40% of randomly distributed missing values" (environmental monitoring, not crop labels). — [PMC8659818](https://pmc.ncbi.nlm.nih.gov/articles/PMC8659818). Status: search summary only.
- Sci. Reports 2025 IoT crop-damage prediction framework evaluates KNN imputer, linear regression and XGBoost for filling sensor gaps; accuracy figures not seen (DOI 10.1038/s41598-025-12921-8). — [PMC12307800](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12307800/). Status: search summary only.
- SECOE (arXiv 2022) argues that minimising imputation of failed sensors, rather than imputing everything, helps accuracy in ML-coupled IoT systems; a "fuzzy hybrid" MissForest+KNN imputation for smart-farming sensor dropouts exists (2025, no results seen). — [SECOE](https://arxiv.org/pdf/2210.02144); [fuzzy hybrid](https://theaspd.com/index.php/ijes/article/view/5862). Status: search summary only.
- Edge crop recommendation with KNN among eight models (urban microfarming), no missingness study seen. — [arXiv 2408.02992](https://arxiv.org/pdf/2408.02992). Status: search summary only.
- Adjacent general-ML evidence: Earth-observation "missing sensors" robustness paper. — [arXiv 2407.15512](https://arxiv.org/pdf/2407.15512). Not on the Kaggle dataset; status: title only.

### Inferences
- Comparable published numbers for "accuracy at each missing rate on Kaggle" are essentially absent from what I could see; your own curve would be the reference, with the KDnuggets 20% MCAR experiment as the only same-dataset point of comparison (qualitative only).
- Because the dataset has no native missingness, any paper on it must simulate MCAR (most likely). MAR/MNAR simulation on this dataset was not found, which would be a differentiator.

### Gaps
- Per-rate accuracy, MAR/MNAR studies, and coverage numbers for crop-recommendation papers: not found.
- Could not open the Results in Engineering or COMPUTATIA full texts to check whether they inject noise or missingness.
- A dedicated search of Springer/Elsevier/MDPI crop-recommendation papers with "noise injection" was not done beyond one query.

## 2. Yield prediction / precision agriculture with conformal prediction or other UQ: coverage and width numbers

### Takeaway
Crop-yield conformal papers are few, and the ones found are recent and weak on realism (one is built on synthetic data). Reported coverage is near nominal on random splits; I found no paper quantifying coverage loss under spatial or temporal shift for yield. Authors themselves state that conformal is rarely used in agricultural ML.

### Cited Findings
- AgroX-MoE-CP: Qureshi, Wajid, Samad, "Cross-Scale Mixture-of-Experts with Conformal Uncertainty for Reliable Crop Yield Prediction across Latent Agro-Climate Regimes", Journal of Computing & Information Sciences (Islamia Univ. Bahawalpur), listed 2026-06-30. Split conformal, 90% nominal: empirical coverage about 0.90 on both datasets; mean width about 1.66 t/ha (micro, synthetic plot-level dataset of 1M records) and about 8.88 t/ha equivalent (macro, FAO panel). Point accuracy: R2 about 0.91, MAE about 0.40 t/ha (micro); R2 about 0.88, MAE about 1.68 t/ha (macro). Note the micro dataset is synthetic, so the coverage proves little about real fields. — [journal page](https://journals.iub.edu.pk/index.php/JCIS/article/view/4398). Status: search summary only (abstract-level).
- HSE-GNN-CP: Mahmood, Hasan, Ahmad, Information (MDPI) vol. 17, issue 2, article 141 (2026). Heterogeneous stacked ensemble + GNN + conformal; calibrated 80% intervals reached 80.72% empirical coverage versus 40.03% for uncalibrated baselines; the paper states conformal prediction has seen limited adoption in agricultural AI and that bootstrap intervals "frequently suffer from significant under-coverage in yield data". Widths and split protocol not seen. — [MDPI](https://www.mdpi.com/2078-2489/17/2/141). Status: search summary only.
- Research Square preprint (rs-10698325): split-conformal intervals at 80% and 90% with 20 calibration cases, spatial hold-out of Kyrgyz oblasts (Batken and Naryn) and leave-pair-out repeats; reports coverage, coverage gap and misses; results not seen. Preprint, not peer reviewed. — [Research Square](https://www.researchsquare.com/article/rs-10698325). Status: search summary only.
- Crop-type / agricultural classification with conformal sets: UCR "Crop" time-series dataset (geographic region from satellite images), ERAPS method: alpha=0.05 gives about 0.96 coverage with mean set size 4.68; alpha=0.2 gives about 0.82 coverage with mean set size 1.80. — [arXiv 2206.07851](https://arxiv.org/pdf/2206.07851). Status: search summary only; the coverage is above nominal (0.96 vs 0.95, 0.82 vs 0.80) and the dataset is not a farm-sensor tabular one.
- Weed/crop image classification: Melki et al., group-conditional CP, ICCV 2023 workshop (CVPPA) — [paper](https://openaccess.thecvf.com/content/ICCV2023W/CVPPA/papers/Melki_Group-Conditional_Conformal_Prediction_via_Quantile_Regression_Calibration_for_Crop_and_ICCVW_2023_paper.pdf); precision weeding, arXiv 2501.07185 claims certified spraying of at least 90% of weeds — [arXiv](https://arxiv.org/pdf/2501.07185); Farag et al. cauliflower harvest-readiness inductive CP (ICCVW 2023), who note ICP is "rarely used in digital agriculture" — [paper](https://openaccess.thecvf.com/content/ICCV2023W/CVPPA/papers/Farag_Inductive_Conformal_Prediction_for_Harvest-Readiness_Classification_of_Cauliflower_Plants_A_ICCVW_2023_paper.pdf). Numbers not seen. Status: search summary only.
- Metric caution: a quantile-random-forest crop-yield density study notes coverage (PICP) can be inflated simply by widening intervals, so a normalised width (PINAW) must be reported alongside. — [arXiv 1904.10959](https://arxiv.org/pdf/1904.10959). Status: search summary only.
- Related: Morales and Sheppard trained neural-network prediction intervals for crop yield for narrower width at target coverage (NSF PAR 10493692) — [link](https://par.nsf.gov/servlets/purl/10493692). Status: search summary only.

### Inferences
- A defensible comparison target: achieved coverage within roughly 1-2 points of nominal (AgroX 0.90 at 0.90; HSE-GNN-CP 80.72 at 80; ERAPS 0.96 at 0.95), plus width/set size reported against a baseline. Under mask-stratified evaluation you would go beyond all of these.
- None of these are tabular sensor-based crop-recommendation; your classification set-size numbers have no direct same-task comparator.

### Gaps
- Mean set size / singleton rate for crop recommendation or crop-type from tabular soil+climate features: not found.
- Coverage under spatial/temporal shift for yield CP: not found (Research Square preprint is a lead).
- Full-text split protocols, repeats and CIs for AgroX-MoE-CP and HSE-GNN-CP: not verified.

## 3. Typical evaluation protocol versus best practice; critiques of Kaggle-only / 99%+ claims

### Takeaway
The crop-recommendation literature predominantly uses a single random split of the Kaggle data and reports 99%+ accuracy; I found no paper that explicitly argues that those scores are inflated by the dataset itself, only general statements about small, static, single-dataset evaluation. In the neighbouring yield-prediction literature, random-versus-spatial CV leakage is well documented.

### Cited Findings
- Reported accuracies on the Kaggle data: Random Forest 99.09% vs Naive Bayes 90.9% in one paper; 99.9% ensemble in another; 99.54% (Alam et al.) and 99.39% (Kumar et al.) above. — [Springer s44230-024-00081-3](https://link.springer.com/10.1007/s44230-024-00081-3); [EAI 2025](https://eudl.eu/pdf/10.4108/eai.19-12-2025.2362537). Status: search summary only.
- Stated limitations in reviews/papers: small dataset, static dataset, no real-time weather, generalisation problem; crop-recommendation datasets are "scarce, limited in size, imbalanced, less diverse" (CropGAN, 2026). — [SciTePress 2025](https://scitepress.org/publishedPapers/2025/138908/pdf/index.html); [Nigerian J. Nat. Sci. paper](https://journal.nsps.org.ng/index.php/jnsps/article/download/3291/534/19325). Status: search summary only.
- An IRE Journals review reports that explicit spatial or temporal generalisation testing was rare, and evaluation often relied on cross-validation over a single static dataset (the review's own synthesis). — [IRE Journals](https://www.irejournals.com/formatedpaper/1722922.pdf). Status: search summary only.
- Some papers augment Kaggle data with CTGAN and then evaluate, which risks synthetic-to-test leakage if split after augmentation. This risk is the search summary's inference, not an explicit finding of those papers. — [Mendeley dataset](https://data.mendeley.com/datasets/vynxnppr7j).
- Spatial vs random CV in yield prediction: wheat yield, random CV gave higher accuracy than spatial CV and the authors conclude spatial CV prevents over-optimism ([EGU24-22153](https://meetingorganizer.copernicus.org/EGU24/EGU24-22153.html)); maize yield from Sentinel-2 (MDPI 2024) ([MDPI](https://www.mdpi.com/2673-4117/6/10/270) — match uncertain); corn yield UAV (Remote Sensing 2024); smallholder yield (ISPRS Open J. 2024); counter-view that spatial CV can be too pessimistic ([WUR](https://edepot.wur.nl/569552)); species-distribution CV foundations ([arXiv 2502.03480](https://arxiv.org/html/2502.03480v2)). Status: search summary only.
- Computers and Electronics in Agriculture scope/guidance as summarised: novelty and innovation emphasised; applying an existing technology to a new crop does not count as innovation; prototype studies are seen as preliminary and authors should generate more rigorous datasets first; previously published datasets are acceptable for developing new ML methods; data deposit recommended. — [Elsevier journal page](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699); [Mendeley data page](https://data.mendeley.com/journal/01681699). Status: search summary only; actual Guide for Authors not opened.

### Inferences
- Best practice, as supported by the yield literature: report spatial/temporal (group) splits, repeats with CIs, and test beyond one dataset. Typical crop-recommendation papers do none of these (single random split, no CIs), inferred from the above summaries rather than a systematic audit.
- The Kaggle dataset's provenance (reported as collected by IoT sensors in some papers) was not verified; do not claim it is synthetic or real without checking the dataset page.
- Near-ceiling accuracy means differences among models are within noise; a paper whose headline is accuracy will not be seen as novel. This reasoning is mine, not from a cited critique.

### Gaps
- No explicit published critique of the Kaggle-only 99%+ practice found (the searches returned only general limitations).
- Statistical-test usage (McNemar, Wilcoxon, bootstrap CIs) in crop recommendation papers: not surveyed.

## 4. What counts as research-level for a conformal-under-missing-data paper

### Takeaway
The methodological bar is set by the ML literature (Zaffran et al. ICML 2023; Fan et al. AISTATS 2026), which evaluates mask-conditional coverage on (semi-)synthetic benchmarks plus one real dataset. Applied-agriculture journals do not publish a checklist for this. What follows is partly inference.

### Cited Findings
- Zaffran, Dieuleveut, Josse, Romano, "Conformal Prediction with Missing Values", ICML 2023: marginal coverage holds on imputed data, but coverage varies by mask and under-covers for some patterns; "both methods dramatically undercover when the most important variable is missing", worse as more features go missing. Proposes CP-MDA-Exact / CP-MDA-Nested (and CQR-MDA-Nested for regression), mask-conditional validity (MCV). Experiments: synthetic, semi-synthetic (meps_19, bio, concrete, bike) and real critical-care data; code on GitHub. — [PMLR](https://proceedings.mlr.press/v202/zaffran23a.html); [arXiv 2306.02732](https://arxiv.org/pdf/2306.02732). Status: search summary only.
- Extension to classification and regression: "Predictive Uncertainty Quantification with Missing Covariates" (arXiv 2405.15641) introduces CP-MDA-Nested* with sets for both tasks; under MCAR it is valid conditionally on any pattern, and the more missing values, the larger the uncertainty. — [arXiv](https://arxiv.org/html/2405.15641v1). Status: search summary only.
- Fan, Park, Vo, Brunel, "Mask-Conditional Conformal Prediction: Valid Uncertainty For All Missing Data Mechanisms", AISTATS 2026 (PMLR v300): weighted CP plus an ARC correction, claimed valid under MAR and MNAR; says CP-MDA is limited to MCAR and tends to be conservative, and that under MCAR CP-MDA-Nested* is MCV only at level 2*alpha; intervals narrower than standard MCV methods. Per-table numbers not seen. — [arXiv 2512.14221](https://arxiv.org/pdf/2512.14221); [PMLR](https://proceedings.mlr.press/v300/fan26a.html). Status: search summary only.
- Kong, Liu, Yang, kernel-smoothing nonexchangeable CP targeting marginal and mask-conditional validity. — [arXiv 2504.12582](https://arxiv.org/pdf/2504.12582v2). Status: search summary only.
- Metrics used across the agricultural CP papers above: empirical coverage and set size/width (Melki; Farag; ERAPS), with normalised width recommended alongside coverage (PINAW); ECE is a general calibration metric found mainly outside agriculture. — see sections 2-3 links. Status: search summary only.

### Inferences (reviewer-bar synthesis; my judgement, not sourced from a venue checklist)
- Minimum for "research-level" at CEA / ESWA / KBS: at least two or three datasets (the Kaggle set alone is "groundwork"; add real field or multi-site data with non-random splits), explicit missingness mechanisms (MCAR, MAR, MNAR) and rates (e.g. 10-50%), baselines (naive split CP on imputed data, CP-MDA-Nested*, mask-conditional/weighted CP of Fan et al., plus non-conformal UQ such as ensembles/MC-dropout/entropy), metrics (marginal coverage, worst-mask and mean-mask coverage, set size or width, singleton rate, accuracy at fixed coverage), repeated runs with CIs and paired tests, ablations (imputer choice, score function, calibration-set size), and honest reporting of negative results (e.g. MNAR failures, conservative sets).
- A workshop (Climate Change AI, AI for Agriculture) would accept a smaller scope: one clean negative or empirical finding with released code, if the evaluation is honest.
- Negative-result norms in applied agriculture journals: not found; the ML venues above emphasise reporting where methods fail (Zaffran reports dramatic under-coverage when the key variable is missing).

### Gaps
- No venue-specific reviewer checklist found (author guidelines were not opened; only listing text).
- Numeric comparisons of CP-MDA against baselines were not extractable from search text.

## 5. Abstention / selective prediction / "ask for more data" in agricultural decision support

### Takeaway
I found no paper implementing abstention or reject-option policies for crop recommendation; the one relevant search returned only general decision-support literature. This is a gap, and a possible differentiator.

### Cited Findings
- Decision-support framing: AHDB says decision support systems are designed to "support" rather than make decisions. — [AHDB](https://ahdb.org.uk/risky-business-can-decision-support-systems-narrow-the-odds-on-making-better-choices). Status: search summary only.
- An AgriDSS must fit farmers' practice and situated knowledge. — [SLU](https://pub.epsilon.slu.se/id/document/20386543). Status: search summary only.
- Agricultural DSS are "neither fully utilised nor appropriate for the complexity of daily decisions" (pesticide DSS survey), and a Myanmar fertiliser study stresses accounting for risk aversion. — [CORE](https://core.ac.uk/download/217299447.pdf); [AgEcon](https://ageconsearch.umn.edu/record/305248/files/177FinancialimperativesforfertiliserdecisionsbysmallholdersinMyanmar.pdf). Status: search summary only.
- Adjacent: Kumar et al. frame NGBoost/MC-dropout uncertainty inside a cost-sensitive loss to "minimize risky recommendations", which is a soft form of risk-aware recommendation, not abstention (see Section 1). Melki et al. weed pipeline treats set size as ambiguity (larger sets when input is ambiguous). Land-cover conformal work uses set size as a pixel-level uncertainty indicator. — [Atlantis Press](https://www.atlantis-press.com/proceedings/computatia-26/126025672); [Melki arXiv](https://ar5iv.labs.arxiv.org/html/2308.15094); [par.nsf.gov 10504965](https://par.nsf.gov/servlets/purl/10504965).

### Inferences
- A "return a set / abstain when the set has more than k crops or when critical sensors are missing" policy with a risk-coverage curve is not evidenced in the agriculture literature I found, so it can be presented as a design contribution, but it needs to be evaluated with selective-risk metrics.

### Gaps
- Selective classification, "learning to defer" or "request more measurements" applied to crop recommendation: not found with the terms used; keywords "selective classification" and "learning to defer" were suggested but not searched.

## Overall calibration (my synthesis)
- Groundwork: Kaggle-only, single random split, accuracy >99%, one missingness type, no repeats or CIs.
- Research-level: multi-dataset incl. non-random splits, mechanism-aware missingness (MCAR/MAR/MNAR), CP-MDA-Nested* and Fan et al. weighted CP as baselines, worst-mask coverage plus set size, statistics with CIs, negative results.
- All numbers above should be re-verified against the full text before citation, since only search summaries could be read.
