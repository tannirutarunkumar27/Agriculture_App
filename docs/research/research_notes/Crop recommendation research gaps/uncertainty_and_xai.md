# Uncertainty quantification, calibration and explainable AI for tabular crop recommendation (state of the art to late 2026)

**Provenance and verification status (read first).**
- Research date: 2026-12-01. About 25 WebSearch calls. WebFetch could not resolve arxiv.org, proceedings.neurips.cc, opus.lib.uts.edu.au or atlantis-press.com in this sandbox (hosts not allowed), so no full text was opened.
- Every "Cited Finding" below is therefore taken from search-result snippets or abstracts, not from reading the full paper. Treat numbers as "as reported in the abstract or snippet".
- Items I know from background knowledge but did NOT locate in this session are listed in the "Unverified" block at the end of each section. They carry no URL and should not be cited without checking.
- Several 2026 arXiv items (IDs 2601-2610) appeared in search results with only a title or snippet. They are marked "snippet only" and may be unreviewed preprints.

---

## 1. UQ methods and guarantees for multi-class tabular recommendation: which fits a "set of viable crops with a coverage guarantee"?

### Takeaway
Only conformal prediction gives a finite-sample, distribution-free guarantee for a set-valued output. Ensembles, MC-dropout, Bayesian nets and evidential methods give heuristic scores with no coverage guarantee, and evidential deep learning has been criticised for not representing epistemic uncertainty faithfully. The sensible design is: a well-calibrated base model (GBDT or NN ensemble), then split-conformal sets (APS/RAPS-style scores, class-conditional or clustered calibration for rare crops), with weighted or non-exchangeable variants if shift is expected.

