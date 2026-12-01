# Benchmark datasets, distribution shift and publication venues for crop recommendation research (as of 2026-12-01)

**Research-environment caveat (read first).** In this session only WebSearch worked. WebFetch failed for kaggle.com, ieee-dataport.org, arxiv.org and link.springer.com (hosts not in the session's allowed network domains). Every finding below therefore rests on search-result snippets and abstracts, not on full texts or the primary landing pages. Items I could not verify are marked **[UNVERIFIED]** and are repeated under Gaps. No impact factors were verified. APCs are given only where a search result showed one, with its provenance.

---

## 1. Is the Kaggle "Crop Recommendation Dataset" (Atharva Ingle) a valid research benchmark?

### Takeaway
The data is small (2,200 rows, 7 features), clean and balanced, and its provenance is only partly documented. Papers report 99%+ on it routinely, so a new 99.x% claim cannot discriminate between methods. I found no peer-reviewed paper that explicitly audits this dataset, and the evidence below is indirect. It is usable as a sanity-check or demo set, but not as the main benchmark of a research paper.

### Cited Findings
- Kaggle URL confirmed only second-hand: a Hugging Face README and a project write-up link to kaggle.com/datasets/atharvaingle/crop-recommendation-dataset. I could not open the Kaggle page itself, so the exact licence, column text and acknowledgements are **[UNVERIFIED]** — [HF README search hit](https://huggingface.co/spaces/Sadashiv/c/blob/main/crop-recommendation/README.md?code=true)
- A Kaggle listing of the same data under a different uploader ("Crop Prediction" by sanamps) states the data was built by augmenting datasets of rainfall, climate and fertilizer data available for India, with fields N, P, K, temperature, humidity, pH and rainfall. The specific underlying sources are not named — [Kaggle: Crop Prediction (sanamps)](https://www.kaggle.com/datasets/sanamps/crop-prediction)
- A figshare mirror repeats the "augmenting" sentence and adds an attribution to ICFA, India (Indian Chamber of Food and Agriculture) and an ICAR statement. That attribution appears on the mirror, not on the Kaggle page, as reported by the search tool — [figshare: Crop Recommendation dataset](https://figshare.com/articles/dataset/Crop_Recommendation_dataset/26308696)
- A GitHub project notes the crop-recommendation data cannot be joined to the separate India crop-yield dataset because they come from different geography/provenance — [Suryansh2301/crop-prediction](https://github.com/Suryansh2301/crop-prediction)
- Papers describe the data as 2,200 instances, 7 key features, relatively small, well balanced, with no missing values; reported accuracies include 99.9% for an ensemble and 99.09% for Random Forest (examples as summarised by search; individual papers not read in full) — [arXiv 2505.21201 (search hit)](https://arxiv.org/pdf/2505.21201); [Springer s44230-024-00081-3 (search hit)](https://link.springer.com/10.1007/s44230-024-00081-3)
- Several papers expand the Kaggle data with CTGAN synthetic rows (about 1,000 extra rows in one case) and evaluate on original plus combined data. A 2026 paper proposes "CropGAN" to generate balanced multi-crop data — [Mendeley: Smart Crop Recommendation (CTGAN)](https://data.mendeley.com/datasets/7j8cz7p7w9); [EAI paper 10.4108/eai.19-12-2025.2362537](https://eudl.eu/pdf/10.4108/eai.19-12-2025.2362537)
- One conference-style paper lists "small dataset" and "static dataset" among its limitations and reports low specificity (0.54) for one model — [EAI paper](https://eudl.eu/pdf/10.4108/eai.19-12-2025.2362537)
- Sam and D'Abreo argue most Indian crop-recommendation systems consider only environmental factors and regions and ignore economics (cost of cultivation, profitability) — [Mendeley: Hybrid Agro-Economic Framework](https://data.mendeley.com/datasets/nzcn4bktc5/1)
- Several derivative datasets on Mendeley/IEEE DataPort are copies or rebuilds of the Kaggle data, which creates provenance laundering (a "new" dataset that is the Kaggle set re-generated) — [Mendeley 7j8cz7p7w9](https://data.mendeley.com/datasets/7j8cz7p7w9)

### Inferences
- The same pattern (small, balanced, 100 rows per class, no missing values, features that are class-conditional ranges) implies the label is nearly a deterministic function of a few features. That would explain why simple models saturate. This is my inference, and no source I found states it.
- The claim "a single unpruned decision tree reaches about 99% in 5-fold CV" is **not supported by any source I retrieved**. It is easy to verify: run `DecisionTreeClassifier()` with `StratifiedKFold(5)` on the CSV. Do this and report the number in the paper rather than citing anything.
- Random k-fold on a dataset that was constructed by augmentation can leak near-duplicates across folds. Check for near-duplicate rows and report a duplicate audit. Not verified in any source.
- "How many papers report ~99%" cannot be answered with a count from what I found. The recommended approach is a small systematic count (Google Scholar/Scopus query "crop recommendation" + Kaggle dataset, extract reported accuracy), which would itself be a publishable meta-analysis table.
- Because the data is labelled by suitability ranges, accuracy measures "recovering the generator's rules", not agronomic recommendation quality.

### Gaps
- No explicit published critique of this dataset's validity was found with WebSearch alone. A targeted Google Scholar search for "crop recommendation" "Kaggle" "synthetic" "data leakage" may find one.
- Kaggle page text (licence, "Acknowledgements", discussion threads on provenance) could not be retrieved.
- The decision-tree ~99% result, duplicate rate, and the count of papers reporting ≥99% are unverified and need local computation or a literature census.

---

## 2. Better public datasets and how to use them

### Takeaway
Nothing public provides ground-truth "optimal crop for this field" labels. Real alternatives fall into three types: (a) crop-type labels with remote-sensing/climate features (CropHarvest, EuroCrops, SustainBench), (b) yield or area outcomes from which suitability can be derived (CropNet, ICRISAT district database), and (c) simulated recommendation datasets (AgriField-Manipur), which carry the same synthetic-label weakness as the Kaggle set. For a recommendation claim, yield-conditional or observed-adoption labels are the more defensible target.

### Cited Findings
**Simulated / recommendation-specific**
- AgriField-Manipur v2025.1 (IEEE DataPort, DOI 10.21227/kbpa-7d35): described as a synthetic-leaning "hybrid" dataset whose values are generated and grounded in references (IMD, NASA POWER, ICAR-NEH, FAO). It has daily temperature, humidity, soil moisture, soil pH and rainfall plus district-level crop suitability, with reproducible generator code. The "52 crops" and "constraint-based" details in the task brief were **not confirmed** by the snippet I saw — [IEEE DataPort listing](https://ieee-dataport.org/documents/agrifield-manipur-hybrid-smart-farming-dataset-valley-agriculture-v20251). Licence and size **[UNVERIFIED]**; AI-feature access on the page is limited to institutional subscribers.
- Small field-collected alternative: Zotlang (Champhai, Mizoram), 89 samples, soil nutrients, moisture, temperature, humidity, farming method, rice/maize labels, collected Sept–Nov 2024 — [IEEE DataPort](https://ieee-dataport.org/documents/ai-driven-crop-recommendation-dataset-advancing-precision-farming-zotlang-champhai)

**Crop-type classification with remote sensing**
- CropHarvest (Tseng et al., NeurIPS 2021 Datasets & Benchmarks): 90,480 datapoints from 21 constituent datasets; about 34% have multiclass crop labels, the rest binary crop/non-crop; about 73% paired with Sentinel-2, Sentinel-1, SRTM and ERA5 monthly time series; hosted on Zenodo, CC BY-SA 4.0; pip package with benchmark tasks — [NeurIPS page](https://neurips.cc/virtual/2021/29874); [PyPI cropharvest](https://pypi.org/project/cropharvest/0.5.0/)
- EuroCrops: parcel polygons with harmonised crop names (HCAT taxonomy) from 16 EU countries in the 2021 version. v2.0 (ESSD 2026, vol. 18, p. 4075) offers multi-annual harmonised parcel-level data from 18 paying agencies covering at least three years, CC BY 4.0, DOI 10.2905/b9fb9e67-78a9-4327-9d59-39a928d812d3. The licence of the original release was not confirmed — [ESSD 2026](https://essd.copernicus.org/articles/18/4075/2026/essd-18-4075-2026.html); [EuroCrops 2021 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2106.08151)
- SustainBench (NeurIPS 2021): 15 tasks across 7 SDGs. Crop-type tasks: Ghana/South Sudan (Sentinel-1/2 and PlanetScope time series, 64×64 segmentation labels, 4,439 and 837 fields) and Kenya (5,746 fields, 2017). Reported baseline macro F1 57.3 (Ghana), 69.7 (South Sudan) — [SustainBench arXiv](https://arxiv.org/pdf/2111.04724); [leaderboard](https://sustainlab-group.github.io/sustainbench/leaderboard)

**Yield and district-level data**
- CropNet (Lin et al. 2024): county-level US yield for corn, cotton, soybean and winter wheat, 2017–2022, about 2,291 counties, combining Sentinel-2, WRF-HRRR weather and USDA statistics; CC BY 4.0 on Hugging Face; `cropnet` pip package — [arXiv 2406.06081](https://arxiv.org/html/2406.06081v1); [HF README](https://huggingface.co/datasets/CropNet/CropNet/blob/main/README.md)
- ICRISAT District Level Database: described as free and open, covering 571 districts in 20 states, apportioned to 1966 district boundaries, downloadable from a web dashboard. A specific licence statement was not found — [Cornell TCI page](https://tci.cornell.edu/?p=796)
- ICRISAT VDSA/Village Dynamics Knowledge Bank: household panel data since 1975 from six villages (Andhra Pradesh, Maharashtra) plus 42 villages in India and Bangladesh; deposited on ICRISAT Dataverse and Zenodo; licence not stated in the record seen — [Zenodo record 8224522](https://zenodo.org/record/8224522); [VDSA microdoc](https://vdsa.icrisat.org/vdsa-microdoc.aspx)
- CGIAR GARDIAN: discovery portal across about 30 CGIAR and partner repositories; 2020 report cites about 27,000 datasets, mostly open. The CGIAR Big Data Platform closed in December 2021 and current (2026) status was not found — [GARDIAN overview](https://bigdata.cgiar.org/resources/gardian/)
- Another Kaggle dataset joins ICRISAT crop yield with IMD weather for India (not verified in detail) — [Kaggle zoya77](https://www.kaggle.com/datasets/zoya77/indian-historical-crop-yield-and-weather-data)

### Inferences
- Suggested use for a recommendation study: build a district- or county-level "suitability" target from observed yield or area share (ICRISAT DLD or CropNet), join climate covariates (ERA5-Land, CHIRPS, NASA POWER) and soil covariates (SoilGrids, Soil Health Card), and evaluate with leave-region-out and leave-year-out splits. This uses observed outcomes, not generator-defined labels.
- CropHarvest and EuroCrops are crop-type classification, not recommendation: the label is what was grown, which reflects farmer choice and economics as well as suitability. Use them for transfer/shift experiments, with the caveat stated.
- AgriField-Manipur should be used as a controlled simulator (known ground truth lets you measure recovery of constraints), not as evidence of real-world performance.

### Gaps (not searched or not verified in this session)
- **[UNVERIFIED, not searched]** Licence, size and access details for: India Soil Health Card open data, data.gov.in agriculture datasets, Agmarknet prices, FAOSTAT, GAEZ, EcoCrop, SoilGrids, NASA POWER, ERA5-Land, CHIRPS, BigEarthNet, PASTIS, USDA Cropland Data Layer, India cropland maps, SIFT yield dataset, UCI/Zenodo field-trial datasets. I know these exist from background knowledge but have no retrieved citation, so the report writer should not state licences for them without checking.
- EuroCrops original-release licence, ICRISAT licence terms and AgriField-Manipur size/licence/52-crop claim.

---

## 3. Credible evaluation protocol

### Takeaway
Random k-fold is not enough for crop recommendation. Reviewers will expect spatial block (leave-region-out) and temporal (leave-year-out) splits, corrected significance tests, calibration and top-k metrics, and missing-data tests that simulate MCAR/MAR/MNAR rather than zeroing a feature.

### Cited Findings
- Spatial blocking: Roberts et al. (2017, Ecography) argue that random CV is over-optimistic for spatially structured data and propose blocking. They caution blocking can induce extrapolation and overstate error — [Roberts et al. 2017 PDF](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf)
- Meyer and Pebesma introduce the "area of applicability" (AOA): error inside the AOA is comparable to CV error; CV error should not be assumed outside it. Wadoux et al. (2021) and Meyer & Pebesma (2022) debate whether spatial CV is overly pessimistic; the test design should match the intended prediction task — [Predicting into unknown space? (ar5iv)](https://ar5iv.labs.arxiv.org/html/2005.07939)
- Leave-one-cluster-out across seven USDA Farm Resource Regions plus year-ahead prediction is a concrete template. In that study OOD gaps exceed 50% in some regions and some models give negative R² — [Chakravarty, arXiv 2510.07350](https://arxiv.org/html/2510.07350v1)
- Time-based splits change method rankings versus random splits in tabular benchmarks (TabReD) — [TabReD arXiv 2406.19380](https://arxiv.org/html/2406.19380v4)
- Statistical testing: the Nadeau and Bengio corrected resampled t-test (Machine Learning 52, 2003; NIPS 1999 version) fixes the underestimated variance of repeated random-subsampling t-tests. Implementations: R `correctR`, `mlr3inferr` — [NIPS 1999 paper](https://papers.nips.cc/paper/1661-inference-for-the-generalization-error); [correctR vignette](https://search.r-project.org/CRAN/packages/correctR/vignettes/correctR.html)
- Missing-data benchmarks report results over MCAR, MAR and MNAR at 10–70% missingness and include downstream task performance, not only imputation error. IMAGIC-500 notes most benchmarks use only MCAR/MAR. MissBench lists MCAR, column-wise MAR and MNAR variants (self-masking, censoring, polarisation) — [IMAGIC-500](https://arxiv.org/html/2506.08844v1); [TabImpute/MissBench](https://arxiv.org/html/2510.02625v4)

### Inferences (recommended protocol; method choices are mine, not from the cited sources unless stated)
- **Splits:** (1) random stratified 5x2 as the legacy comparison only; (2) leave-region-out (district or agro-climatic zone as group; GroupKFold); (3) leave-year-out/forward-chaining; (4) combined region+year hold-out. Report the gap between (1) and (2)-(4) as a headline number.
- **Covariate shift:** report a domain classifier AUC between train and test folds; report per-fold AOA coverage (Meyer & Pebesma) and mark test points outside it.
- **Label noise:** inject symmetric and class-dependent label noise at 5/10/20% and report degradation curves.
- **Calibration and ranking:** ECE with adaptive bins, Brier score, NLL; top-1/top-3/top-5, set-valued (conformal) prediction with coverage and mean set size; agronomic-feasibility rate (share of recommended crops inside EcoCrop/FAO ranges, if those ranges are retrieved and cited).
- **Statistics:** paired bootstrap over test units (block bootstrap over regions for spatial splits), McNemar for paired single-split classifiers, repeated CV with Nadeau–Bengio correction, Holm correction across many comparisons; report effect sizes and CIs, not only p-values.
- **Missing data:** simulate MCAR, MAR (missingness depends on observed features, e.g. rainfall missing more often in high-humidity rows) and MNAR (value-dependent missingness) at several rates, fit the imputer on training folds only, and report both downstream accuracy and imputation error. Zeroing a feature at test time is a poor test because zero is an in-range or out-of-range value that carries its own information (pH 0, N 0 are impossible or extreme values), it confounds missingness with a specific value shift, and it does not test any missingness mechanism. This reasoning is mine; I found no source that states it.
- **Compute/latency:** report training time, CPU/GPU, inference latency per sample at batch 1, model size, and memory, because the deployment target (a farmer-facing app) is resource-constrained.
- **Leakage hygiene:** de-duplicate before splitting, apply scalers/imputers/oversamplers inside the CV pipeline, and tune on inner folds only.

### Gaps
- No agriculture-specific paper that states "zeroing is a poor missing-data test" was found.
- Conformal-prediction and agronomic-feasibility metric references were not searched.
- Group-aware bootstrap/test references (beyond Nadeau-Bengio) were not retrieved.

---

## 4. Distribution shift in agriculture, and tabular DL vs GBDT

### Takeaway
Agricultural yield models degrade sharply under spatial and temporal shift, and the spatial-temporal alignment of train and test matters more than model size. In tabular data, GBDTs remain very competitive and the choice often matters less than tuning, so an XGBoost + FT-Transformer hybrid has to be justified empirically under shift, not assumed to help.

### Cited Findings
- TableShift (Gardner, Popović, Schmidt, NeurIPS 2023 D&B): 15 binary classification tasks with real shifts across finance, education, public policy, healthcare and civic participation. ID and OOD accuracy are linearly related; domain-robustness methods can reduce shift gaps at the cost of ID accuracy — [TableShift arXiv](https://arxiv.org/abs/2312.07577); [GitHub](https://github.com/mlfoundations/tableshift)
- Grinsztajn, Oyallon, Varoquaux (NeurIPS 2022 D&B): tree-based models stay state-of-the-art on medium-sized (about 10K samples) tabular data across 45 datasets, partly because they are robust to uninformative features and learn irregular functions better — [arXiv 2207.08815](https://arxiv.org/abs/2207.08815)
- Shwartz-Ziv and Armon (arXiv 2106.03253; ICML 2021 AutoML workshop listing; Information Fusion publication **[UNVERIFIED]**): XGBoost outperformed recent deep models on the datasets from those papers, needs much less tuning, and an ensemble of deep models plus XGBoost beats XGBoost alone — [arXiv 2106.03253](https://arxiv.org/abs/2106.03253)
- McElfresh et al. (NeurIPS 2023 D&B): 19 algorithms, 176 datasets; the NN vs GBDT debate is overemphasised, as either the gap is negligible or light GBDT tuning matters more than family choice; NNs relatively better on small datasets, GBDTs on irregular ones — [arXiv 2305.02997](https://arxiv.org/abs/2305.02997)
- FT-Transformer (Gorishniy et al., NeurIPS 2021) is the best performer on most of their tasks but costs more hardware and time than simple models — [Revisiting Deep Learning Models for Tabular Data](https://ar5iv.labs.arxiv.org/html/2106.11959)
- TabReD: time-split evaluation changes method rankings relative to random splits. Cai and Ye: deep tabular models, and especially retrieval-based ones, degrade under temporal shift, failing to capture periodic and trend information — [TabReD](https://arxiv.org/html/2406.19380v4); [Cai & Ye, arXiv 2502.20260](https://arxiv.org/html/2502.20260v2)
- Agricultural OOD evidence: Chakravarty (arXiv 2510.07350) on CropNet with leave-region-out and year-ahead splits finds substantial cross-region variability, OOD gaps above 50% in structurally distinct zones (Prairie Gateway), and concludes alignment matters more than model complexity or data scale — [arXiv 2510.07350](https://arxiv.org/html/2510.07350v1)
- Baatz (arXiv 2512.15140), Germany NUTS-3: feature importance should not be trusted unless the model is shown to generalise to unseen time and space — [arXiv 2512.15140](https://arxiv.org/abs/2512.15140v1)
- Sun et al. (arXiv 2603.07305, 2026): retrieval-augmented county-level yield model for cross-region generalisation — [arXiv 2603.07305](https://arxiv.org/pdf/2603.07305)
- A foundation-model drift study found large drift scores do not reliably imply large errors — [MDPI Remote Sensing 18(14) 2416](https://www.mdpi.com/2072-4292/18/14/2416)
- WILDS includes GlobalWheat-WILDS (wheat-head detection, added in v1.2) and PovertyMap; WILDS 2.0 adds unlabeled target data, with crop detection across farms as the motivating example. There is no crop-recommendation task in WILDS — [WILDS paper](https://arxiv.org/abs/2012.07421); [WILDS updates](https://wilds.stanford.edu/updates)

### Inferences
- On a 2,200-row, 7-feature, near-separable dataset, an FT-Transformer is unlikely to beat tuned GBDT and costs more compute. The honest framing for a hybrid is: (i) show the hybrid under spatial/temporal shift where GBDTs may extrapolate poorly, (ii) report ablations against tuned XGBoost/CatBoost/LightGBM and a simple stacked ensemble, (iii) report compute.
- Shwartz-Ziv & Armon's finding that deep+XGBoost ensembles beat XGBoost alone is the best published support for a hybrid, but it was shown in-distribution; its behaviour under shift is untested here.
- Trees cannot extrapolate beyond the training range of a covariate, which is relevant for climate-shift scenarios (warmer or wetter than in training). This is general knowledge, not from a retrieved source.

### Gaps
- Domain-generalisation/adaptation methods (IRM, DANN, GroupDRO) applied specifically to agricultural tabular data: not searched, nothing found.
- TableShift's own agriculture relevance: it has no agriculture tasks in the results I saw.

---

## 5. Publication venues

### Takeaway
Elsevier applied-agriculture journals and IEEE Access are the common homes for crop-recommendation papers, and they are the venues that publish 99% Kaggle results. A paper with a rigorous shift protocol has a better case at methodologically oriented venues (Climate Change AI workshops, an applied-data-science track, Ecological Informatics, Agricultural Systems). Impact factors were not verified for any venue.

### Cited Findings
| Venue | Scope / evidence found | APC / OA (as found) | Review time / bar |
|---|---|---|---|
| Smart Agricultural Technology (Elsevier) | Practical smart systems for agricultural planning and production; companion journal "Agricultural computer and electronic systems" receives off-the-shelf-tool papers | Gold OA, APC $1,800 USD per Elsevier page and DOAJ (waiver policy); OA since 2021 | Elsevier page: 63-day review time, 67 days submission to acceptance (third-hand snippet) — [DOAJ](https://doaj.org/toc/2772-3755); [Elsevier shop page](https://shop.elsevier.com/journals/smart-agricultural-technology/2772-3755) |
| Computers and Electronics in Agriculture (Elsevier) | Computing and electronics in agriculture | Hybrid. A 2021 CIRAD listing gave optional OA cost of $3,760; stale. Current APC **[UNVERIFIED]**. Impact factor reported only by aggregators as "5–10", CiteScore 11.8 — **[UNVERIFIED]** | An aggregator says 47% of papers take 4–6 months from submission to publication — [CIRAD listing](https://ou-publier.cirad.fr/en/node/3342); [Editage](https://www.editage.com/research-solutions/journal/computers-and-electronics-in-agriculture/6996) |
| Ecological Informatics | Ecological/environmental informatics | DOAJ lists APC up to 2,200 USD, waiver policy — [DOAJ](https://doaj.org/toc/1878-0512) | Not found |
| Frontiers in Plant Science | Plant science; includes AI/phenotyping sections | DOAJ lists up to 3,150 CHF; aggregator gives USD 2,950 (conflict, probably date/currency) — [DOAJ](https://doaj.org/toc/1664-462X); [researcher.life](https://researcher.life/amp/journal/frontiers-in-plant-science/4247) | Not found |
| Climate Change AI workshop at NeurIPS 2025 (held 7 Dec 2025, San Diego) | Papers, Proposals, Tutorials tracks; papers must be relevant to climate and involve ML; deadline was 20 Aug 2025 AoE | Workshop | Hybrid format — [CCAI NeurIPS 2025](https://climatechange.ai/events/neurips2025) |
| Climate Change AI workshop at NeurIPS 2026 | 11 Dec 2026, Sydney; theme "Fostering Ground-Up Innovation in AI and Climate"; resubmission of previously accepted CCAI work requires substantive change. Its deadline has almost certainly passed (today is 2026-12-01) | Workshop | — [CCAI NeurIPS 2026](https://www.climatechange.ai/events/neurips2026) |
| Climate Change AI workshop at ICLR 2025 | Short papers (4 pages) and proposals (3 pages); must show a pathway to climate impact | Workshop | — [CCAI ICLR 2025](https://climatechange.ai/events/iclr2025) |
| Environmental Data Science (Cambridge) | Linked call "Tackling Climate Change with Machine Learning" collection, Jan 2024 to Oct 2025 | **[UNVERIFIED]** | — [Cambridge call](https://www.cambridge.org/core/journals/environmental-data-science/announcements/call-for-papers/call-for-papers-tackling-climate-change-with-machine-learning) |
| NeurIPS Datasets & Benchmarks track | Venue of CropHarvest, SustainBench, TableShift, Grinsztajn, McElfresh (precedent for a benchmark-paper target) | — | — see sources in sections 2 and 4 |
| ESSD (Copernicus) | Venue of EuroCrops v2.0, a precedent for a data-description paper | Open access (CC BY on the article) | — [ESSD article](https://essd.copernicus.org/articles/18/4075/2026/essd-18-4075-2026.html) |

### Inferences
- For a benchmark-and-protocol paper, the NeurIPS D&B track, ESSD or Scientific Data-style data-descriptor venues have the strongest precedent, but the bar is high (releasing a new real dataset or a clearly justified benchmark with baselines).
- A short protocol/negative-result paper fits a Climate Change AI workshop in the next cycle (the 2027 call would likely appear in mid-2027; not verified).

### Gaps
- **[UNVERIFIED, not searched]** Scope, impact factor, APC and review time for: Agricultural Systems, Expert Systems with Applications, Information Fusion, Knowledge-Based Systems, IEEE Access, IEEE Transactions on AgriFood Electronics (TAFE), KDD AI4Ag/Applied Data Science track, ICML workshops, AAAI AI for Social Impact, COMPASS, ACM SIGCAS, IJCAI AI4Good, IEEE BigData, ICLR Tiny Papers (note: Tiny Papers was an ICLR 2023–2024 track and I did not confirm that it still exists in 2026).
- No venue's impact factor was verified. Use the Clarivate JCR directly.
- The search found no KDD agriculture workshop page and no ICML 2025 workshop call.

---

## 6. Open gaps and separable paper ideas

### Takeaway
The gap is not another high-accuracy classifier but credible evaluation: nobody (in what I found) has quantified how much the Kaggle benchmark overstates performance versus spatial/temporal splits of real data. Three separable papers follow, each with a different venue tier.

### Cited Findings (supporting the gap)
- Agricultural yield studies already show large OOD degradation under leave-region-out splits (>50% gaps) — [arXiv 2510.07350](https://arxiv.org/html/2510.07350v1)
- Time-based splits reorder tabular method rankings — [TabReD](https://arxiv.org/html/2406.19380v4)
- Existing missing-data benchmarks are mostly MCAR/MAR-only and synthetic — [IMAGIC-500](https://arxiv.org/html/2506.08844v1)
- Crop-recommendation systems for India mostly ignore economics — [Mendeley hybrid agro-economic dataset](https://data.mendeley.com/datasets/nzcn4bktc5/1)

### Inferences (paper ideas; all designs are proposals)
1. **Benchmark and evaluation-protocol paper ("How much does the Kaggle crop-recommendation benchmark overstate?").** Design: (a) literature census of reported accuracies; (b) audit of the Kaggle data (duplicates, per-feature class separability, decision-tree depth needed); (c) compare random CV against a simulator with known constraints (AgriField-Manipur) and against real yield-derived labels (ICRISAT DLD joined to ERA5/CHIRPS/SoilGrids) under leave-district-out and leave-year-out splits; (d) release code and the protocol checklist. Targets: Climate Change AI workshop / NeurIPS D&B (stretch), Smart Agricultural Technology or Computers and Electronics in Agriculture (safer).
2. **Tabular DL vs GBDT under geographic and temporal shift for crop recommendation.** Design: XGBoost/LightGBM/CatBoost, FT-Transformer, an XGBoost+FT-Transformer hybrid (stacking and embedding fusion), TabPFN-style or MLP baselines; district/zone-held-out and year-held-out splits on real yield-derived data; tuned fairly with equal budgets; ID vs OOD plot à la TableShift; report calibration, top-k and compute; test domain-robustness methods. Hypothesis to test, not assume: hybrid helps under shift. Targets: Information Fusion/Knowledge-Based Systems/Expert Systems with Applications for the hybrid framing (venue scope **[UNVERIFIED]**), or a workshop paper if the result is negative.
3. **Missing-data robustness and calibrated/set-valued recommendation.** Design: MCAR/MAR/MNAR simulation at several rates for realistic farm-side missingness (for example, no lab soil test, so N/P/K missing together), compare imputation, native-missing GBDT handling, and mask-aware transformers; conformal sets with coverage under shift; agronomic feasibility check. Targets: Agricultural Systems or Ecological Informatics (scope **[UNVERIFIED]**), or an applied-data-science track.

### Gaps
- No search for an existing paper that already does idea 1 was exhaustive; one Scholar check for "crop recommendation" + "spatial cross-validation" is needed before claiming novelty.
- Real, openly licensed, farmer-level recommendation ground truth (what was recommended and what yield resulted) was not found.
- Access to Kaggle, IEEE DataPort, arXiv and Springer should be allowed in the session network settings to verify items marked **[UNVERIFIED]** above.
