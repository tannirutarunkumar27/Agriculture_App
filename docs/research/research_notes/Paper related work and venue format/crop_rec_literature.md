# Crop-recommendation ML literature for a paper auditing Kaggle benchmarks and testing injected agronomic knowledge (excluding Amrita Vishwa Vidyapeetham work)

Research date: 2026-12-01. Scope: six themes (Kaggle dataset use, dataset provenance, benchmark-practice critiques, knowledge/ontology/AEZ approaches, XAI and uncertainty, surveys).

IMPORTANT METHOD CAVEAT. Every WebFetch call failed (DNS not resolvable for link.springer.com, doi.org, arxiv.org, ceur-ws.org, opus.lib.uts.edu.au; these hosts would need to be allowed in the session's network settings). All details below therefore come from WebSearch result snippets and the search tool's summaries, not from reading publisher pages or PDFs. Labels used per reference: "snippet-confirmed" means the field appeared in a returned search result or indexer record (DOAJ, OpenAlex, PubMed, Crossref-style listing, repository record). "unconfirmed" means it did not appear and must be checked before citing. No DOI has been invented; where a DOI is marked "inferred" it follows a URL pattern, not a returned record.

## Q0. Verified reference set by theme (target 15-25 references)

### Takeaway
About 26 candidate references were found. The strongest, most fully confirmed ones are the XAI papers (Shams et al.; Akkem et al.; Bouni et al.; Turgut et al.; Shastri et al.; Prity et al.), the evaluation-practice papers (Stock et al.; Zhu et al.; Meyer and Pebesma; Wadoux et al.), the ECOCROP-versus-ML comparison (Moller et al.), and the GAEZ v4 documentation (Fischer et al.). Several of the most on-point recent items (a 2026 perturbation audit of the Kaggle dataset, a cross-regional OOD study, the 2025-2026 surveys) only have partial bibliographic data and are flagged.

### Cited Findings

#### Theme 1: studies using the Kaggle Crop Recommendation Dataset

1. Prity, F.S.; Hasan, M.M.; Saif, S.H.; Hossain, M.M.; Bhuiyan, S.H.; Islam, M.A.; Lavlu, M.T.H. "Enhancing Agricultural Productivity: A Machine Learning Approach to Crop Recommendations." Human-Centric Intelligent Systems 4(4), 497-510, Sept 2024. DOI 10.1007/s44230-024-00081-3. Compares 9 classifiers (LR, SVM, KNN, DT, RF, BG, AB, GB, ET) on Kaggle-sourced data. Status: snippet-confirmed (DOAJ and Springer link listings). Per-paper accuracy not confirmed. — [DOAJ](https://doaj.org/article/b6b9ea356cf04fa8965cdd2519de1ae6); [Springer](https://link.springer.com/10.1007/s44230-024-00081-3)
2. Shastri, S.; Kumar, S.; Mansotra, V.; Salgotra, R. "Advancing crop recommendation system with supervised machine learning and explainable artificial intelligence." Scientific Reports 15, article 25498, 2025 (online 2025-07-15). DOI 10.1038/s41598-025-07003-8. Uses the 22-class dataset, adds XAI. Exact title wording is taken from the search-result PDF title and the repository record; author list is from a Polish repository record (BaDAP) only, so confirm on the journal page. Accuracy: unconfirmed. — [Nature PDF](https://www.nature.com/articles/s41598-025-07003-8.pdf); [BaDAP record](https://badap.agh.edu.pl/publikacja/161994)
3. Alam, M.S.B.; Esichaikul, V.; Lameesa, A. "An approach for crop recommendation with uncertainty quantification based on machine learning for sustainable agricultural decision-making." Results in Engineering 26, 2025 (article number and DOI unconfirmed). Ensemble ML plus entropy-based uncertainty; abstract snippet cites 99.54% accuracy. Whether it uses the Kaggle set is not confirmed. — [UTS repository record](https://opus.lib.uts.edu.au/handle/10453/195230)
4. Anonymous-in-snippet, "Farmer's Assistant: A Machine Learning Based Application for Agricultural Solutions." arXiv 2204.11340, 2022. Authors unconfirmed; surfaced for the Kaggle dataset query. — [arXiv PDF](https://arxiv.org/pdf/2204.11340)
5. "Crop recommendation with machine learning: leveraging environmental and economic factors for optimal crop selection." arXiv 2505.21201 (2025 by ID). Authors and venue unconfirmed; surfaced in the "synthetic/saturated" query. — [arXiv](https://arxiv.org/abs/2505.21201)
6. Kumar et al. (first name unconfirmed), 2026 conference paper on Monte-Carlo-Dropout and NGBoost uncertainty-aware recommendation tested on the 2,200-sample, 22-crop Kaggle data. Title, venue, DOI unconfirmed (the search surfaced Atlantis Press pages; the specific record 126025672 may be this paper, not verified). — [Atlantis Press listing](https://www.atlantis-press.com/proceedings/computatia-26/126025672)

#### Theme 2: provenance, realism, saturation, synthetic nature

7. Ingle, A. "Crop Recommendation Dataset." Kaggle, version 1, c. Dec 2020, Apache 2.0 (version/date/licence from GitHub project READMEs quoted in search results, not from Kaggle itself). Kaggle page URL confirmed; description reported (via search summary, not read directly) as built by augmenting rainfall, climate and fertiliser datasets available for India. — [Kaggle](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset)
8. Unattributed 2026 preprint (ResearchGate), "Machine-learning crop classification under idealized temperature and rainfall perturbations." Authors, venue unconfirmed. Per snippet it audits the public dataset (2,200 records, 22 crops, 7 inputs), compares 8 classifiers in a leakage-controlled pipeline, applies +1.5 to +4 C and +/-10/20% rainfall perturbations, and notes the dataset documentation says only that it was built by augmenting rainfall, climate and fertiliser datasets for India. This is the closest "audit" paper found; treat as preprint. — [ResearchGate](https://www.researchgate.net/publication/417968879_MACHINE-LEARNING_CROP_CLASSIFICATION_UNDER_IDEALIZED_TEMPERATURE_AND_RAINFALL_PERTURBATIONS)
9. Derivative synthetic-expansion dataset "Crop recommendation dataset with SMOTE, VAE and CropGAN" (2,200 expanded to 5,000 samples). Authors/venue unconfirmed (hosted on a Maratto.africa research page; indexed as a Zenodo record in search summary). It lists its own limits: possible distributional deviations from synthetic data and limited cross-region generalisation. — [Maratto research page](https://www.maratto.africa/research/crop-recommendation-dataset-with-smote-vae-and-cropgan-40b89927d9)
10. arXiv 2603.25070 (2026 by ID; title, authors unconfirmed), a 33-crop, 33,000-sample study of cross-regional deployment using a feature-level out-of-distribution percentage (OOD%), with a tuned random forest, MLP and TabNet and agronomic-correspondence checks against external reference material. Reported finding: seasonal-constraint violations arise because training data lack seasonal constraints. — [arXiv PDF](https://arxiv.org/pdf/2603.25070.pdf)

#### Theme 3: critiques and audits of ML evaluation practice

11. Stock, A.; Gregr, E.J.; Chan, K.M.A. "Data leakage jeopardizes ecological applications of machine learning." Nature Ecology & Evolution 7, 1743-1745 (2023). DOI 10.1038/s41559-023-02162-1. Status: snippet-confirmed. Argues leakage is common and calls for discipline-specific model info sheets. — [DOI](https://doi.org/10.1038/s41559-023-02162-1)
12. Zhu, J.-J.; Yang, M.; Ren, Z.J. "Machine Learning in Environmental Research: Common Pitfalls and Best Practices." Environmental Science & Technology 57(46), 17671-17689 (2023). DOI 10.1021/acs.est.3c00026. Based on 148 highly cited papers; covers leakage, data splitting, evaluation, explainability. Status: snippet-confirmed (PubMed 37384597). — [PubMed](https://www.pubmed.gov/37384597/)
13. Meyer, H.; Pebesma, E. "Predicting into unknown space? Estimating the area of applicability of spatial prediction models." Methods in Ecology and Evolution 12(9), 1620-1633 (2021). DOI 10.1111/2041-210X.13650. Dissimilarity index and area of applicability. Status: snippet-confirmed. — [arXiv 2005.07939](https://arxiv.org/abs/2005.07939)
14. Wadoux, A.M.J.-C.; Heuvelink, G.B.M.; de Bruin, S.; Brus, D.J. "Spatial cross-validation is not the right way to evaluate map accuracy." Ecological Modelling 457, 109692 (2021). DOI unconfirmed. Counter-position: spatial CV is contested, so random-versus-spatial validation claims need care. Status: snippet-confirmed. — [WUR record](https://research.wur.nl/en/publications/spatial-cross-validation-is-not-the-right-way-to-evaluate-map-acc/)
15. "Common pitfalls in evaluating model performance and strategies for avoidance in agricultural studies" (agriculture-specific; names improper CV estimators, leakage during model selection, neglecting block effects). Authors, venue, year unconfirmed (hosted on the niche-lab group site). — [niche-lab page](https://niche-lab.github.io/research/model_pitfall)
16. Research Square preprint on leakage in agricultural object detection (temporal/spatial autocorrelation, near-duplicates). Title, authors unconfirmed; unreviewed preprint. — [Research Square rs-11368884](https://www.researchsquare.com/article/rs-11368884/v1)
17. Precision Agriculture paper (Springer s11119-024-10212-2) noting single-season, single-field yield studies use random splits and look good because of spatial autocorrelation. Title and authors unconfirmed. — [Springer](https://link.springer.com/10.1007/s11119-024-10212-2)

#### Theme 4: knowledge-based, ontology, AEZ and hybrid approaches

18. Fischer, G.; Nachtergaele, F.O.; van Velthuizen, H.T.; Chiozza, F.; et al. "Global Agro-ecological Zones v4 - Model documentation." FAO and IIASA, Rome/Laxenburg, 2021. DOI 10.4060/cb4744en. 51 crops, rain-fed and irrigated, two management levels. GAEZ v5 (2025) now supersedes v4. Full author list and exact title wording to be checked. — [IIASA PURE](https://pure.iiasa.ac.at/17175); [FAO GAEZ](https://www.fao.org/gaez/gaezv4/en)
19. Moller, A.B.; Mulder, V.L.; Heuvelink, G.B.M.; Jacobsen, N.M.; Greve, M.H. "Can We Use Machine Learning for Agricultural Land Suitability Assessment?" Agronomy 11(4), 703 (2021). DOI inferred as 10.3390/agronomy11040703 (not shown in results). Compared Maxent ML maps for 41 specialty crops with ECOCROP and found little agreement, concluding ML mainly captures socioeconomic suitability. Status: snippet-confirmed. — [MDPI](https://mdpi.com/2073-4395/11/4/703)
20. "A smart ontology based model to optimize crop decision support." Bulletin of Electrical Engineering and Informatics (BEEI), 2025 per search summary; authors, volume, pages unconfirmed. Ontology plus decision tree, SWRL rules, claims accuracy gains. — [BEEI](https://www.beei.org/index.php/EEI/article/view/9446)
21. "C3PO: a crop planning and production process ontology and knowledge graph." Authors, venue, year unconfirmed (PMC10613657). — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10613657/)
22. Wang et al. (first name unconfirmed). "Knowledge-guided machine learning for county-level corn yield prediction under drought." arXiv 2503.16328 (v3 title; v1 titled "...model with soil moisture..."). Knowledge-guided ML in agriculture (yield, not recommendation); venue unconfirmed. — [arXiv](https://arxiv.org/abs/2503.16328v3)

#### Theme 5: XAI and uncertainty / conformal

23. Shams, M.Y.; Gamel, S.A.; Talaat, F.M. "Enhancing crop recommendation systems with explainable artificial intelligence: a study on agricultural decision-making." Neural Computing and Applications 36(11), 5695-5714 (Apr 2024). DOI 10.1007/s00521-023-09391-2. LIME on a decision-tree recommender. Status: snippet-confirmed. — [Springer](https://link.springer.com/article/10.1007/s00521-023-09391-2)
24. Akkem, Y.; Biswas, S.K.; Varanasi, A. "Streamlit-based enhancing crop recommendation systems with advanced explainable artificial intelligence for smart farming." Neural Computing and Applications 36(32), 20011-20025 (2024). DOI 10.1007/s00521-024-10208-z. Status: snippet-confirmed (secondary mention in search summary). — [Springer DOI path](https://link.springer.com/article/10.1007/s00521-024-10208-z) (URL constructed from DOI, not returned)
25. "Analyzing and assessing explainable AI models for smart agriculture environments." Multimedia Tools and Applications 83, 37225-37246 (2024). DOI 10.1007/s11042-023-17978-z. SHAP and LIME on the 22-class problem. Corresponding author A. Cuzzocrea; full author list unconfirmed. — [Springer](https://link.springer.com/article/10.1007/s11042-023-17978-z)
26. Bouni, M.; Hssina, B.; Douzi, K.; Douzi, S. "Interpretable Machine Learning Techniques for an Advanced Crop Recommendation Model." Journal of Electrical and Computer Engineering, 2024. DOI 10.1155/2024/7405217. RF plus SHAP and LIME. Article number unconfirmed. Status: snippet-confirmed (DOAJ). — [DOAJ](https://doaj.org/article/d43cd7590d154f85bae18d5817854ef9)
27. Turgut, O.; Kok, I.; Ozdemir, S. "AgroXAI: Explainable AI-Driven Crop Recommendation System for Agriculture 4.0." Proc. 2024 IEEE International Conference on Big Data (BigData), Dec 2024. DOI 10.1109/BIGDATA62323.2024.10825771; arXiv 2412.16196. Pages unconfirmed. SHAP, LIME, ELI5, counterfactuals. Status: snippet-confirmed (OpenAlex, arXiv, university repository). — [arXiv](https://arxiv.org/abs/2412.16196v1)
28. Melki, P.; et al. "Group-Conditional Conformal Prediction via Quantile Regression Calibration for Crop and Weed Classification." ICCV 2023 Workshops (CVPPA). arXiv 2308.15094. Full author list, pages unconfirmed. — [arXiv](https://arxiv.org/abs/2308.15094v1)
29. Farag, Kierdorf, Roscher. "Inductive Conformal Prediction for Harvest-Readiness Classification of Cauliflower Plants" (subtitle truncated in result; unconfirmed). ICCV 2023 Workshops. Compares ICP with softmax and MC-dropout uncertainty. — [CVF open access](https://openaccess.thecvf.com/content/ICCV2023W/CVPPA/papers/Farag_Inductive_Conformal_Prediction_for_Harvest-Readiness_Classification_of_Cauliflower_Plants_A_ICCVW_2023_paper.pdf)
30. Melki, P.; Bombrun, L. "The Penalized Inverse Probability Measure for Conformal Classification." CVPR 2024 Workshops (SAIAD). arXiv 2406.08884. Author initial for first author and pages unconfirmed. — [arXiv](https://arxiv.org/html/2406.08884v1)

#### Theme 6: surveys and reviews (2020-2026)

31. "Crop recommendation in precision agriculture: a systematic literature review of methods, trends, and challenges." African Scientific Reports (ASR), 2026 per snippet; authors, volume, pages, DOI unconfirmed. Most directly on topic. — [ASR](https://asr.nsps.org.ng/index.php/asr/article/view/590)
32. PRISMA-based systematic review of ML and DL in crop production. Sustainability (MDPI) 17(5), 2281, 5 Mar 2025. Title and authors unconfirmed. — [MDPI](https://www.mdpi.com/2071-1050/17/5/2281/htm)
33. "A Systematic Literature Review of Crop Recommendation Systems for Agriculture 4.0." CEUR Workshop Proceedings Vol. 3992 (paper p09; year, authors unconfirmed). Bibliometric note: 114 publications in 2023 and 92 in 2024. — [CEUR p09](https://ceur-ws.org/Vol-3992/p09.pdf)
34. Preprints.org 202503.0376, review of crop and fertiliser recommendation systems (Mar 2025; title, authors unconfirmed; preprint). — [Preprints.org](https://www.preprints.org/manuscript/202503.0376)
35. "Information Fusion in Smart Agriculture: Machine Learning Applications and Future Research Directions." arXiv 2405.17465 (2024). Authors, venue unconfirmed. — [arXiv](https://arxiv.org/html/2405.17465v2)
36. "Ensemble Machine Learning Model for Crop Recommendation in Precision Agriculture: A Comprehensive Survey." 2026 conference submission (docx on a submission server); not a published journal article; status uncertain. — [submission file](https://submission-hk.aconf.org/hk/2026/05/paper_1197772_j4acw1drxwx2mrxh_v1.docx)

### Inferences
- A defensible core list of 15-25 can be assembled from items 2, 7, 8, 11-14, 18, 19, 23, 24, 25, 26, 27, 28-30 and 31-33 once unconfirmed fields are verified. The best-confirmed items for citation without further checking are 1, 11, 12, 13, 14, 19, 23, 24, 26, 27.
- Items 8 (2026 audit preprint) and 10 (OOD cross-regional study) are the nearest neighbours to the planned paper and should be read in full before positioning novelty.

### Gaps
- No full-text fetch worked, so no page numbers for several items, no DOIs for items 3, 14, 19 (inferred only), and no author lists for items 4, 5, 8, 9, 10, 15-17, 20-22, 25, 31-36.
- Computers and Electronics in Agriculture, Agricultural Systems and Smart Agricultural Technology surveys of crop recommendation were not surfaced; target-venue coverage is thin.

## Q1. What accuracy range is typically reported on the Kaggle dataset, and does any source explicitly note saturation or limits?

### Takeaway
Peer-reviewed and preprint studies on this 2,200-row, 22-class dataset typically report about 97-99.96%, with random forest or similar tree ensembles around 99%, and a few report perfect scores (1.00) after class balancing. Limits are noted only obliquely (overfitting concerns, undocumented provenance, single-model weak validation); no source found explicitly names the dataset "saturated".

### Cited Findings
- Dataset facts: 2,200 observations, 22 crops, 100 per crop, seven features (N, P, K, temperature, humidity, pH, rainfall); one GitHub project says no missing values or duplicates. — [Kaggle page](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset); [GitHub project description](https://github.com/Viraj5138/Smart-Agriculture-Crop-Recommendation)
- Reported figures from papers on this dataset (attributions to individual papers are not confirmed except where noted): random forest 99% with KNN 97% (one study); RF 99.31%; accuracy 99.3% and F1 99.01%; RF 98.9%. — [search result aggregation, individual papers: CEUR p05, atlantis-press 125995339, IRJET v12i12118, ajol.info NJT 274457](https://ceur-ws.org/Vol-3992/p05.pdf)
- Alam et al. report 99.54% for an ensemble with entropy uncertainty (abstract snippet). — [UTS record](https://opus.lib.uts.edu.au/handle/10453/195230)
- A 10-fold CV result of RF 99.96% and SVM 94.71% was reported with the authors raising overfitting concerns. Paper title/authors unconfirmed (surfaced as a Journal of the Nigerian Society of Physical Sciences article, id 3291). — [JNSPS](https://journal.nsps.org.ng/index.php/jnsps/article/download/3291/534/19325)
- A review (unidentified in the snippets) notes a study reporting 1.00 on accuracy, precision, recall and F1 after class balancing, and flags inconsistent provenance and documentation of the dataset across studies. — [EAI/EUDL PDF surfaced for the query](https://eudl.eu/pdf/10.4108/eai.19-12-2025.2362537) (attribution to this specific PDF not confirmed)
- A 2024 Springer-listed paper states most prior studies used single-model approaches with weak validation, harming generalisation and raising overfitting risk (the search surfaced s44230-024-00081-3 for that query, but attributing the sentence to it is not confirmed). — [Springer](https://link.springer.com/10.1007/s44230-024-00081-3)
- Non-peer-reviewed data point: a GitHub project reports Gaussian Naive Bayes at 99.5% test accuracy versus 14.5% top-1 for a hand-written ("AgriSense") rule model on the same data. — [GitHub](https://github.com/Umangparmar107/crop-recommendation-ml)
- A 2026 audit preprint (item 8 above) uses a leakage-controlled pipeline and finds classifiers respond to perturbations in similar rank order. — [ResearchGate](https://www.researchgate.net/publication/417968879_MACHINE-LEARNING_CROP_CLASSIFICATION_UNDER_IDEALIZED_TEMPERATURE_AND_RAINFALL_PERTURBATIONS)

### Inferences
- A paper stating a 97-99.96% typical range, with "ceiling" near 99-100%, is supported; the word "saturation" would be the present paper's own claim and should be framed that way.
- The 99.5% versus 14.5% contrast (GitHub only) is suggestive but not citable as literature.

### Gaps
- No peer-reviewed source explicitly states the benchmark is saturated or synthetic. Which paper reported which accuracy figure could not be matched from snippets.

## Q2. Provenance of the dataset and critiques of its realism

### Takeaway
The only provenance statement found is the Kaggle description (as relayed by search summaries): rainfall, climate and fertiliser datasets for India were augmented. Other papers attribute it variously to ICAR, the "Food and Agriculture Council of India" or generic Indian sources; no peer-reviewed critique of its realism was found beyond the 2026 audit preprint and derivative-dataset caveats.

### Cited Findings
- Kaggle description (relayed): built by augmenting rainfall, climate and fertiliser datasets for India; no source datasets, period, or rainfall accumulation window named. — [Kaggle](https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset)
- A GitHub project notes the publisher gives no complete source-level lineage or time interval, and that rainfall in mm has no documented accumulation period. — [GitHub](https://github.com/sadhvikgudiveka-crypto/Smart-Crop-Recommendation-System)
- Conflicting attributions: one paper says data were accumulated by the "Food and Agriculture Council of India"; a GitHub project says ICAR records; a Mendeley entry says rainfall, climate and nutrient data from Indian sources. — [Mendeley data](https://data.mendeley.com/datasets/vynxnppr7j); [GitHub (ICAR claim)](https://github.com/aakashr02/Crop-Recommendation)
- Derivative synthetic expansion to 5,000 samples via SMOTE, VAE and CropGAN, with caveats on distribution and generalisation. — [Maratto page](https://www.maratto.africa/research/crop-recommendation-dataset-with-smote-vae-and-cropgan-40b89927d9)
- Cross-regional OOD study (item 10) shows deployment shift problems and seasonal-constraint violations. — [arXiv 2603.25070](https://arxiv.org/pdf/2603.25070.pdf)

### Inferences
- Exactly-100-per-class balance, undocumented provenance and the word "augmenting" together are consistent with a synthetic or constructed dataset, but no source in the results states this outright. Describe as "documented only as augmented" and test empirically.

### Gaps
- The Kaggle page itself and the original source datasets were not read. No paper explicitly critiques the dataset as synthetic.

## Q3. Prior work testing injected crop-requirement knowledge against shuffled controls, or quantifying label-violation of requirement envelopes

### Takeaway
Not found. Searches for injected-knowledge versus shuffled-control designs and for crop-requirement-envelope violation rates returned nothing matching. Nearest neighbours: OOD%/constraint-violation analysis (item 10), ECOCROP versus ML disagreement (Moller et al.), knowledge-guided ML for yield (Wang et al.), and ontology-plus-DT papers claiming accuracy gains without (as far as snippets show) shuffled controls.

### Cited Findings
- Moller et al. found little agreement between ML-based suitability and ECOCROP across 41 crops, interpreted as ML capturing socioeconomic rather than ecological suitability. — [MDPI](https://mdpi.com/2073-4395/11/4/703); [Aarhus](https://dca.au.dk/en/current-news/news/show/artikel/machine-learning-creates-ways-to-better-assess-the-suitability-of-agricultural-land)
- Cross-regional crop recommendation study quantifies feature-level OOD% and notes seasonal-constraint violations. — [arXiv 2603.25070](https://arxiv.org/pdf/2603.25070.pdf)
- Ontology-plus-decision-tree model claims significantly improved accuracy; no shuffled-control design visible in the snippet. — [BEEI](https://www.beei.org/index.php/EEI/article/view/9446)
- Knowledge-guided ML (loss/architecture/pretraining routes) exists for corn yield, not crop suitability. — [arXiv 2503.16328](https://arxiv.org/html/2503.16328v3)
- The search did not find EcoCrop/FAO requirement tables used as an ML feature or prior in any crop-recommendation paper. — (negative result from searches on "ontology knowledge-based crop recommendation hybrid machine learning FAO EcoCrop" and "crop requirement ranges envelope violation rate...")

### Inferences
- The contribution (envelope violation rate of dataset labels plus shuffled-knowledge controls) appears novel within what search could reach, but the search tool is limited; claim "to our knowledge, not found" rather than "first".

### Gaps
- Google Scholar/Semantic Scholar not directly queried; absence is based on a handful of web searches.

## Q4. Best 2-3 general background surveys

### Takeaway
No high-impact journal survey of crop recommendation was surfaced. Best candidates, subject to verifying bibliographic fields: (a) the 2026 African Scientific Reports systematic literature review on crop recommendation in precision agriculture; (b) the 2025 Sustainability 17(5):2281 PRISMA review of ML/DL in crop production; (c) the CEUR Vol-3992 SLR of crop recommendation for Agriculture 4.0 (bibliometric 2020-2024 counts). For evaluation-methodology background, Zhu et al. (2023) and Stock et al. (2023) are the best confirmed.

### Cited Findings
- ASR SLR of ML/DL techniques for crop recommendation. — [ASR](https://asr.nsps.org.ng/index.php/asr/article/view/590)
- Sustainability 2025 PRISMA review of ML/DL in crop production. — [MDPI](https://www.mdpi.com/2071-1050/17/5/2281/htm)
- CEUR SLR with publication-count trend (114 in 2023, 92 in 2024). — [CEUR p09](https://ceur-ws.org/Vol-3992/p09.pdf)
- A hybrid/ensemble survey argues standalone models suffer from imbalance, overfitting and poor cross-regional generalisation (conference submission, not journal-published). — [submission file](https://submission-hk.aconf.org/hk/2026/05/paper_1197772_j4acw1drxwx2mrxh_v1.docx)

### Inferences
- Because the three candidate surveys sit in modest venues, pair them with Zhu et al. (ES&T) and Stock et al. (Nat. Ecol. Evol.) for methodological authority.

### Gaps
- No survey in Computers and Electronics in Agriculture, Agricultural Systems or Smart Agricultural Technology was found; recommend a manual Scopus/Scholar check. An older Ommane et al. (2022) review of recommender systems for crop selection was mentioned in a result but is outside the 2020-2026 requirement in practice and unverified.