### Cited Findings
**Conformal prediction (guarantees and variants)**
- Angelopoulos and Bates' tutorial: conformal prediction produces prediction sets with finite-sample guarantees that do not depend on distributional or model assumptions, and it can wrap any pre-trained model; code is public — [arXiv 2107.07511](https://arxiv.org/abs/2107.07511).
- Romano, Sesia and Candès (NeurIPS 2020), APS: a conformity score aiming at marginal validity plus approximate conditional coverage; the paper notes that exact conditional coverage is impossible in theory without strong modelling assumptions — [arXiv 2006.02544](https://arxiv.org/abs/2006.02544).
- RAPS (Angelopoulos, Bates, Malik, Jordan): regularises the small scores of unlikely classes to give stabler, smaller sets. On ImageNet at alpha=10% the reported mean set size is about 19 for APS versus about 2 for RAPS. The classifier is first temperature-scaled on the calibration set (Guo et al. procedure) — [arXiv 2009.14193](https://arxiv.org/pdf/2009.14193). Caveat: these numbers are for 1000-class ImageNet; effect on a 22-class tabular problem is untested.
- Class-conditional coverage with many classes (Ding, Angelopoulos, Bates, Jordan, Tibshirani, NeurIPS 2023): "clustered conformal" clusters classes with similar conformal scores and calibrates per cluster. It sits between standard conformal (pools all classes) and classwise conformal (high variance when per-class data is scarce). Evaluated on four image datasets with up to 1000 classes — [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/cb931eddd563f8d473c355518ce8601c-Abstract.html), [arXiv 2306.09335](https://arxiv.org/abs/2306.09335).
- Weighted conformal under covariate shift (Tibshirani, Barber, Candès, Ramdas, NeurIPS 2019): valid intervals when train and test covariate distributions differ, provided the likelihood ratio is known or can be estimated from unlabeled test covariates — [arXiv 1904.06019](https://arxiv.org/abs/1904.06019).
- Conformal risk control (Angelopoulos, Bates, Fisch, Lei, Schuster, ICLR 2024): controls the expected value of any monotone loss (not only miscoverage), with extensions to distribution shift — [ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/f3549ef9b5ff520a7e41ff3cc306ab2b-Abstract-Conference.html). Non-exchangeable conformal risk control (Farinhas et al., ICLR 2024) lets data be weighted by relevance to the test point, for change points or drift — [arXiv 2310.01262](https://arxiv.org/abs/2310.01262v2). I did not locate the Barber et al. "beyond exchangeability" paper itself in search results (see Unverified).
- Sets help humans: in a pre-registered randomised trial (Cresswell et al., ICML 2024), humans given conformal sets were more accurate than with fixed-size top-k sets of equal coverage, though speed did not always improve — [arXiv 2401.13744](https://arxiv.org/abs/2401.13744), [PMLR](https://proceedings.mlr.press/v235/cresswell24a.html). Image tasks, not agronomy.

**Calibration and post-hoc scaling**
- Guo et al. (ICML 2017): modern deep nets are poorly calibrated; temperature scaling (single-parameter Platt variant) is often the most effective post-hoc fix and does not change argmax/accuracy; ECE is the headline metric (equal-width bins) — [PMLR v70](https://proceedings.mlr.press/v70/guo17a.html).
- Ovadia et al. (NeurIPS 2019): post-hoc calibration that works i.i.d. can break down under dataset shift; quality of uncertainty degrades with shift for all methods; ensembles were the most robust of the compared approaches — [arXiv 1906.02530](https://arxiv.org/abs/1906.02530). Image/text/criteo benchmark, not agronomic tabular.
- Tabular-specific 2026 snippet-only results: a benchmark of 21 classifiers on TabArena binary tasks (CatBoost, XGBoost, LightGBM, TabPFN v2, TabM) reports that Platt scaling and isotonic regression can systematically degrade proper scoring performance for strong modern tabular models — [arXiv 2601.19944](https://arxiv.org/html/2601.19944v1) (snippet only; binary tasks only, so multi-class applicability is unverified).
- Snippet-only: a 2026 benchmark of tabular foundation models under conformal prediction reports TFMs have the best AUC but lower conditional coverage (size-stratified coverage, SSCS) than GBDTs — [arXiv 2605.28554](https://arxiv.org/pdf/2605.28554). A separate snippet reports TabPFN best on NLL and ECE but in the lower half on conformal set efficiency on frozen embeddings — [arXiv 2607.11007](https://arxiv.org/pdf/2607.11007). Neither was read; I found no benchmark of FT-Transformer under conformal prediction.

**Bayesian / evidential / ensemble methods**
- Evidential deep learning critique (Jürgens et al., ICML 2024): the answer to "is epistemic uncertainty faithfully represented by EDL methods?" is negative. Issues cited include identifiability and convergence of second-order loss minimisation, and that epistemic measures are relative rather than absolute — [arXiv 2402.09056](https://arxiv.org/abs/2402.09056), [PMLR v235](https://proceedings.mlr.press/v235/juergens24a.html).
- GBDT uncertainty (Malinin, Prokhorenkova, Ustimenko, ICLR 2021): standard GBDT only captures data (aleatoric) uncertainty; ensembles of gradient-boosted models detect out-of-domain inputs but have limited ability to improve total uncertainty; Stochastic Gradient Langevin Boosting yields a "virtual ensemble" from a single model — [arXiv 2006.10562](https://arxiv.org/abs/2006.10562v4).
- NGBoost (Duan et al., ICML 2020): boosting of conditional distribution parameters using natural gradients, any base learner and scoring rule; it is framed for probabilistic prediction (primarily regression) — [PMLR v119](https://proceedings.mlr.press/v119/duan20a.html). Applicability to multi-class classification is not established in what I located.

**Selective prediction / reject option**
- Jaeger et al. (ICLR 2023 oral): failure-detection research is split across misclassification detection, selective classification, OOD detection with separate protocols; in a large study a simple softmax-response baseline was best overall; they warn that ranking metrics like AUROC alone are an inadequate evaluation — [arXiv 2211.15259](https://arxiv.org/abs/2211.15259).

### Inferences
- A set-valued crop recommender with a stated coverage target (e.g. 90%) is exactly the conformal output type; no non-conformal method in this list offers the guarantee. The guarantee is marginal, so rare crops may be under-covered; class-conditional or clustered calibration (Ding et al.) is the standard remedy, but with ~100 samples per class (see section 3) the classwise quantile estimates are high-variance, which is precisely the regime clustered conformal targets.
- Calibration (temperature scaling) is not required for conformal validity but affects set size and adaptivity; RAPS/APS explicitly calibrate first. For GBDTs, which are often already well calibrated, post-hoc scaling may not help and might hurt (per the TabArena snippet, binary only).
- Aleatoric/epistemic splits from ensembles (mutual information) or virtual ensembles are useful as a diagnostic but have no guarantee and, for GBDT, the evidence located says total-uncertainty gains are limited.
- Conformal under covariate shift (weighted CP) needs a density-ratio estimate; with few features and a handful of regions this is feasible but untested for agronomy.

### Gaps
- No peer-reviewed benchmark located that compares split / APS / RAPS / class-conditional conformal on small, multi-class tabular data with GBDT vs NN vs TabPFN.
- Could not open the full text of any paper (host restrictions), so quantitative claims are abstract-level.
- Unverified (background knowledge, not located this session; no URLs): Vovk's Mondrian/class-conditional conformal (2003 onward); Sadinle et al. "least ambiguous set-valued classifiers" (LAC score); Barber, Candès, Ramdas, Tibshirani "Conformal prediction beyond exchangeability" (Annals of Statistics 2023); Gibbs, Cherian, Candès "Conformal prediction with conditional guarantees"; Gal and Ghahramani MC-dropout (2016); Lakshminarayanan et al. deep ensembles (2017); Sensoy et al. evidential deep learning (2018); Gorishniy et al. FT-Transformer (2021); Hüllermeier and Waegeman aleatoric/epistemic review; Brier score, adaptive/classwise ECE definitions (Nixon et al. 2019); BART / Bayesian tree ensembles; Geifman and El-Yaniv selective classification (2017); Platt/isotonic/Dirichlet calibration.

---

## 2. Agriculture-specific UQ: crop recommendation, yield prediction, risk-aware decisions

### Takeaway
Uncertainty-aware crop *recommendation* is almost unexplored: the located work uses entropy of ensembles, and (snippet only) MC-dropout plus NGBoost, with no coverage guarantee. Conformal prediction in agriculture exists mainly for yield regression and image classification. Risk-aware decision-making (CVaR, robust optimisation) exists for cultivar/management selection but is not coupled to set-valued classifiers.

### Cited Findings
**Crop recommendation with UQ**
- Alam and Esichaikul, "An approach for crop recommendation with uncertainty quantification based on machine learning for sustainable agricultural decision-making", Results in Engineering 26 (2025) 105505, DOI 10.1016/j.rineng.2025.105505: ensemble ML with entropy-based uncertainty; reported accuracy 99.54%; motivated by the claim that most crop recommenders give deterministic single answers — [UTS repository](https://opus.lib.uts.edu.au/handle/10453/195230). I could not open the PDF, so calibration or coverage evaluation (if any) is unknown.
- Snippet only: a 2026 COMPUTATIA conference paper (Atul Kumar et al.) on uncertainty-aware crop recommendation using Monte Carlo Dropout and NGBoost — [Atlantis Press](https://www.atlantis-press.com/proceedings/computatia-26/126025672). Not read; relevant because it is the nearest match to MC-dropout-as-safety-signal critique target.
- My searches for "conformal prediction" plus "crop recommendation" on tabular soil/climate data returned no paper that does this.

**Conformal in other agricultural tasks**
- HSE-GNN-CP: graph neural network plus conformal prediction for global yield forecasting, argued as adding finite-sample validity that ensembles and Bayesian methods lack — [MDPI Information 17(2):141](https://www.mdpi.com/2078-2489/17/2/141) (snippet only).
- AgroX-MoE-CP: mixture-of-experts with split conformal intervals across plot and country scale — [JCIS, Islamia Univ. Bahawalpur](https://journals.iub.edu.pk/index.php/JCIS/article/view/4398) (snippet only).
- A Uganda maize study using conformal intervals from out-of-fold residuals reported 91.7% and 96.3% empirical coverage at nominal 90% and 95% — [source as returned by search](https://nru.uncst.go.ug/bitstreams/313c1654-0dc3-4ea3-984d-4393bb4bacbc/download) (snippet only; I could not confirm the mapping of this URL to that specific study, so check before citing).
- Group-conditional conformal prediction via quantile-regression calibration for crop and weed image classification (Melki et al., ICCVW 2023) — [arXiv 2308.15094](https://arxiv.org/abs/2308.15094). Conformal for weed detection with a guaranteed detection rate of at least 90% — [arXiv 2501.07185](https://arxiv.org/html/2501.07185v1) (snippet only). Inductive conformal prediction for cauliflower harvest-readiness classification, compared with other UQ methods (Farag et al., ICCVW 2023) — [CVF open access](https://openaccess.thecvf.com/content/ICCV2023W/CVPPA/papers/Farag_Inductive_Conformal_Prediction_for_Harvest-Readiness_Classification_of_Cauliflower_Plants_A_ICCVW_2023_paper.pdf).

**Risk-aware decisions**
- Akhavizadegan et al.: CVaR-based risk-averse optimisation of farm management and cultivar choice, using the APSIM crop simulator with parallel Bayesian optimisation across 25 US Corn Belt locations — [arXiv 2208.04840](https://arxiv.org/abs/2208.04840). Process-model based, not a learned classifier.
- Zhong et al.: hierarchical ML yield prediction for soybean varieties fed into decision models that trade yield against risk by farmer risk-aversion, including a robust formulation maximising an alpha-quantile — [arXiv 1711.05809](https://arxiv.org/pdf/1711.05809v1.pdf).
- Gautron et al.: fertilizer-practice comparison with CVaR plus an agronomic metric, towards risk-aware management advice — [arXiv 2210.04537](https://arxiv.org/pdf/2210.04537).

### Inferences
- The Alam and Esichaikul entropy approach is "uncertainty reporting" without a stated guarantee; a conformal layer would be a direct, citable improvement and would be novel relative to what I located.
- A natural bridge between sets and decisions: conformal set -> expected-utility or CVaR ranking within the set (using yield/price distributions), with conformal risk control for a bounded-loss guarantee. I found no paper doing this for crop recommendation.
- The yield-conformal literature is small, recent and largely lower-visibility venues; coverage claims there should be checked in full text before use as "prior art" claims.

### Gaps
- No located paper on Bayesian trees/BART or Bayesian NNs for crop recommendation.
- No located agronomic work on conformal prediction under geographic or climatic covariate shift for classification.
- Unverified (background only): conformal decision theory (Lekeufack et al.), decision-theoretic use of prediction sets (Straitouri et al.), and any Computers and Electronics in Agriculture papers on conformal yield prediction. Not located.

---

## 3. Critique and evaluation: MC-dropout as a "safety" signal on near-saturated data; how to evaluate UQ properly

### Takeaway
On a benchmark where accuracy is ~99%+ there are almost no errors to detect, so selective-risk curves, AUROC for misclassification detection and ECE are statistically uninformative, and MC-dropout "confidence" mostly reflects class separation, not safety. UQ must be evaluated on conditions where errors exist: injected covariate/label shift, region-held-out splits and OOD inputs, using coverage, set size, conditional coverage, selective-risk curves and OOD AUROC together.

### Cited Findings
- The Kaggle-style Crop Recommendation benchmark (7 features N, P, K, temperature, humidity, pH, rainfall; 22 crops) is described as the most commonly used benchmark; geographic and distributional representativeness is questioned (Indian soils, rare high-value crops absent or under-represented) — [AgroSense 2.0, arXiv 2606.21892](https://arxiv.org/pdf/2606.21892) (snippet only). I found no direct critique of the dataset's provenance or its near-100% scores.
- Reported accuracies near saturation in this literature, e.g. 99.54% for the entropy-UQ ensemble — [UTS repository](https://opus.lib.uts.edu.au/handle/10453/195230).
- Snippet-only title: "Crop Yield Prediction for Punjab, Pakistan: A Tree-Ensemble and Leaf-Health Prototype, and What Random Validation Hides" — [arXiv 2610.07059](https://arxiv.org/pdf/2610.07059). Title alone suggests the same random-vs-grouped-validation concern; content not read.
- UQ quality degrades under dataset shift for all methods compared, and i.i.d. calibration does not transfer — [Ovadia et al.](https://arxiv.org/abs/1906.02530).
- Failure-detection evaluation: a plain softmax-response baseline beat the sophisticated methods overall; AUROC on success-vs-failure ranking alone is a flawed protocol; evaluation should be requirement-driven and include shifts — [Jaeger et al.](https://arxiv.org/abs/2211.15259).
- Evidential methods: epistemic scores are relative and not guaranteed to track true epistemic uncertainty — [Jürgens et al.](https://arxiv.org/abs/2402.09056). I located no equivalent paper specifically on MC-dropout's theoretical limits (see Unverified).
- Conformal evaluation metrics: coverage, average set size, and conditional/class-conditional coverage (class-conditional gaps are the concern in Ding et al.) — [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/cb931eddd563f8d473c355518ce8601c-Abstract.html); size-stratified coverage used for tabular foundation models — [arXiv 2605.28554](https://arxiv.org/pdf/2605.28554) (snippet only).

### Inferences
- With ~99% accuracy and, by background knowledge (unverified here), roughly 100 balanced synthetic-looking samples per class, the held-out error count in a 20% test split is single digits; a selective-risk curve or AUROC on those few errors has enormous variance. Recommend reporting bootstrap confidence intervals and, more importantly, creating error-rich evaluation regimes.
- Proposed protocol (my design, not from a single source): (1) coverage and set size at several alpha; (2) class-conditional coverage gap and worst-class coverage; (3) selective risk vs coverage curves with AURC and bootstrap CIs; (4) OOD AUROC with injected shifts: Gaussian noise of increasing sigma on features, mean shifts on rainfall/temperature/pH, feature-correlation-breaking permutations, out-of-range values, and held-out-crop (unseen class) as an open-set test; (5) region/cluster-held-out splits; (6) proper scoring (NLL, Brier) alongside ECE with adaptive binning; (7) label-noise injection to test whether uncertainty tracks it.
- A saturated benchmark can make MC-dropout look "safe" simply because the data are separable: predictive entropy is near zero everywhere inside the training support, and mass in-distribution cannot distinguish "easy" from "unknown". The real test is OOD behaviour, where, per Ovadia et al., all methods degrade and ensembles usually do best.

### Gaps
- No located source quantifies how the Crop Recommendation dataset was generated or whether it contains near-duplicates; this must be checked empirically (duplicate/near-duplicate analysis) in the paper's own experiments.
- Unverified background: Gal and Ghahramani's Bayesian interpretation and later critiques (e.g. Folgoc et al., "Is MC dropout Bayesian?"), Nixon et al. on ECE binning, Brier decomposition, Hendrycks-Gimpel max-softmax baseline, Mahalanobis OOD detector. Not located.

---

## 4. XAI for tabular crop recommendation: methods, pitfalls, faithfulness, human-centred evaluation

### Takeaway
SHAP and LIME dominate agricultural XAI papers, with counterfactuals (DiCE) appearing in a few; evaluation is almost always qualitative plots, with no faithfulness metrics and no farmer or extension-officer studies located. General XAI literature shows post-hoc explainers disagree, can be manipulated, and have formal limits, so agronomic claims must be tested for faithfulness and stability, and counterfactuals must respect agronomic actionability.

### Cited Findings
**Agriculture-specific XAI**
- AgroXAI (Dec 2024): edge-computing crop recommender using ELI5, LIME and SHAP for local/global explanations and a counterfactual method for regional alternative crops — [arXiv 2412.16196](https://arxiv.org/abs/2412.16196). Abstract-level; no quantitative faithfulness evaluation was visible.
- "Role of Explainable AI in Crop Recommendation": LIME, SHAP and dice_ml counterfactuals on a crop recommendation dataset — [IJISA v17 n1](https://www.mecs-press.org/ijisa/ijisa-v17-n1/IJISA-V17-N1-3.pdf).
- Model-agnostic XAI (SHAP, LIME, PDP) with tree classifiers, with counterfactual analysis — [Manipal repository](https://researcher.manipal.edu/en/publications/a-study-on-application-of-model-agnostic-explainable-ai-technique/).
- Bouni et al., random forest with SHAP and LIME — [J. Electrical and Computer Engineering 2024 (DOAJ)](https://doaj.org/article/d43cd7590d154f85bae18d5817854ef9).
- Analysis of XAI models for smart agriculture comparing SHAP and LIME — [Multimedia Tools and Applications 2024](https://link.springer.com/article/10.1007/s11042-023-17978-z).
- XAI-CROP, claims better accuracy and transparency vs other systems; the evaluation appears technical, not user-based — [Neural Computing and Applications 2024](https://link.springer.com/10.1007/s00521-023-09391-2).
- Agentic XAI: an LLM iteratively refines SHAP output into farmer-facing advice on rice from 26 fields in Japan; best explanations at refinement rounds 3-4, with quality dropping when over-refined; expert evaluation, not a farmer study — [arXiv 2512.21066](https://arxiv.org/pdf/2512.21066).
- A survey of German dairy farmers and software providers on explanation formats and trust, authors note it is not representative (small sample) — [arXiv 2506.11665](https://arxiv.org/pdf/2506.11665.pdf) (snippet only; not crop recommendation).
- I found no user study with farmers and extension officers evaluating crop-recommendation explanations.

**General XAI methodology and pitfalls**
- Counterfactuals: DiCE generates a set of diverse counterfactuals via determinantal point processes, with feasibility and diversity as key properties; the code is public; the original experiments were on COMPAS, Adult, German Credit and Lending Club, not agronomy — [Mothilal et al., arXiv 1905.07697](https://arxiv.org/abs/1905.07697).
- LIME and SHAP can be fooled: a scaffolded classifier can behave arbitrarily differently on off-manifold perturbation samples and hide bias — [Slack et al., arXiv 1911.02508](https://arxiv.org/abs/1911.02508).
- Disagreement problem: 84% of interviewed data scientists encountered conflicting post-hoc explanations; in a user study 86% of responses used arbitrary heuristics or did not know how to resolve it; published in TMLR — [Krishna et al., arXiv 2202.01602](https://arxiv.org/abs/2202.01602).
- Shapley-value critiques: formal properties may not match what an explanation should do; fixing requires causal reasoning; authors advise caution except in narrow settings with clear interpretation — [Kumar et al., ICML 2020, arXiv 2002.11097](https://arxiv.org/abs/2002.11097).
- Attention as explanation: Jain and Wallace (arXiv 1902.10186) argue attention weights are not reliable explanations; Wiegreffe and Pinter reply that it depends on the definition of explanation and propose tests (uniform-weights baseline, seed-variance calibration) — [ACL Anthology D19-1002](https://aclanthology.org/D19-1002/). Both are NLP-centred; applicability to FT-Transformer is by analogy (see Inferences).
- Conformal sets as human decision aid improved accuracy in a randomised trial (above) — [Cresswell et al.](https://arxiv.org/abs/2401.13744).

### Inferences
- For GBDT/random forest, TreeSHAP is the pragmatic default (exact for tree models). Its caveats come from the Shapley critiques: interventional vs conditional value functions, correlated features (N, P, K, pH, rainfall are correlated in agronomic data), and the fact that attributions explain the *model*, not the agronomy.
- FT-Transformer attention should not be presented as an explanation. Use gradient-/perturbation-based attributions or a surrogate and validate with faithfulness tests; the Jain-Wallace/Wiegreffe-Pinter debate suggests at minimum testing attention against alternative attributions and permuted-attention baselines.
- "What to change to make crop X viable" is an actionable-recourse problem. Constraints needed (my proposal): immutable features (rainfall, temperature, humidity in-season) vs mutable (N, P, K via fertiliser, pH via liming); plausibility ranges per crop; cost model; and a check that the counterfactual is in-distribution (to avoid DiCE producing off-manifold recipes). This is not addressed in the located agricultural XAI papers.
- Faithfulness metrics to implement (background-knowledge names, not located this session; see Unverified): deletion/insertion AUC, infidelity and sensitivity (Yeh et al. 2019), stability / local Lipschitz (Alvarez-Melis and Jaakkola), explanation agreement across methods (rank correlation as in the disagreement problem), and counterfactual validity, proximity, sparsity, diversity, plausibility. Quantus (toolkit) for implementations.
- Human-centred evaluation design: tasks with extension officers (decision accuracy, calibration of trust, reliance on correct vs incorrect recommendations) with and without sets/explanations, as in the Cresswell et al. protocol; sample sizes realistic for agriculture are small, so use within-subject designs.

### Gaps
- No located concept-based, prototype-based or rule-based (e.g. decision-rule extraction) XAI paper specific to crop recommendation. Background candidates not verified: Anchors, rule lists, ProtoPNet, concept bottleneck models, EBM/GAMs as inherently interpretable alternatives.
- No located study of attention explanations for FT-Transformer on agronomic tabular data.
- No located farmer/extension officer evaluation of crop-recommendation explanations (the closest are an expert evaluation of an LLM pipeline and a dairy survey).
- Unverified background (no URLs): Lundberg et al. TreeSHAP / "From local explanations to global understanding" (2020); Ribeiro et al. LIME (2016); Wachter et al. counterfactuals (2018); Ustun et al. actionable recourse (2019); Karimi et al. recourse survey; Hooker et al. ROAR; Yeh et al. infidelity; Alvarez-Melis and Jaakkola robustness; Hedström et al. Quantus; Doshi-Velez and Kim; Poursabzi-Sangdeh et al. human-subject manipulation of interpretability; Rudin 2019.

---

## 5. Risks of explanations that are not computed (hard-coded figures) and how to make explanations verifiable and reproducible

### Takeaway
I located no paper specifically about "hard-coded explanation figures". The risk follows from general results: explanations are model- and method-dependent, can be manipulated, and practitioners cannot adjudicate disagreements; therefore any explanation shipped in an app or paper must be generated by code from the deployed artifact, with provenance, so that it can be re-run and tested.

### Cited Findings
- Different post-hoc methods disagree on the same prediction, and practitioners mostly resolve disagreement arbitrarily (86% of responses in the user study) — [Krishna et al.](https://arxiv.org/abs/2202.01602). Implication: a static, unverified figure cannot be assumed faithful.
- Perturbation-based explainers can be made to output innocuous explanations for a biased model — [Slack et al.](https://arxiv.org/abs/1911.02508). A later AAAI 2023 paper (Carmichael and Scheirer) proposes detection and defence — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/25847).
- Shapley-based explanations can mislead as feature-importance measures and are advised only in narrow, well-specified settings — [Kumar et al.](https://arxiv.org/abs/2002.11097).
- LLM-generated explanation pipelines show a bias-variance-like decline with over-refinement of explanations, so generated text can drift from the underlying attribution — [Agentic XAI](https://arxiv.org/pdf/2512.21066) (preprint).

### Inferences
Practical rules for a verifiable explanation system (my recommendations, derived from the above, not from a specific source):
1. No literal numbers in explanation text. Every figure (SHAP value, probability, set, counterfactual) is rendered from a computed object returned by the model API at request time; unit tests fail on any numeric literal in templates.
2. Provenance block on each explanation: model hash and version, training-data hash, library versions (shap, dice-ml), random seeds, background/reference dataset used for SHAP, value-function type (interventional vs conditional), timestamp.
3. Determinism and re-computation check: explanation endpoint recomputes and compares against stored value within tolerance; CI regression tests with golden outputs.
4. Built-in sanity checks shipped with each explanation: additivity/efficiency check (sum of SHAP values plus base value equals model output), counterfactual validity re-check (model actually flips to crop X on the returned input), and stability under small perturbation.
5. Report faithfulness metrics in the paper (deletion/insertion, stability, cross-method agreement) and release code and seeds; label any illustrative figure as illustrative.
6. If LLM-generated natural-language advice is used, constrain it to quote computed values (structured inputs, schema-checked outputs, no free-form numerics) and evaluate for hallucinated numbers.

### Gaps
- No located literature on auditing explanation text for numeric fidelity in agricultural advisory systems.
- Unverified background: reproducibility/FAIR ML guidance, model cards, sanity checks for saliency (Adebayo et al. 2018) — not located in this session.

---

## 6. Open gaps and concrete, separable paper ideas

### Takeaway
Three separable papers are supported by the gaps above: (A) conformal crop-set recommendation with class-conditional and shift-aware guarantees; (B) a critique/benchmark of "uncertainty as a safety signal" on near-saturated agronomic data; (C) verifiable, agronomically actionable explanations with faithfulness metrics and an expert study. A fourth (decision layer) can be folded into A or kept as a follow-up.

### Cited Findings (supporting each idea)
- No located paper does conformal sets for tabular crop recommendation (searches in section 2) while uncertainty-aware recommenders exist without guarantees — [Alam and Esichaikul](https://opus.lib.uts.edu.au/handle/10453/195230).
- Clustered/class-conditional conformal methods exist but were evaluated on image data — [Ding et al.](https://arxiv.org/abs/2306.09335); weighted conformal under covariate shift exists in theory — [Tibshirani et al.](https://arxiv.org/abs/1904.06019).
- Tabular foundation models vs GBDT show a coverage/accuracy trade-off under conformal (snippet only) — [arXiv 2605.28554](https://arxiv.org/pdf/2605.28554).
- Evaluation of failure detection is known to be flawed under protocols that ignore shift — [Jaeger et al.](https://arxiv.org/abs/2211.15259), [Ovadia et al.](https://arxiv.org/abs/1906.02530).
- Agricultural XAI evaluated qualitatively, with counterfactuals but without faithfulness or user evaluation — [AgroXAI](https://arxiv.org/abs/2412.16196), [IJISA](https://www.mecs-press.org/ijisa/ijisa-v17-n1/IJISA-V17-N1-3.pdf).
- Humans benefit from conformal sets vs top-k in an RCT — [Cresswell et al.](https://arxiv.org/abs/2401.13744) — a design template for a farmer/extension study.
- Decision-theoretic layers exist in agriculture outside classification (CVaR, alpha-quantile) — [Akhavizadegan et al.](https://arxiv.org/abs/2208.04840), [Zhong et al.](https://arxiv.org/pdf/1711.05809v1.pdf).

### Inferences (proposed papers; designs are mine)

**Paper A. Conformal crop-set recommendation with class-conditional coverage and shift robustness**
- Question: can a conformal crop recommender give valid, small sets for 22+ crops, including rare ones, and under regional or climatic shift?
- Design: base models = calibrated GBDT (XGBoost/LightGBM/CatBoost), a deep ensemble MLP, FT-Transformer, TabPFN. Scores = LAC, APS, RAPS. Calibration = marginal, classwise, clustered (Ding et al.). Splits = random, plus grouped by region/agro-climatic zone (use multi-region data beyond the Kaggle set, e.g. real soil/climate sources, and a held-out-zone design). Shifts = real region-held-out and synthetic injection (feature mean shift, noise); weighted CP with a classifier-based density ratio, and non-exchangeable weighting. Baselines = MC-dropout/ensemble entropy thresholds, top-k, temperature-scaled softmax mass. Metrics = marginal and class-conditional coverage, worst-class coverage, set size, singleton rate, size-stratified coverage, bootstrap CIs over many calibration/test resamples (coverage is random for a single split).
- Optional extension: choose among sets by expected utility/CVaR using yield and price distributions; use conformal risk control to bound expected agronomic loss.
- Target venues: Computers and Electronics in Agriculture; Agricultural Systems; Expert Systems with Applications; workshop at NeurIPS/ICML (Climate Change AI, tabular or conformal workshops). A methodological spin (clustered conformal at ~100 samples per class, shift) could target UAI/AISTATS-style applied tracks, though that is a stretch for pure application work.

**Paper B. "Is MC-dropout a safety signal?" Evaluating uncertainty on saturated agronomic benchmarks**
- Question: on near-saturated tabular data, do MC-dropout, deep ensembles, GBDT virtual ensembles, NGBoost-style and evidential outputs carry information beyond max-softmax, and does that survive shift?
- Design: replicate the typical pipeline (MLP + MC-dropout, entropy), add comparators (softmax response baseline per Jaeger et al.; ensembles; virtual ensembles; conformal set size as uncertainty). Evaluate i.i.d. (show metrics degenerate: few errors, bootstrap CIs) and under controlled shift ladders (noise, mean shift, correlation-breaking, out-of-range, held-out crop as open-set, label noise, region-held-out). Metrics = AURC / selective-risk vs coverage with CIs, OOD AUROC and AUPR, ECE (adaptive and classwise), NLL, Brier, rank correlation between uncertainty measures. Also duplicate/near-duplicate audit of the dataset.
- Target venues: TMLR; Computers and Electronics in Agriculture (critique/benchmark); NeurIPS Datasets and Benchmarks or a workshop on uncertainty/ReALML-type tracks.

**Paper C. Verifiable and actionable explanations for crop recommendation**
- Question: are SHAP/LIME/DiCE explanations for crop recommendation faithful, stable and agronomically actionable, and do they help extension officers?
- Design: TreeSHAP (interventional and path-dependent), KernelSHAP, LIME, a rule/GAM/EBM interpretable baseline, and FT-Transformer attention as a negative-control. Faithfulness: deletion/insertion, infidelity, local stability, cross-method rank agreement (disagreement problem), plus sanity checks. Counterfactuals: DiCE with agronomic constraints (immutable climate, mutable NPK/pH within cost bounds), plausibility via data-manifold or kNN-distance filter, and validity re-check; report validity, proximity, sparsity, diversity, feasibility. Reproducibility: explanations computed from artifacts with provenance and numeric-literal tests (section 5). Human study: within-subject design with extension officers/agronomists (set + explanation vs set only vs explanation only), outcomes = decision accuracy, calibrated reliance, time, trust, following Cresswell et al. Also test whether explanations make recommendations appear more trustworthy when they are wrong.
- Target venues: Expert Systems with Applications; Information Fusion; Computers and Electronics in Agriculture; ACM IUI or FAccT for the human-study part.

**Cross-cutting gap list**: (1) conformal sets for tabular crop recommendation with class-conditional coverage; (2) geographic/climate covariate shift evaluation for recommendation; (3) lack of non-saturated, real-world, multi-region recommendation benchmarks; (4) coupling of sets to risk-aware decisions (CVaR, expected utility, conformal risk control); (5) faithfulness and stability metrics for agricultural XAI; (6) actionable-recourse formulations with agronomic constraints; (7) human-centred studies with farmers or extension officers; (8) verifiable explanation generation (provenance, no hard-coded numbers).

### Gaps
- Feasibility of Paper A depends on obtaining real multi-region labelled data; the Kaggle-style dataset (22 crops, 7 features) alone cannot support region-shift claims (its representativeness is questioned in the AgroSense 2.0 snippet — [arXiv 2606.21892](https://arxiv.org/pdf/2606.21892)).
- Venue acceptance rates, formatting and deadlines were not researched; the venue suggestions are judgement-based, not sourced.
- I did not verify novelty claims by exhaustive search; "no paper found" means "none surfaced in ~25 searches".

---

## Appendix: items to verify before citing (flagged)
- Snippet-only 2026 preprints: arXiv 2601.19944, 2605.28554, 2607.11007, 2606.21892, 2610.07059.
- Snippet-only agricultural conformal papers: HSE-GNN-CP (MDPI Information 17(2):141), AgroX-MoE-CP (JCIS), Uganda maize study (URL-to-paper mapping uncertain).
- COMPUTATIA 2026 (Atul Kumar et al.) MC-dropout + NGBoost crop recommendation: author list and results unverified.
- arXiv 2506.11665 (dairy farmer survey): topic/mapping from a single search snippet.
- Network limitation: arxiv.org, proceedings.neurips.cc, opus.lib.uts.edu.au and atlantis-press.com were not fetchable in this session; if those hosts are allowed later, the full texts of Alam and Esichaikul (Results in Engineering 2025), the COMPUTATIA paper, AgroXAI and the conformal-agriculture papers should be read first.
