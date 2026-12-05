# Papers 1+2: crop-recommendation audit, knowledge injection, benchmarks, novelty (Kaggle Crop_recommendation)

Method and reliability note (read first). All evidence below comes from WebSearch result summaries (snippet-level). Direct page fetches failed for kaggle.com, arxiv.org, link.springer.com, fao.org, huggingface.co and academia.edu (DNS/host not allowed in this session), so NOTHING here was read from a full primary document. Every cited item is therefore UNVERIFIED (snippet-level) unless stated otherwise. No arXiv IDs or numbers are given that did not appear in a search result. Items under "Inferences" are my reasoning, not findings. Re-verify each cited item before it goes into a paper.

---

## 1. Provenance of the Kaggle Crop Recommendation dataset, published audits, 99%+ papers, and how proper evaluation changes conclusions

### Takeaway
The file is widely described as 2,200 rows, 22 crops, 100 rows per crop, 7 numeric predictors, no missing values, but its origin is described inconsistently (uploader says "augmented" from India rainfall/climate/fertilizer data; others say ICAR, IoT sensors, or "synthesized from agronomic interval models"). A 2026 paper on exactly this dataset (calibration, selective prediction, robustness) appears to already state that provenance is undocumented and the synthetic share cannot be determined; this is both supporting evidence and a direct novelty threat for Paper 1. I found no peer-reviewed provenance audit proving the data is range-sampled.

