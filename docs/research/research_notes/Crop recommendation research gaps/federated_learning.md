# Federated Learning and Privacy-Preserving Learning for Crop Recommendation and Precision Agriculture (state of the art, 2022-2026)

Method and reliability note (read first). Searches were run on 2026-12-01. WebFetch was blocked for arxiv.org, sciencedirect.com, mdpi.com, ieeexplore.ieee.org and pmc.ncbi.nlm.nih.gov in this session (host not in the allowed network list), so I could NOT open any full text. Every finding below comes from search-result summaries and metadata of the cited URL. Numbers are the authors' own claims as reported in those summaries and have not been checked against the papers. Author lists, exact venues and full experimental details are marked "not verified" wherever I did not see them. Zenodo records and ResearchGate pages are preprint or repository entries, not peer-reviewed venues, and are flagged as low-reliability. Several arXiv IDs are in the 2509-2611 range (2025-2026); I saw them only in search listings.

## 1. Which published works apply FL to crop recommendation, yield prediction, disease detection or soil analysis?

### Takeaway
The literature is real but thin and weakly evaluated. Crop recommendation specifically has only a handful of FL papers (mostly FedAvg on the 2,200-row, 22-crop Kaggle dataset, split into a few simulated farms). Yield, disease and soil-spectroscopy FL papers are more numerous and somewhat more rigorous, with the best-evidenced items being FedPruning for yield (Expert Systems with Applications, 2023) and FL for soil spectroscopy (Geoderma-family, 2025). No paper found combines personalized or clustered FL with real agro-climatic-zone clients for crop recommendation.

### Cited Findings