### Cited Findings
- Consistent facts across sources: 2,200 rows, 22 crops with 100 rows each, seven numeric predictors, no missing values (search-engine synthesis of several GitHub/paper snippets; UNVERIFIED) — [GitHub: Umangparmar107/crop-recommendation-ml](https://github.com/Umangparmar107/crop-recommendation-ml); [GitHub: Enowtakang/CropRecommendation-1 (cites the atharvaingle Kaggle URL)](https://github.com/Enowtakang/CropRecommendation-1)
- A 2022 arXiv paper takes its crop data from the atharvaingle Kaggle page and reports 100 samples per class ("perfectly balanced") — [Farmer's Assistant (arXiv 2204.11340)](https://arxiv.org/pdf/2204.11340) (snippet-level; confirms Kaggle origin and balance, not generation method)
- The uploader's own dataset description reportedly says the data was built by augmenting rainfall, climate and fertilizer data for India (relayed second-hand via a GitHub README snippet; UNVERIFIED, I could not open Kaggle) — [GitHub: AgriSense-Analytics / related repos surfaced in search](https://github.com/Sanjai-E242/AgriSense-Analytics)
- Conflicting provenance claims: a 2024 MDPI-hosted paper says the data came from IoT sensors; another GitHub project calls it a benchmark "synthesized from agronomic interval models rather than sensor telemetry"; Springer paper (s44230-024-00081-3) attributes the Kaggle crop data to the "Food and Agriculture Council of India"/ICAR (UNVERIFIED, snippet) — [Springer s44230-024-00081-3](https://link.springer.com/10.1007/s44230-024-00081-3); [MDPI Eng. Proc. 82/1/95](https://mdpi.com/2673-4591/82/1/95)
- A 2026 manuscript "Beyond accuracy in crop classification: calibration, selective prediction, and robustness" (Academia.edu, AcademiaAI 2(4), DOI 10.20935/AcadAI8570) reportedly: uses the Atharva Ingle Kaggle dataset; states component sources, original collectors, sampling frame, collection years, locations and augmentation procedure are not documented; says the synthetic share cannot be determined from the file and that a matching checksum confirms file identity but not provenance; notes crop classification studies often reach near-100% on it; uses controlled synthetic corruptions as robustness tests (not documented field noise) — [Academia.edu page](https://www.academia.edu/3071-0286/2/4/10.20935/AcadAI8570) (UNVERIFIED snippet; single, possibly un-peer-reviewed source; could not open full text). Treat as a HIGH-PRIORITY paper to read in full.
- Naive Bayes hitting ~99.5% on this table: a GitHub project reports Gaussian Naive Bayes at 99.5% test accuracy under 5-fold CV (README claim, UNVERIFIED) — [Umangparmar107/crop-recommendation-ml](https://github.com/Umangparmar107/crop-recommendation-ml). This is indirect evidence that the classes are near-Gaussian per feature and conditionally independent, which is what range-sampled generation would produce.
- A 2025 arXiv study reports a random forest at about 99.96% under 10-fold CV and flags overfitting concerns itself — [arXiv abs 2505.21201](https://arxiv.org/abs/2505.21201?context=cs) (snippet; unclear whether this is the Ingle dataset; UNVERIFIED)
- CTGAN-augmented variants: an MDPI conference paper concatenated about 1,000 CTGAN rows with the Kaggle data and evaluated on original and concatenated sets (leakage risk unclear from snippet); a CTGAN-expanded study reports the synthetic rows are noisier and gave lower accuracy — [MDPI ECSA-11-20366 (Optimized Ensemble Learning...)](https://doi.org/10.3390/ecsa-11-20366); [Mendeley: CTGAN crop recommendation (Tamil Nadu)](https://data.mendeley.com/datasets/vynxnppr7j)
- Other Kaggle crop-recommendation listings (miadul, nishchalchandel) carry an explicit disclaimer that the data is synthetically generated and may not reflect real-world data — [Kaggle miadul](https://www.kaggle.com/datasets/miadul/crop-recommendation-dataset); [Kaggle nishchalchandel](https://www.kaggle.com/datasets/nishchalchandel/crop-recommendation) (these are different datasets from Ingle's; do not conflate)
- Synthetic-augmentation variants exist: Zenodo "Crop Recommendation Dataset with SMOTE, VAE and CropGAN Synthetic Generated Variants" (2026) — [Zenodo 19709807](https://zenodo.org/records/19709807)
- Stated limitation in another paper: the Kaggle data is static, does not capture temporal variation, and may carry inherent biases (UNVERIFIED snippet) — via search summary, no single source URL retained beyond the MDPI/ECSA hit above.
- Not found: any peer-reviewed paper that quantifies how many 2019-2026 papers report 99%+ on this table; any published group-split / feature-ablation / duplicate-leakage audit of the Ingle table other than the 2026 manuscript above.

### Inferences
- Because Naive Bayes ≈ RF ≈ 99.5% and 100 rows/class exactly, "per-crop range sampling with conditional independence" is the most parsimonious hypothesis, and it is directly testable by you: (a) per-class marginals vs uniform/Gaussian fits (KS tests), (b) within-class feature correlation ≈ 0 (real agronomic data would show N-P-K and temperature-humidity correlations), (c) gap/overlap of per-class ranges, (d) duplicates and near-duplicates (k-NN distance distribution within vs across classes), (e) a 2-3 feature decision tree/rainfall+humidity+N rule reaching near-ceiling. Your own audit presumably covers several of these; the novelty vs the 2026 manuscript is to turn "provenance undocumented" into a quantitative forensic test with a null model (simulate range-sampled data and show the real table is indistinguishable from it).
- "Proper evaluation changes conclusions" evidence in the literature is thin for this table; the credible claim you can make is ablation/robustness outcomes you measured yourself, not citing others.
- Caution on the Academia.edu paper: if it is not peer reviewed, cite it carefully, but a reviewer who knows it will say "calibration/selective prediction/robustness on this table was already done"; Paper 1 should differentiate (forensic provenance test + knowledge-prior controls + non-Kaggle second benchmark).

### Gaps
- Could not read Kaggle description/discussions (host blocked), so the uploader's exact provenance wording and any "Data fields/Acknowledgements" text is second-hand.
- Could not open the 2026 Academia.edu paper, 2505.21201, or the Springer paper; none of their numbers are verified.
- Count of papers reporting 99%+: not obtainable from search; a systematic count (Google Scholar / Semantic Scholar query "crop recommendation" + dataset name, tally of reported accuracies) would have to be done by you and could itself be a contribution (a small "meta-audit" table).

---

## 2. Harder / more realistic public datasets and how to label suitability

### Takeaway
Real, downloadable data with location/time exist (CropNet for the US, ICRISAT VDSA meso/micro data, FAO GAEZ v4/v5 suitability rasters, EcoCrop ranges inside GAEZ), but none is a drop-in "soil+weather -> best crop" table for India. A credible second benchmark is most plausibly built from district APY (Manipur and, if possible, other states) + gridded covariates, with labels defined by observed crop dominance/yield-anomaly, evaluated with group (district/year) splits.

### Cited Findings
- CropNet (Lin et al., KDD 2024 ADS; arXiv 2406.06081): 2,291 US counties, 2017-2022; Sentinel-2 imagery, WRF-HRRR meteorology, USDA yield for corn, cotton, soybean, winter wheat; Python package and Hugging Face hosting; Hugging Face card metadata says cc-by-4.0 but README text says CC BY-NC 4.0 (inconsistency; check before use) — [arXiv 2406.06081v1](https://arxiv.org/abs/2406.06081v1); [GitHub fudong03/cropnet](https://github.com/fudong03/cropnet); [HF README](https://huggingface.co/datasets/CropNet/CropNet/blob/main/README.md)
- Follow-up OOD benchmark on CropNet: Chakravarty, "Out-of-Distribution Generalization in Climate-Aware Yield Prediction with Earth Observation Data" (arXiv 2510.07350; ICCV 2025 workshop), GNN-RNN and MMST-ViT, leave-one-cluster-out over seven USDA Farm Resource Regions and year-ahead tests; finds spatial-temporal alignment matters more than model complexity or data scale; a later TMLR (03/2026) version titled "A Systematic Evaluation of Out-of-Distribution Generalization in Crop Yield Prediction" is reported in the snippet — [arXiv 2510.07350](https://arxiv.org/abs/2510.07350?context=cs) (snippet; UNVERIFIED). CropNet is yield regression for US row crops, not Indian crop choice; use it as a protocol template (leave-region-out + year-ahead), not as a data source for Paper 1/2.
- FAO EcoCrop: standalone database reportedly discontinued ~2015 and integrated into GAEZ; descriptors include min/max temperature, annual precipitation, soil pH, light, Köppen zone, photoperiod, latitude, altitude; about 2,568 species — [FAO EcoCrop page](https://www.fao.org/geospatial/data-and-tools/data-portals/ecocrop/en); [FAO land-water EcoCrop](https://www.fao.org/land-water/resources/tools/databases/ecocrop/en). I could not confirm a bulk CSV export from the GAEZ ECOCROP page.
- GAEZ: crop suitability and potential yields for up to 280 crops/land utilization types, several input levels and climate scenarios; v5 suitability at 30 arc-seconds (about 1 km); v4 docs say downloads come as .zip with CSV summary tables (v5 registration requirement not confirmed) — [FAO GAEZ portal](https://www.fao.org/gaez); [FAO GAEZ v5 page](https://www.fao.org/land-water/events/gaez5/en/)
- ICRISAT VDSA: meso-level (district) database separate from micro data; poster states 536 districts un-apportioned and 305 apportioned; micro panel 2009-2015, 1,129 households, 30 villages, 9 states; a 2023 Zenodo record hosts a VDSA socioeconomic survey dataset (direct download, md5 checksums) and an ICRISAT Dataverse entry (DOI 10.21421/D2/HDEUKU) covers farm size and productivity; the main VDSA micro-data pages are login-gated per the ICRISAT site — [Zenodo 8224522](https://zenodo.org/record/8224522); [VDSA microdoc](https://vdsa.icrisat.org/vdsa-microdoc.aspx); [VDSA meso flyer](https://vdsa.icrisat.org/Include/document/Meso_flyer.pdf)
- Soil Health Card / data.gov.in: search returned nothing usable — see Gaps.

### Inferences
- Second-benchmark design that fits assets you already hold (my proposal, not from sources):
  1. Unit = (district, season/year). Features = district soil (your Manipur soil-by-district table; extend with SoilGrids if allowed), long-term climate normals plus season rainfall/temperature (CHIRPS/ERA5/NASA POWER style), no label-leaking variables.
  2. Label A: dominant crop by area share from APY (multi-class, naturally imbalanced). Label B: "suitable" if yield in the top tercile relative to district-crop trend, i.e., yield-anomaly-based suitability. Label C: GAEZ suitability class sampled at district centroid (model-derived, so state that it is a surrogate, and that EcoCrop-style ranges feed GAEZ, which makes "knowledge" and "label" partly circular; avoid evaluating an EcoCrop prior against GAEZ labels without saying so).
  3. Protocol: leave-district-out and leave-year-out splits, learning curves, covariate shift by region; this is where a knowledge prior has a chance to help.
- Expect small n (Manipur has 16 districts): frame it as a low-data stress test with repeated grouped CV and bootstrap CIs, not a leaderboard.
- Kaggle "Crop Production in India"-type tables (state/district/crop/area/production by year) are APY derivatives; they support yield/area labels but not soil/weather. (UNVERIFIED: not searched in this session.)

### Gaps
- Could not confirm: GAEZ v5 download needs no login; whether EcoCrop ranges can be exported as a table; ICRISAT VDSA meso-level download without login.
- No result on India Soil Health Card open data (data.gov.in / soilhealth.dac.gov.in); needs a targeted search.
- Kaggle "Crop Production in India"/"Indian Agriculture Crop Production" were not examined (host blocked).
- SoilGrids/WorldClim licensing and download details not researched here.

---

## 3. Knowledge-injection methods that beat data-only baselines; evidence under label scarcity/covariate shift; control design

### Takeaway
The general knowledge-guided ML literature expects gains mainly in low-data and OOD regimes, but the evidence surfaced here is from physics/environmental domains, not tabular crop classification, and even there the OOD benefit is not automatic. I found no published crop-recommendation study that tests knowledge priors against shuffled/random-knowledge controls, so that control design is itself defensible as the novel methodological contribution.

### Cited Findings
- Review-level claim: KGML integrates domain knowledge (physical laws, conservation principles, structural constraints) into data-driven models, with "anticipated" gains in OOD generalization and robustness in low-data regimes (an expectation, not a measured result) — [Karpatne slides / KGML overview](https://www.cmu.edu/astro-cosmology/research/simons-kaai-fellows/pdfs/karpatne.pdf); [Towards Physics-Guided Foundation Models (arXiv 2502.15013)](https://arxiv.org/pdf/2502.15013); [ML with Physics Knowledge for Prediction: A Survey (arXiv 2408.09840)](https://arxiv.org/pdf/2408.09840) (all snippet-level)
- Physics-informed constraints are said to regularize learning in small-data regimes, and a physics-guided RNN reportedly keeps accuracy with very few observations — [NSF PAR 10287165](https://par.nsf.gov/servlets/purl/10287165) (snippet)
- Counter-evidence: existing physics-informed methods can be fragile under OOD initial conditions (motivating MetaPhysiCa) — [MetaPhysiCa (arXiv 2303.03181)](https://arxiv.org/pdf/2303.03181)
- Ontology + decision tree + SWRL for crop recommendation reported 99.77% on an Indian crop recommendation dataset, framed as outperforming prior work (2025, EEI journal) — [A smart ontology based model to optimize crop decision support](https://www.beei.org/index.php/EEI/article/view/9446). This is exactly the kind of "knowledge helps at ceiling" claim your shuffled-control result argues against (snippet; whether shuffled controls were used is not stated; I assume not, UNVERIFIED).
- LLM-based crop work: a 2025 MDPI paper compared LLMs against classical ML/DL for crop recommendation and found a fine-tuned GPT-2 matched traditional models (snippet) — [MDPI Information 16/8/632](https://mdpi.com/2078-2489/16/8/632). Agronomy LLM benchmarks (AGREASON, AI AgriBench, AgriEval, SeedBench) are QA-style, not tabular recommendation — [SeedBench arXiv 2505.13220](https://arxiv.org/pdf/2505.13220v1); [Illinois Digital Ag on AI AgriBench](https://digitalag.illinois.edu/2026/01/28/building-trust-in-ai-agronomy-through-transparent-benchmarking/)
- The search did not surface tabular-specific monotonic-constraint or rule-feature papers; none are cited here.

### Inferences
- Why your null result is expected on the Kaggle table: if labels are generated by sampling inside per-crop ranges, then range-based features carry information that is already almost perfectly recoverable from the raw 7 features at n=100/class; a prior adds nothing at ceiling. A prior can only help where (i) labels are scarce, (ii) features are missing/noisy, or (iii) test distribution leaves the training support. The Kaggle table, being i.i.d. and in-range, defeats all three by construction.
- Experiments to run (design, my proposal, with controls) so that a positive or null result is interpretable:
  1. Learning curves n = 5, 10, 20, 50, 100 per class (>=20 repeats, paired seeds), RF/GBM/logreg/NB with and without knowledge features; report area under learning curve and n-to-reach-95%.
  2. Controls: (a) shuffled knowledge (permute crop-to-range assignment), (b) range-matched random knowledge (random intervals with same widths), (c) noisy-knowledge (jittered bounds at 10/25/50%), (d) uninformative extra features of equal dimension. Claim "knowledge helps" only if true > all controls with Holm-corrected paired tests.
  3. Stress regimes: feature dropout (remove rainfall or humidity at test time), additive noise, label noise (5-30%), covariate shift by training on low-rainfall classes/regions and testing on high, class-conditional range shifts (a "climate-change" shift of +2C/-15% rain).
  4. Report also a "knowledge-only" classifier (EcoCrop/FAO ranges as a rule-based likelihood) as a baseline and its agreement with labels; if it is far below ceiling, state that the table's labels are not range-faithful to FAO/ICAR ranges, which itself is an audit result.
- Evidence a prior would help is most plausible on the real-data benchmark (section 2) under leave-district-out with small n.

### Gaps
- No published tabular crop-recommendation result with shuffled-knowledge controls found (absence of evidence from limited search, not proof).
- No evidence found on monotonic-constraint GBMs for crop suitability, or on LLM-derived priors beating data-only baselines in this task.
- Could not read the ontology paper to check whether it used held-out or shuffled controls.

---

## 4. Calibration, selective prediction, robustness, and explanation/knowledge consistency

### Takeaway
Calibration/selective-prediction on crop recommendation exists only in a handful of snippets (the 2026 Academia.edu manuscript, an AIUB conformal item, an entropy-ensemble paper); explanation consistency studies for this table use SHAP/LIME descriptively and I found no Rashomon/multiplicity or agronomic-consistency test. These are open spaces but also crowded with weakly reviewed work.

### Cited Findings
- AIUB (ICCIT 2025) student publication "Enhancing Crop Recommendation with Conformal Prediction and Calibrated Confidence" uses the public Crop Recommendation Dataset; only dataset/classifiers visible, no results verified — [AIUB listing](https://aiub.edu/Files/student-research/Enhancing_Crop_Recommendation_with_Conformal_Prediction_and_Calibrated_Confidence.html) (UNVERIFIED)
- Entropy-based uncertainty quantification for crop recommendation using an ML ensemble (UTS; sustainable decision making) — [UTS OPUS PDF](https://opus.lib.uts.edu.au/bitstream/10453/195230/2/An%20approach%20for%20crop%20recommendation%20with%20uncertainty%20quantification%20based%20on%20machine%20learning%20for%20sustainable%20agricultural%20decision-making.pdf) (snippet)
- Conformal in agricultural vision: group-conditional conformal for crop/weed classification (ICCVW 2023) and a crop-disease preprint reporting in-distribution ECE low but uncalibrated field ECE 41.53%-70.68%, and pooled conformal coverage dropping to 50.00%-77.78% on minority rice with crop-conditional calibration restoring worst-crop coverage — [Melki et al. arXiv 2308.15094](https://arxiv.org/pdf/2308.15094); [Researchsquare rs-11847600](https://www.researchsquare.com/article/rs-11847600/v1) (snippet; the second is a preprint)
- Calibration under shift in remote-sensing crop classification: Prithvi study measures ECE and MC-dropout, notes confidence is the only quality signal in unlabeled regions — [arXiv 2610.08810](https://arxiv.org/pdf/2610.08810) (snippet; ID as returned by search)
- Explanation studies on crop recommenders: an arXiv paper reports SHAP and permutation importance pointing to soil pH, nitrogen and zinc; a Manipal study combines SHAP, LIME, PDP with RF and claims stable and justifiable predictions; AgroXAI (explainable crop recommendation for Agriculture 4.0) exists — [arXiv 2603.25070](https://arxiv.org/html/2603.25070v1); [Manipal study](https://researcher.manipal.edu/en/publications/a-study-on-application-of-model-agnostic-explainable-ai-technique/); [AgroXAI arXiv 2412.16196](https://arxiv.org/html/2412.16196v1) (all snippet-level)
- Smallholder SHAP yield study (Tanzania) lists plot area, crop choice, drought shock, input use as top predictors; it is yield, not recommendation — [NeurIPS 2026 listing](https://neurips.cc/virtual/2026/180632) (snippet)
- No fairness/farm-size audit of crop recommenders and no Rashomon/model-multiplicity study on this table were found.

### Inferences
- Concrete additions that would be new relative to what was found: (i) feature-importance consistency across the model class (RF, GBM, NB, MLP, logreg) with Kendall-tau/Jaccard of top-k, plus a test against an agronomic expectation (e.g., rainfall/humidity/temperature should rank above single nutrient levels for crop identity; sign checks via partial dependence); (ii) Rashomon-style multiplicity: count of near-optimal models (within 0.5 pt) disagreeing on test points, and whether disagreement concentrates on a handful of confusable crops; (iii) explanation stability under the shuffled-knowledge control (attributions should move to the injected features only if they are informative); (iv) selective-prediction risk-coverage curves and ECE under noise/shift, with class-conditional conformal coverage.
- A hazard: SHAP importances on a synthetic range-sampled table reflect the generator's range overlaps, not agronomy; say so, and do not claim "agronomically sensible" without an external reference (e.g., EcoCrop sensitivity).

### Gaps
- Could not open the AIUB, UTS, 2603.25070 and Manipal papers; reported conclusions are snippet-level.
- No literature found on Rashomon sets or knowledge-consistency for crop recommenders.

---

## 5. Novelty positioning (2023-2026) and journal framing

### Takeaway
Closest prior work: ontology/KG crop recommenders (many report 99%+ on the same table without controls), uncertainty/conformal items on the same table, and the 2026 provenance/calibration/robustness manuscript. What looks defensible as new: a controlled negative result (knowledge priors vs shuffled, range-matched and noisy controls, with learning curves and shift) plus a generator-forensics audit of the table, validated on a second, non-synthetic, group-split benchmark. This positioning is my inference from limited search coverage and should be re-checked with a systematic search before submission.

### Cited Findings
- KG/ontology crop recommenders: BiCropRec (Springer, ontology + KG, semantic similarity, diversity), C3PO (crop planning ontology + KG, Frontiers in AI 2023, used by Elzeard), OAK (2020; notes ontology knowledge is static and hard to generalise across regions), 2025 EEI ontology+decision tree+SWRL at 99.77% — [C3PO PMC10613657](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10613657/); [OAK arXiv 2011.11442](https://arxiv.org/pdf/2011.11442); [BiCropRec Springer chapter](https://link.springer.com/content/pdf/10.1007/978-981-19-5292-0_14.pdf); [EEI 9446](https://www.beei.org/index.php/EEI/article/view/9446) (snippet-level)
- Uncertainty/conformal on the same table: AIUB 2025 item and the 2026 Academia.edu manuscript above.
- Synthetic-data critique pattern: other Kaggle crop datasets already carry "synthetically generated" disclaimers; synthetic variants (CTGAN, SMOTE, VAE, CropGAN) circulate and some papers merge them with originals before evaluation (leakage risk) — see section 1 sources.
- Benchmark/protocol templates for OOD evaluation in agriculture: leave-region-out and year-ahead (arXiv 2510.07350, CropNet).
- Venue guidance (journals named in the brief): I did not retrieve author guidelines or policies for Computers and Electronics in Agriculture, Smart Agricultural Technology, Agricultural Systems or any reproducibility track; no sourced claims about their acceptance of negative/audit papers.

### Inferences
- Truly new, if confirmed by a fuller literature check: (1) a quantitative forensic test of "generated from per-class ranges" with a simulated-null comparison; (2) knowledge-prior evaluation with shuffled / range-matched / noisy-knowledge controls and learning curves down to n=5 per class; (3) cross-benchmark replication on non-synthetic district data under group splits; (4) a "ceiling diagnostic" recommending that tables with this signature be reported only with accuracy-at-ceiling caveats and shift/learning-curve results. Do NOT claim novelty for "dataset is synthetic" or "calibration on this table" (the 2026 manuscript and Kaggle disclaimers pre-empt it) or for "ontology helps" (many claims exist).
- Framing for a negative/audit paper: lead with the decision-relevant question ("Does agronomic knowledge help crop recommendation, and under what data conditions?"), pre-specify hypotheses and tests (Holm correction, effect sizes with CIs), report power (what effect size was detectable at 20 repeats), include a positive control (a setting where an informative prior must help, e.g., injected true generator ranges in a simulation at small n) to show the pipeline can detect benefits, and release code/data hashes.
- Likely reviewer concerns: (a) "only one saturated dataset" -> need the second benchmark; (b) "your prior was weak/poorly encoded" -> vary encoding (features, soft rules, monotone constraints, distillation, LLM prior) and strength, include oracle prior; (c) "negative result is dataset-specific" -> positive-control simulation showing when priors would help; (d) "controls not matched" -> range-width-matched random knowledge; (e) fairness/farm-size/regional claims unsupported by data -> don't make them; (f) repository claims of FAO/ICAR provenance -> cite exact table and versions; (g) overlap with the 2026 provenance/calibration paper -> add explicit comparison; (h) "no real-world validation" -> state as limitation and give the district-level real-data experiment.
- Sub-claim on journals: suitability of Smart Agricultural Technology / Computers and Electronics in Agriculture for audit papers is plausible (both publish ML-in-agriculture) but not verified; Agricultural Systems prefers systems-relevant evidence, so the district-level real-data section matters more there.

### Gaps
- No systematic search of 2023-2026 knowledge-graph crop recommenders, LLM crop advisory, or fairness/farm-size audits beyond the snippets above; the "no fairness audit found" statement is limited to one search.
- Journal scope/policies not retrieved; reviewer concerns above are inferred, not sourced.
- Hosts needing allowance for deeper verification in this session: www.kaggle.com, arxiv.org, link.springer.com, www.fao.org, huggingface.co, www.academia.edu.

---

## Priority follow-ups (for whoever continues)
1. Read in full: Academia.edu/AcademiaAI 10.20935/AcadAI8570 (closest threat), arXiv 2505.21201, Springer s44230-024-00081-3, EEI ontology paper, AIUB conformal paper.
2. Open the Kaggle dataset page and discussion to quote the exact provenance statement and license.
3. Confirm GAEZ v5 and EcoCrop bulk download without login; targeted search on Soil Health Card open data.
4. Systematic 99%+ meta-audit table (papers, dataset, split, reported accuracy) as a small contribution.