Crop recommendation
- "Towards Precision Agriculture Using Federated Learning-Driven Crop Recommendation System" (IEEE Xplore, document 10827163): FL crop recommendation with a CNN-LSTM and privacy-preserving collaborative training; reports 98.77% accuracy and a 3.13% improvement over its comparison methods. Authors, exact venue, dataset and FL algorithm not verified from the summary — [IEEE Xplore](https://ieeexplore.ieee.org/document/10827163/)
- Mwawado, Zennaro et al., "Optimizing Soil-Based Crop Recommendations with Federated Learning on Raspberry Pi Edge Computing Nodes", published 2 Sep 2024 at IEEE IoTSMS (DOI 10.1109/IOTSMS62296.2024.10710260); reports 92% test accuracy; full author list and abstract not verified — [IEEE Xplore](https://ieeexplore.ieee.org/document/10710260/); [OpenAlex record](https://api.openalex.org/works/doi:10.1109%2FIOTSMS62296.2024.10710260); [search summary of accuracy](https://thehive.icipe.org/rsif-all-scholars-publications/495/)
- A Devpost write-up ("fieldedge fl") that appears to describe the same setup (it could not be confirmed to be the same work): three Raspberry Pi 4 clients and one laptop server, a public 2,200-record, 22-crop soil dataset partitioned to emulate three farms — [Devpost](https://devpost.com/software/fieldedge-fl). Treat as low-reliability.
- "Federated Learning-Based Intelligent Agriculture Approach" (layered FL for crop prediction, fertilizer recommendation and pest detection, CNN with FedAvg); results not confirmed — [ResearchGate](https://www.researchgate.net/publication/394898226_Federated_Learning-Based_Intelligent_Agriculture_Approach)
- The arXiv review "Federated learning in food research" notes two publications on choosing the right crop from weather and soil conditions, one of which built the crop-prediction model for an app called CropReco — [arXiv 2406.06202](https://arxiv.org/pdf/2406.06202)
- Non-FL cloud crop recommendation papers also exist (e.g. Scientific Reports 2025) but are centralized — [Nature Sci Rep](https://www.nature.com/articles/s41598-025-93417-3)

Yield prediction
- "Model Pruning Enables Localized and Efficient Federated Learning for Yield Forecasting and Data Sharing" (Andy Li and co-authors, University of Aberdeen; Expert Systems with Applications, 2023). FedPruning, soybean yield forecasting; claims 15.5%-20% better inference performance than FedAvg and up to 84% smaller local models. Evaluated on a benchmark dataset (soybean yield from nine US states, 1980-2018, weather, soil and management features), not real farm deployments — [arXiv 2304.09876](https://arxiv.org/pdf/2304.09876); [Aberdeen repository](https://aura.abdn.ac.uk/items/c579e1b0-d23c-4f70-abdb-0ce5dc6ebb73/full); dataset description via [arXiv 2510.12727](https://arxiv.org/html/2510.12727v1)
- "Federated Learning Architectures: A Performance Evaluation with Crop Yield Prediction Application" (arXiv 2408.02998); compares FL architectures for yield prediction; details not verified — [arXiv](https://arxiv.org/pdf/2408.02998)
- "Hierarchical Federated Learning for Crop Yield Prediction in Smart Agricultural Production Systems" (arXiv 2510.12727, 2025); from Morocco per the search summary; no evidence of real farm trials — [arXiv](https://arxiv.org/html/2510.12727v1)
- Soybean yield study splitting data into IID and non-IID clients and testing vanilla and differentially private FL: CNN-LSTM beat ResNet-16 and CNN-DNN under vanilla FL (Springer; "A Blockchain-Assisted Trusted Federated Learning for Smart Agriculture" appears in the same result set but the exact match of paper to finding was not confirmed) — [Springer SN Computer Science](https://link.springer.com/article/10.1007/s42979-025-03672-4)
- A review states federated deep learning models showed relatively poor forecasting accuracy versus centralized models under non-IID multi-country agricultural data (ResearchGate summary of "Federated Learning for Crop Yield Prediction: A Comprehensive Review of Techniques and Applications") — [ResearchGate](https://www.researchgate.net/publication/392243977_Federated_Learning_for_Crop_Yield_Prediction_A_Comprehensive_Review_of_Techniques_and_Applications)
- "Privacy-Preserving Distributed Predictive Modeling: A Comparative Study of Federated and Centralized Machine Learning for Crop Yield Prediction" (MDPI Engineering Proceedings 163/118): ensemble models do well in both federated and centralized settings — [MDPI](https://www.mdpi.com/2673-4591/163/1/118)
- "A Federated Learning-Based Crop Yield Prediction for Agricultural Production Risk Management" (2022; ResearchGate listing only, venue not verified) — [ResearchGate](https://www.researchgate.net/publication/360080118_A_Federated_Learning-Based_Crop_Yield_Prediction_for_Agricultural_Production_Risk_Management)
- Zenodo preprint: FedAvg plus DP on 450 smallholder farms in India, Kenya and Nigeria, claims 87.3% accuracy vs 89.1% centralized. Not peer reviewed, and the 450-farm provenance is unverified; treat as unreliable — [Zenodo](https://zenodo.org/records/21745245)

Disease detection
- FedXCrop (arXiv 2611.06221, 2026): federated crop disease detection with post-aggregation explainability under non-IID farm distributions; reported that FedProx was not significantly different from FedAvg at any heterogeneity level — [arXiv](https://arxiv.org/abs/2611.06221)
- "A Comparative Study of Client-Level Stabilization Techniques in Federated Learning for Robust Plant Disease Recognition" (PMC): FedProx gives more stable convergence; accuracy up to about 99% for FedProx and FedAvg alike — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13709045)
- Hierarchical FL for plant disease classification: FedAvg reached the lowest validation loss, FedProx close behind (arXiv 2605.08121) — [arXiv](https://arxiv.org/html/2605.08121)
- Systematic review of FL plus explainable AI for plant disease detection (Springer, 2026): in one reviewed system SCAFFOLD reached 99.76% in a non-IID setting — [Springer](https://link.springer.com/article/10.1007/s44196-026-01219-w)
- PCE-FL (Agriculture/AgriEngineering, MDPI 8(5):182): Personalized, Clustered, Communication-Efficient FL for tomato leaf disease: server-side client clustering, federated knowledge distillation, reputation-weighted aggregation — [MDPI](https://www.mdpi.com/2624-7402/8/5/182)
- FMEL-FSDA (Agriculture 16(9):918, MDPI): federated multimodal edge learning plus few-shot domain adaptation, 1-10 labelled samples per class for personalization — [DOI](https://doi.org/10.3390/agriculture16090918)
- AGRIFOLD (Expert Systems with Applications, ScienceDirect, leaf disease) — listed only; details not verified — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0957417425019906)
- FLyer-style approach shares 1% of CLIP-extracted features across clients to ease non-IID (ResearchGate summary; not verified) — see search result in [ResearchGate yield review list](https://www.researchgate.net/publication/392243977_Federated_Learning_for_Crop_Yield_Prediction_A_Comprehensive_Review_of_Techniques_and_Applications)

Soil analysis
- "Federated learning applications in soil spectroscopy" (Geoderma-family ScienceDirect article, 2025): CNNs estimating soil organic carbon, texture, pH, CEC and total N from VNIR/MIR spectra in the Kellogg Soil Survey Laboratory data; FedAvg vs a data-size-weighted average, with up to 50% accuracy gain for weighting when contributors have unequal data sizes — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0016706125000977)
- DESN-based (deep echo state network) federated NIR analysis of soil organic carbon, validated on LUCAS 2009 topsoil (Computers and Electronics in Agriculture, 2025) — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0168169925011913)
- Flower Hub app "FedLer-Farms": 1D CNN with FedAvg for soil property prediction from Sentinel-2 bare-soil composites — [Flower Hub](https://flower.ai/apps/soil-ai-lab/fedler-farms)
- A pipeline pre-training a 1D CNN on 53,570 Brazilian spectra and fine-tuning across 50 farms with synchronous FedAvg appeared in the same search; source not clearly identified, so not verified — see [Flower Hub / search results above]

Surveys
- "Agricultural data privacy and federated learning: A review of challenges and opportunities" (Computers and Electronics in Agriculture, 2025): covers homomorphic encryption, SMPC, DP, applications in disease detection and yield prediction — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0168169925001541)
- "Federated Learning Approaches in Precision Agriculture: A Systematic Review" (MMU repository): finds limited use of explicit privacy mechanisms in agricultural FL; suggests personalized FL, hierarchical FL and federated RL — [MMU](https://shdl.mmu.edu.my/15652/)
- Systematic review of 50 studies selected from 250+ on aggregation, privacy, threats and applications ("Privacy-Preserving AI in Agriculture: A Review of Federated Learning Approaches") — [ResearchGate](https://www.researchgate.net/publication/393229128_Privacy-Preserving_AI_in_Agriculture_A_Review_of_Federated_Learning_Approaches)
- Informatica 49 (2025) 117-136 survey of FL with an agriculture focus — [Informatica](https://www.informatica.si/index.php/informatica/article/download/6764/4081)
- Smart-farming FL paper (arXiv 2509.12363) plans personalized FL layers for regional differences; text fragmentary, so a plan rather than validated result — [arXiv](https://arxiv.org/pdf/2509.12363)

### Inferences
- Crop recommendation FL papers cluster on one small dataset with 98-99% accuracy in the centralized baseline, so FL "matching centralized" is the expected outcome and carries little information.
- FedProx vs FedAvg in plant disease shows no consistent benefit (FedXCrop vs the stabilization study), consistent with it being a weak default; SCAFFOLD, personalized and clustered methods are underexplored in the crop-recommendation setting.
- Soil spectroscopy is the most natural "real heterogeneity" niche (labs with different instruments, unequal sample sizes), and its FedAvg vs weighted result shows aggregation weighting matters.

### Gaps
- Could not read any full text, so algorithm, partition scheme, number of clients and baselines are unverified for most works above.
- No author, venue and year verified for IEEE 10827163, FedXCrop's authors, or the FedAvg-on-Kaggle crop-recommendation entries.
- No FL yield or recommendation paper found that uses real multi-farm or multi-region data held by distinct organizations.
- Not searched: FL for pest/weed detection, livestock, remote-sensing FL (FedRS-Bench surfaced, see Q4), or the large FL-for-IoT agriculture literature beyond the above. Coverage is not exhaustive.

## 2. Core technical challenges specific to farms; applicability of federated tabular methods

### Takeaway
Farm FL has natural non-IID structure (agro-climatic zone, crop and label skew, small per-farm n, sensor drift) that generic benchmarks only partially cover. For tabular data, federated gradient-boosted trees (FedTree, federated XGBoost) are the strongest evidence-backed default, while FedAvg-style deep models are weaker; I found no published agricultural application of SecureBoost, FedTree or a federated FT-Transformer.

### Cited Findings
- Lindskog and Prehofer benchmark federated tree-based models vs federated neural networks on 10 tabular datasets (FMEC 2023 best paper per summary; arXiv 2405.02074): federated XGBoost outperformed all other models including MLP, ResNet and TabNet, also in non-IID settings and with many clients — [arXiv](https://arxiv.org/pdf/2405.02074); [arXiv HTML](https://arxiv.org/html/2405.02074v1)
- NIID-Bench (Li et al., "Federated Learning on Non-IID Data Silos: An Experimental Study") defines six non-IID partition strategies and reports that the four algorithms tested (FedAvg, FedProx, SCAFFOLD, FedNova) do not handle tabular datasets well in non-IID settings — [arXiv 2102.02079](https://arxiv.org/pdf/2102.02079)
- FedTree: federated tree system whose accuracy matches centralized XGBoost with low communication — [MLSys 2023](https://proceedings.mlsys.org/paper_files/paper/2023/file/3430e7055936cb8e26451ed49fce84a6-Paper-mlsys2023.pdf)
- SecureBoost: lossless vertical federated gradient boosting — [arXiv 1901.08755](https://arxiv.org/pdf/1901.08755). SecureBoost is vertical FL (different features per party); the horizontal farm-silo case (same features, different farms) is what FedTree and NVIDIA FLARE federated XGBoost target — [NVIDIA FLARE secure federated XGBoost, arXiv 2504.03909](https://arxiv.org/pdf/2504.03909)
- Federated boosted decision trees with DP exist — [ResearchGate](https://www.researchgate.net/publication/364222716_Federated_Boosted_Decision_Trees_with_Differential_Privacy); decision-tree FL survey — [MDPI](https://www.mdpi.com/2813-5288/2/1/3)
- Knowledge distillation FL for tabular-like data: FedAKD tested on a waist-mounted tabular HAR dataset; serverless FedDF more robust than FedMD to extreme non-IID; a survey warns distillation effectiveness degrades under heterogeneity — [PMC (FedAKD)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9823596/); [arXiv 2402.07295](https://arxiv.org/abs/2402.07295); [Springer survey](https://link.springer.com/article/10.1007/s10791-025-09657-4). No result found for federated FT-Transformer or TabTransformer.
- Agro-climatic-zone clustering: the closest agricultural work is PCE-FL (client clustering plus knowledge distillation, tomato disease); no paper found that uses agro-climatic zones as the clustering unit and benchmarks against pFedMe/Ditto/FedPer — [MDPI PCE-FL](https://www.mdpi.com/2624-7402/8/5/182); general clustered FL with distillation — [arXiv 2109.08119](https://arxiv.org/pdf/2109.08119)
- Weighting by data size matters when farms contribute unequal data (soil spectroscopy result above) — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0016706125000977)
- Edge/IoT: the Raspberry Pi 4 (4 GB) FL crop recommendation work noted memory and thermal constraints — [Devpost](https://devpost.com/software/fieldedge-fl) (low reliability)
- Asynchronous FL on farm clusters is used in the Private Computation Space study (see Q3) — [arXiv 2609.01667](https://arxiv.org/pdf/2609.01667)
- FedRS-Bench, a realistic FL dataset and benchmark for remote sensing, exists and is a possible source of natural splits — [arXiv 2505.08325](https://arxiv.org/html/2505.08325)

### Inferences
- Label skew by crop is the dominant heterogeneity in crop recommendation (each zone grows a subset of the 22 crops), so crop-recommendation FL is closer to a label-skew problem than covariate shift; Dirichlet label partitions (NIID-Bench) are an imperfect proxy because real label skew is correlated with covariates (rainfall, temperature, pH).
- Tiny per-farm data (tens of rows) plus cross-silo structure (cooperatives, extension offices, districts as clients rather than individual farms) argues for cross-silo FL with trees or small MLPs and a personalization step, rather than cross-device deep-learning FL.
- Sensor drift and intermittent connectivity are widely asserted in the reviews but I found no quantified agricultural FL experiment on either; these remain claims, not evidence.
- Because federated XGBoost is strong on generic tabular benchmarks, a paper that only shows FedAvg-MLP on crop data is comparing against the wrong baseline.

### Gaps
- No agricultural paper found applying FedTree, SecureBoost or federated FT-Transformer; absence may reflect my limited search (a few queries), not proof.
- No quantification found for sensor drift or intermittent-connectivity effects in agricultural FL.
- pFedMe, Ditto, FedPer, SCAFFOLD results on crop-recommendation tabular data were not found.

## 3. Privacy: differential privacy, secure aggregation, inference attacks, data governance

### Takeaway
Explicit privacy mechanisms are rarely applied in agricultural FL papers, and formal attack evaluations on farm location or yield data are almost absent. The best recent work is the Private Computation Space study (DP vs random masking against membership inference) and a theoretical DP-under-non-IID bound for pest-risk prediction. Governance work (EU Code of Conduct, data cooperatives) is descriptive and non-binding.

### Cited Findings
- Private Computation Space: asynchronous FL with DP on farm clusters; reports that random masking (as in Papaya FL) does not protect against membership inference; one central-DP setting at epsilon 10.49 gave R-squared 0.84 as the cost of a formal guarantee — [arXiv 2609.01667](https://arxiv.org/html/2609.01667v1)
- Digital Agriculture Sandbox: science gateway combining FL, DP, PCA and workflow management, motivated by membership inference — [arXiv 2511.15990](https://arxiv.org/html/2511.15990)
- Zenodo theoretical paper models federated pest-risk prediction under Renyi DP and cross-farm non-IID data, decomposing excess risk into statistical, heterogeneity and privacy terms (not peer reviewed) — [Zenodo](https://zenodo.org/records/23544066)
- Blockchain-based federated smart-farming framework combining adaptive DP and homomorphic encryption; claims membership-inference resistance, no quantitative results seen — [PMC13424083](https://pmc.ncbi.nlm.nih.gov/articles/PMC13424083/)
- General FL attack literature: DP and data skewness interact with membership inference vulnerability; personalized FL membership inference mitigation; active MIA under local DP — [arXiv 1911.09777](https://arxiv.org/pdf/1911.09777); [arXiv 2503.09414](https://arxiv.org/pdf/2503.09414); [arXiv 2302.12685](https://arxiv.org/pdf/2302.12685)
- Review of agricultural data privacy and FL covers HE, SMPC and DP — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0168169925001541); the MMU systematic review finds explicit privacy mechanisms rarely used — [MMU](https://shdl.mmu.edu.my/15652/)
- Governance: EU Code of Conduct on agricultural data sharing by contractual agreement (2018, non-binding) introduces the "data originator" concept and requires explicit consent for third-party access — [FAO summary](https://www.fao.org/family-farming/detail/en/c/1370911/); [Springer Ethics and IT](https://link.springer.com/article/10.1007/s10676-020-09543-1); stakeholder insights on adoption — [Nature Humanities & Social Sciences Communications](https://www.nature.com/articles/s41599-024-03710-1)
- Other codes: Australian Farm Data Code, NZ Farm Data Code of Practice, French and Swiss charters, US privacy and security principles for farm data; examples of data co-operatives include the Ag Data Coalition and Grower Information Services Cooperative (as summarized in the sources above; individual codes not opened) — [Springer chapter, Governing Agricultural Data](https://link.springer.com/chapter/10.1007/978-3-031-13276-6_11); [OECD](https://www.oecd.org/content/dam/oecd/en/publications/reports/2020/10/issues-around-data-governance-in-the-digital-transformation-of-agriculture_22817936/53ecf2ab-en.pdf)
- EU agricultural data spaces governance (Spain case) — [MDPI Agriculture 16(10):1117](https://doi.org/10.3390/agriculture16101117); privacy-preserving data sharing via synthetic data with policy rules — [arXiv 2311.15460](https://arxiv.org/pdf/2311.15460)

### Inferences
- Soil and weather features (pH, N, P, K, rainfall, humidity) are strong quasi-identifiers of location; an attribute-inference attack that recovers agro-climatic zone or district from model updates or from the model itself is plausible, but I found no published experiment showing it for farm data. This is a research opportunity, not an established risk.
- Crop recommendation models trained on only ~2,200 records have very small per-client n, so DP noise will be costly at meaningful epsilon (the epsilon 10.49 / R-squared 0.84 data point suggests utility cost even at large epsilon on a regression task).
- Secure aggregation alone hides individual updates from the server but not membership signal in the aggregate model; this matches the Private Computation Space finding that masking does not protect against membership inference.

### Gaps
- No empirical membership-inference or attribute-inference attack on agricultural tabular FL found in peer-reviewed venues.
- Did not read the Code of Conduct text, the Australian/NZ codes, or any data-cooperative governance charter directly; details are from secondary summaries.
- No work found on legal frameworks for FL specifically (GDPR/Data Act applicability to farm data) beyond the governance references above.

## 4. Evaluation weaknesses and what a rigorous benchmark would look like

### Takeaway
Most FL-agriculture papers simulate clients by splitting a single public (often synthetic) dataset, report near-ceiling accuracy, and compare mostly against FedAvg. A rigorous benchmark would use natural, institutionally defined clients, leave-zone-out evaluation, strong tabular baselines and privacy audits.

### Cited Findings
- The Kaggle Crop Recommendation datasets are stated on Kaggle to be synthetically generated and may not reflect real-world conditions — [Kaggle (miadul)](https://www.kaggle.com/datasets/miadul/crop-recommendation-dataset); [Kaggle (nishchalchandel)](https://www.kaggle.com/datasets/nishchalchandel/crop-recommendation). Provenance of the most widely cited version (the Ingle/Atharva version) was not verified in this session.
- The dataset is clean and balanced (about 100 samples per class, no missing values), and 99.8% accuracy has been reported, suggesting highly separable classes — [Springer, Journal of Agricultural, Biological and Environmental Statistics](https://link.springer.com/article/10.1007/s13253-025-00694-6)
- Random Forest reached 99.16% on the Kaggle data but 75.66% on a CTGAN-generated noisier set — [MDPI](https://www.mdpi.com/2673-4591/82/1/95)
- The dataset is small (about 2,200 rows), static, and lacks land quality, climate change and historical planting data — [ResearchGate](https://www.researchgate.net/publication/395562341_Smart_Farming_Crop_Recommendation_Using_Machine_Learning_with_Challenges_and_Future_Ideas); [Springer](https://link.springer.com/article/10.1007/s44230-024-00081-3)
- Non-IID FL deep models underperformed centralized ones in multi-country yield data per one review — [ResearchGate](https://www.researchgate.net/publication/392243977_Federated_Learning_for_Crop_Yield_Prediction_A_Comprehensive_Review_of_Techniques_and_Applications)
- Reviews report that explicit privacy mechanisms are rare in agricultural FL — [MMU](https://shdl.mmu.edu.my/15652/)
- Benchmark design precedents: FLamby (7 healthcare datasets with natural splits; heterogeneity mainly from natural partitions) — [NeurIPS 2022 D&B](https://proceedings.neurips.cc/paper_files/paper/2022/file/232eee8ef411a0a316efa298d7be3c2b-Paper-Datasets_and_Benchmarks.pdf); NIID-Bench (six partition strategies) — [arXiv 2102.02079](https://arxiv.org/pdf/2102.02079); FL tabular benchmark — [arXiv 2405.02074](https://arxiv.org/pdf/2405.02074); FedRS-Bench for remote sensing — [arXiv 2505.08325](https://arxiv.org/html/2505.08325)
- Field deployments discussing data ownership plus non-IID across farms are described in an AI and Ethics report (found only as a search hit and not opened) — [arXiv 2105.08867](https://arxiv.org/pdf/2105.08867)

### Inferences
Proposed benchmark ("what rigorous looks like"; this is my synthesis, not a cited design):
1. Clients defined by real institutional or geographic units (district, state, country, cooperative, lab) rather than random or Dirichlet splits; report the natural heterogeneity (label distribution, feature shift) alongside each split.
2. Real or semi-real tabular data with measurement noise: e.g. LUCAS and KSSL for soil, US county or state yield records, national survey data. (LUCAS and KSSL appear in the sources above; other datasets such as national district-level yield statistics are from my own knowledge and were not verified here.)
3. Baselines: local-only, centralized, FedAvg, FedProx, SCAFFOLD, one personalized method (Ditto or FedPer or pFedMe), clustered FL, and federated XGBoost/FedTree. Since federated XGBoost wins on generic tabular benchmarks, omitting it is a serious weakness.
4. Evaluation: leave-one-zone-out generalization and cold-start new-farm tests, per-client metrics (worst-client and mean, not only global accuracy), calibration, sample-size sweeps, multiple seeds with confidence intervals.
5. Privacy: report epsilon and delta with an accountant, and an empirical membership/attribute inference audit, not only a statement that data stay local.
6. Systems: communication rounds and bytes, optional straggler/dropout simulation (Flower or FedML; the Flower Hub exists, see Q1).
7. Pseudo-label caveat: because crop labels in recommendation data are recommendation outputs and not agronomic outcomes, evaluate against outcome-based targets (realized yield or profit) where possible.

### Gaps
- No formal critique paper on the Kaggle crop-recommendation dataset's provenance was found.
- No existing agriculture-specific FL benchmark with natural splits was found; FedRS-Bench (remote sensing) is adjacent but not tabular crop recommendation. May exist but not surfaced.
- Did not verify Flower/FedML documentation directly.

## 5. Open gaps and concrete paper ideas, with venues

### Takeaway
A plain "FedAvg on the Kaggle crop dataset" paper is not publishable at a good venue: results are saturated, the data are synthetic and the baseline set is weak. Three separable, publishable directions exist: (A) a benchmark with natural agro-zone splits, (B) personalized/clustered FL versus federated trees under label and covariate skew, (C) an empirical privacy audit of agricultural FL.

### Cited Findings
- Reviews identify limited explicit privacy mechanisms, and propose personalized FL, hierarchical FL and federated RL as directions — [MMU](https://shdl.mmu.edu.my/15652/)
- No agricultural FL paper found combining agro-climatic clustering with personalized FL baselines — see Q2 sources
- Federated trees beat deep models on tabular data, including non-IID — [arXiv 2405.02074](https://arxiv.org/pdf/2405.02074)
- FL membership-inference results exist for generic data but are not specialized to farm location or yield — [arXiv 1911.09777](https://arxiv.org/pdf/1911.09777); [arXiv 2609.01667](https://arxiv.org/pdf/2609.01667)
- Candidate publication venues already used by cited work: Computers and Electronics in Agriculture (review above); Expert Systems with Applications (FedPruning); IEEE IoTSMS (Raspberry Pi crop recommendation); MDPI Agriculture; benchmark venue precedent NeurIPS Datasets and Benchmarks (FLamby) — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0168169925001541); [Aberdeen](https://aura.abdn.ac.uk/items/c579e1b0-d23c-4f70-abdb-0ce5dc6ebb73/full); [OpenAlex](https://api.openalex.org/works/doi:10.1109%2FIOTSMS62296.2024.10710260); [FLamby](https://proceedings.neurips.cc/paper_files/paper/2022/file/232eee8ef411a0a316efa298d7be3c2b-Paper-Datasets_and_Benchmarks.pdf)

### Inferences
Idea A: A benchmark and dataset-curation paper ("AgriFL-Tab"). Build 3-4 tasks (crop suitability or recommendation, yield regression, soil property regression) from real datasets with natural clients (state/district/country or lab). Quantify heterogeneity, compare the baseline suite in Q4, release code on Flower. Realistic design: 10-50 clients, 5 seeds, leave-zone-out. Risk: data licensing and access. Venues: NeurIPS Datasets and Benchmarks, Scientific Data, Computers and Electronics in Agriculture, Agricultural Systems, Smart Agricultural Technology.
Idea B: Personalization and clustering under crop-label skew with tiny clients. Compare Ditto, FedPer, pFedMe, clustered FL (agro-zone vs learned clusters), federated XGBoost/FedTree, and federated FT-Transformer with knowledge distillation; evaluate cold-start for a new farm with 10-50 local rows (few-shot fine-tuning). Ablate the number of local rows and the degree of label skew. Hypothesis: federated trees plus a small local correction beat deep FL; clustering by agro-zone helps only if zones explain label skew. Venues: IEEE Internet of Things Journal, Computers and Electronics in Agriculture, Knowledge-Based Systems or Expert Systems with Applications, Smart Agricultural Technology, IEEE Access (lower bar).
Idea C: Empirical privacy audit and utility-privacy frontier. Implement DP-FedAvg and DP-GBDT; run membership inference and attribute inference (recover zone or district from model outputs or updates); evaluate secure aggregation vs DP; report epsilon-utility curves per client size. Novelty hinges on location-from-soil-features attacks on tabular models, which I found no prior work on. Venues: Computers and Electronics in Agriculture, IEEE Internet of Things Journal, IEEE Transactions on Information Forensics and Security (ambitious), or privacy workshops (for example PETS or ACM CCS workshop tracks; venue fit unverified).
Publishability judgment: A and C are the most defensible; B is publishable if framed as a comparison with real heterogeneity and strong baselines. Any of them needs at least one non-synthetic dataset. Venue suggestions are my judgment, not verified against current acceptance criteria.

### Gaps
- Acceptance bar, impact factors and review timelines for target venues were not checked.
- I did not verify the availability or licensing of candidate real datasets (district-level yield statistics, national soil libraries, farm-level records), which determines the feasibility of Idea A.
- I could not confirm that no agricultural paper already exists for Ideas B and C; the search was short and paywalled full texts were not accessible. A targeted check of Google Scholar and arXiv listings for "federated" plus "crop recommendation" plus "personalized", and for "attribute inference" plus "soil", should precede committing to an idea.
