# Knowledge-guided / neuro-symbolic crop recommendation and farmer-in-the-loop / LLM advisory (state of the art to late 2026)

**Provenance caveat (read first).** WebFetch was blocked in this session: every host tried (arxiv.org, mdpi.com, ncbi.nlm.nih.gov, alphaxiv.org, export.arxiv.org) failed DNS resolution, so those hosts have to be allowed in the session's network settings before full texts can be opened. All findings below come from WebSearch result summaries and abstract-level snippets, not from reading full papers. Numbers are therefore "as reported in the snippet/abstract" and should be re-checked against the primary PDF before they go into a manuscript. Items I could not locate are marked **UNVERIFIED** or listed under Gaps. Where a search surfaced a title only, I say so. Several arXiv IDs returned by search carry 2026 numbers (e.g. 2606.xxxxx, 2610.xxxxx); I report them as returned and flag them as "preprint, check ID" because I could not open them.

---

## 1. Agricultural knowledge resources: what is machine-readable and citeable, versus hand-set 0-1 priors

### Takeaway
Citeable, machine-readable agronomic knowledge exists. EcoCrop-derived trapezoidal envelopes (temperature, rainfall, pH, killing temperature) are the most directly usable for a feasibility prior. The ontology resources (AGROVOC, Crop Ontology, AgrO) are vocabularies and trait schemas, not suitability rules. Hand-set 0-1 crop-feature scores have no provenance and are exposed to the "arbitrary prior" criticism, whereas EcoCrop and GAEZ values carry their own caveat ("expert opinion") but are traceable and shared.

### Cited Findings
- FAO describes EcoCrop as a 1999 database of 2,568 species with a limited set of environmental parameters. The standalone database was discontinued (~2015), and FAO now serves it through the GAEZ platform. — [FAO EcoCrop page](https://www.fao.org/land-water/resources/tools/databases/ecocrop/en); [FAO geospatial EcoCrop portal](https://www.fao.org/geospatial/data-and-tools/data-portals/ecocrop/)
- GAEZ v5 uses HWSD v2.2 soils, AgERA5 historical climate, and CMIP6 projections for four periods between 2021 and 2100. A GAEZ v5 Model Documentation appeared in 2025. GAEZ v4 covers over 100 crops and sub-types, and data downloads are at gaez.fao.org/pages/data-access-download. — [FAO GAEZ](https://www.fao.org/gaez); [FAO GAEZ v5 context](https://www.fao.org/gaez/en/)
- The R package Recocrop (R. Hijmans, CRAN) ships EcoCrop default parameters for 1,710 taxa, "derived from values that used to be available on the FAO website". Its documentation states these are expert opinion, not necessarily optimal. Parameters are four-threshold trapezoids (min, lower optimum, upper optimum, max) for mean temperature, annual precipitation, and soil pH, plus a killing temperature (ktmp). The data are stored as an `.rds` file inside the package, with no official CSV. — [Recocrop parameters doc](https://search.r-project.org/CRAN/refmans/Recocrop/html/parameters.html); [Recocrop manual](https://cran.r-project.org/web/packages/Recocrop/refman/Recocrop.html)
- The CGIAR Crop Ontology (CO) standardises trait and variable annotation for breeding data. It was created in 2008 and is on AgroPortal and the EBI OLS. One page lists 4,125 traits and 5,556 variables for 29 species (a 2019 figure, likely outdated). Early releases used OBO format and traits are mapped to the species-neutral Trait Ontology. — [CGIAR Big Data ontologies](https://bigdata.cgiar.org/ontologies/); [Crop Ontology in use](https://bigdata.cgiar.org/?p=442629); [PMC7660444](https://pmc.ncbi.nlm.nih.gov/articles/PMC7660444)
- The CGIAR Ontologies Community of Practice (Alliance Bioversity-CIAT) develops CO, the Agronomy Ontology (AgrO) and the Socio-Economic Ontology (SEOnt). AGROVOC is listed as the generic annotation vocabulary for CGIAR. — [CGIAR Big Data ontologies](https://bigdata.cgiar.org/ontologies/)
- The 2023 editorial on knowledge graphs for food, agriculture and water names projects such as C3PO (a crop-planning ontology and KG built from reused ontologies including the Plant Ontology). — [PMC10715242 editorial](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10715242/) (snippet only)
- The OAK paper represents crop data-mining knowledge in an ontology and notes that ontology-encoded farming knowledge is static and hard to generalise to regions with different conditions. — [arXiv 2011.11442](https://arxiv.org/pdf/2011.11442)
- A "smart ontology" crop-decision paper (BEEI journal) extracts rules from a decision tree, loads them into an ontology via SWRL and the Pellet reasoner, and reports 99.77% accuracy on an Indian crop-recommendation dataset. This is the authors' figure. The snippet did not show the evaluation protocol. — [BEEI 9446](https://www.beei.org/index.php/EEI/article/view/9446)
- A 2021 rice DSS used 54 SWRL rules over 101 OWL classes for irrigation control. — [catalog record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........59fe2654b4712387d408d2ffd3d0d5d1) (secondary listing)
- A 2023 MDPI Agriculture paper built a county-scale meteorological KG for maize ecological regions and used RippleNet to recommend planting areas, reporting accuracy +24.3% over six classical ML methods, +11.2% over GAT and +5.8% over GCN (authors' figures). — [MDPI Agriculture 13(3):526](https://mdpi.com/2077-0472/13/3/526)
- AgriGPT's Tri-RAG combines dense retrieval, sparse retrieval and multi-hop KG reasoning. — [AgriGPT arXiv 2508.08632](https://arxiv.org/abs/2508.08632v1)

### Inferences
- For "citeable machine-readable" suitability knowledge, EcoCrop (via Recocrop, FAO GAEZ crop-requirement documentation) is the strongest candidate. Cite both the original FAO source and the Recocrop redistribution, and state its limit explicitly: expert-opinion trapezoids, climate-only, annual aggregates.
- A hand-set 0-1 score per crop-feature pair is a weaker version of the same thing. A reviewer will ask who set it, on what evidence, and how sensitive the results are to it. Defensible alternatives are (a) derive scores from EcoCrop trapezoids, (b) put a sensitivity analysis over perturbed priors in the paper (random jitter, shuffled priors, "wrong prior" ablation), or (c) elicit priors from named agronomists with a documented protocol and inter-rater agreement.
- The ontology and KG literature in agriculture is dominated by vocabularies and by self-reported near-ceiling accuracy on the Kaggle-type dataset. It is rarely tested for what the knowledge adds under shift. The 99.77% type of result says little about knowledge value (see Q2/Q3).
- Searches did not surface agronomic KGs named "AgriKG" or "CropKG" as citeable resources; do not cite them without locating a paper.

### Gaps
- **PlantTX**: not located in any search. UNVERIFIED; do not cite.
- **AgriKG / CropKG** as named resources: not found (see above).
- **ICAR / ICRISAT guideline tables** in machine-readable form: not searched specifically and not found. Likely PDF/package-of-practices only. UNVERIFIED.
- Whether AGROVOC and Crop Ontology are currently published as RDF/SKOS with open licences: the search did not confirm; check agrovoc.fao.org and cropontology.org directly.
- The current GAEZ v5 crop-requirement tables as structured data: not confirmed.

---

## 2. Methods for injecting knowledge, and which show measurable benefit in low-data / shifted regimes

### Takeaway
The best-evidenced case that knowledge helps in low-data and out-of-distribution regimes is the KGML literature (Karpatne, Jia, Kumar and collaborators) in the lake-temperature and agroecosystem-carbon settings. I found no study that applies the specific toolkit of monotone-constrained GBDT, semantic loss, LTN or PSL to crop recommendation with a shifted evaluation. That absence is the opportunity, and also a warning that benefit must be demonstrated rather than assumed.

### Cited Findings
- KGML review (Karpatne, Jia, Kumar, 2024) organises the field by type of knowledge, form of integration and method of incorporation, and motivates it by the poor generalisation of black-box ML on out-of-distribution data. A 2026 AAAI abstract by the same authors presents a taxonomy of KGML. — [arXiv 2403.15989](https://arxiv.org/html/2403.15989v2); [AAAI 41325](https://ojs.aaai.org/index.php/AAAI/article/view/41325)
- Physics-guided neural networks and RNNs for lake temperature: reported to need fewer training samples and to generalise to out-of-sample scenarios; the PGNN loss uses temperature-density-depth relations and PGRNN adds an energy-conservation penalty. — [PGNN arXiv 1710.11431](https://arxiv.org/pdf/1710.11431); [PGRNN arXiv 2001.11086](https://arxiv.org/pdf/2001.11086v3.pdf)
- A review chapter cautions that a physics-guided loss is a weak constraint and does not guarantee physical consistency or generalisability. — via [PAR 10329561 family of results](https://par.nsf.gov/servlets/purl/10329561) (snippet-level, attribution to the exact chapter not verified)
- KGML-ag-Carbon (Nature Communications 2024): architecture built from causal relations of a process-based agroecosystem model, pre-trained on synthetic process-model data, then fine-tuned on yield and flux observations in the U.S. Corn Belt. Reported to outperform both the process-based model and black-box ML, and to run over 10,000x faster than the process model. — [Nature Communications](https://www.nature.com/articles/s41467-023-43860-5); [PMC10774286](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10774286/)
- Monotone / expert-influence constraints in gradient boosting: an AAAI 2020 paper incorporates expert influence statements, including monotonic ones, into gradient boosting with gains on noisy and sparse domains. XGBoost, LightGBM and scikit-learn HistGradientBoosting all implement split-level monotone constraints. — [AAAI 2020 (5873)](https://ojs.aaai.org/index.php/AAAI/article/download/5873/5729); [XGBoost docs](https://xgboost.readthedocs.io/en/stable/tutorials/monotonic.html)
- A 2025 multi-dataset benchmark on monotone-constrained GBDT (credit PD, not agriculture) argues constraints act as a regulariser that reduces variance while adding limited bias if aligned with the true process, and that effects must be validated per dataset. — [arXiv 2512.17945](https://arxiv.org/pdf/2512.17945)
- Neuro-symbolic work in agriculture exists but mostly uses fuzzy-logic rules or custom rule-based losses (e.g. a 2026 leaf nutrient-deficiency paper with differentiable fuzzy rules; a neurosymbolic field-scale yield framework; FF-NSL with a crop-yield example). I found no crop application explicitly using Logic Tensor Networks, semantic loss or Probabilistic Soft Logic. — [FF-NSL arXiv 2106.13103](https://arxiv.org/pdf/2106.13103); [PAR 10559878](https://par.nsf.gov/servlets/purl/10559878) (neurosymbolic yield; snippet only, title not verified); [DCU 1-s2.0-S2214317326000259](https://doras.dcu.ie/32440/1/1-s2.0-S2214317326000259-main.pdf) (snippet only)
- Reasoning-shortcut risk in neuro-symbolic learning (concepts can be learned wrongly while the constraint is still satisfied). — [arXiv 2305.19951](https://arxiv.org/pdf/2305.19951)
- RAG with rule layer: AgroLLM (MDPI AgriEngineering 2026) pairs RAG with a rule layer of agronomic thresholds and causal rules that both guides retrieval and checks outputs; evaluated on a 504-question benchmark aligned with FAO/USDA categories using Mistral-7B, Gemini 1.5 Flash and GPT-4o-mini. — [MDPI 2624-7402/8/1/38](https://www.mdpi.com/2624-7402/8/1/38) (from search summary; full text not read)
- AgriRegion: region-aware RAG restricted to verified local extension content with geospatial constraints at retrieval; authors report 10-20% fewer hallucinations than state-of-the-art LLM systems (self-reported). — [arXiv 2512.10114](https://arxiv.org/pdf/2512.10114)
- Why the evaluation regime matters: a review of crop-recommendation studies found random hold-out or k-fold dominates; only one of the examined studies used spatial CV, and its AUC fell from 0.89 (random) to about 0.55-0.62 (spatial). Another paper evaluates RF, MLP and TabNet under quantified distribution shift with an OOD% metric and a top-K consensus. — [openreview pdf d98322](https://openreview.net/pdf/d98322f420352d30dbbcfdf98214588321c045ba.pdf) (attribution of the AUC figure to this document is from a search summary and is not verified); [arXiv 2606.21892 (AgroSense 2.0)](https://arxiv.org/pdf/2606.21892)
- Crop-yield OOD: a TMLR 2026 study over 1,200+ US counties (corn, soybean) found large performance gaps across agro-ecological zones, with some models at negative R2 under shift. — [arXiv 2510.07350](https://arxiv.org/html/2510.07350v1) (Out-of-Distribution Generalization in Climate-Aware Crop Yield Prediction); the TMLR attribution comes from a search summary.
- Kaggle-style Indian crop recommendation data: reviews list small, static, geographically narrow data and missing temporal and market factors as recurrent weaknesses, and reported accuracies are routinely 97-99%+. — [EUDL review](https://eudl.eu/pdf/10.4108/eai.19-12-2025.2362537); [AgroSense 2.0](https://arxiv.org/pdf/2606.21892)

### Inferences
- Knowledge matters where data cannot define the answer: sparse crops, unseen agro-climatic zones, and tail conditions (frost, extreme pH, low rainfall). On saturated IID splits, constraint or feature injection will show roughly zero or negative accuracy change, which tells us nothing about its value. The argument must be made on spatially blocked or leave-region-out splits, on few-shot per-crop subsets, and on rare-crop recall.
- Of the methods, the cheapest to make demonstrably useful are: (1) EcoCrop-derived envelope features (distance to optimum band, binary in/out-of-envelope, limiting-factor index), (2) monotone or shape constraints in GBDT where agronomy supports monotonicity (e.g. suitability non-decreasing in water availability up to the band, which is non-monotone overall and so needs piecewise or unimodal constraints), (3) a post-hoc feasibility mask or constrained re-ranker that guarantees zero hard violations. Semantic loss, LTN and PSL are more expensive and have no agricultural precedent I could find, so use them as differentiators only if the cheaper baselines are included.
- Honest comparison set for a paper: plain model; model + envelope features; model + soft penalty or semantic loss; model + hard mask; model + monotone constraints; and a "shuffled/wrong prior" control to show that the gain comes from correct knowledge rather than from added capacity or regularisation.
- Knowledge distillation from a rule system (teacher = EcoCrop/ontology rules, student = GBDT/NN) and KG embeddings are plausible but I found no agricultural evidence of low-data benefit; treat them as untested.

### Gaps
- No located study applies monotone-constrained GBDT to crop recommendation or yield and evaluates under spatial or temporal shift. Searches returned only general GBDT and credit work.
- No located agricultural use of LTN, semantic loss or PSL (see above); I cannot say whether none exists or my queries missed it.
- Karpatne's own agriculture papers (beyond KGML-ag-Carbon, which is Liu, Jia, Kumar, Jin and others) were not identified in the searches; Willard et al. 2022 appears only as a citation inside the AAAI abstract and its title was not confirmed.
- Whether the "smart ontology" or KG recommender results survive spatially blocked evaluation: unknown, not tested in the sources.

---

## 3. Constraint-satisfaction metrics (agronomic infeasibility / rule-violation rate as a first-class metric)

### Takeaway
I did not find any crop-recommendation paper that reports an explicit agronomic-infeasibility or rule-violation rate as a headline metric. Adjacent work reports hallucination and fact-contradiction measures for LLM advisory, but those measure textual facts, not recommended-crop feasibility against the site's envelope. This looks like an unoccupied, cheap-to-claim contribution.

### Cited Findings
- No search surfaced a crop-recommendation study with a constraint-violation metric. The closest items were the AgroLLM rule layer (thresholds used to check outputs) and DG-EVAL (atomic-fact verification with recall, precision and contradiction detection against expert-curated ground truth). — [MDPI AgroLLM](https://www.mdpi.com/2624-7402/8/1/38); [arXiv 2603.03294](https://arxiv.org/html/2603.03294v1)
- The PGRNN literature treats physical-consistency violation as a first-class diagnostic alongside accuracy, which is the analogue for this proposal. — [PGRNN arXiv 2001.11086](https://arxiv.org/pdf/2001.11086v3.pdf)
- Recocrop's four-threshold trapezoids (min, optimum band, max, plus killing temperature) define a natural operational definition of "infeasible": a site value outside [min, max] or below the killing temperature. — [Recocrop parameters](https://search.r-project.org/CRAN/refmans/Recocrop/html/parameters.html)
- Hallucination consequences cited for advisory: fabricated but credible recommendations can cause harm through wrong pesticide dosage, planting time or disease identification. — [arXiv 2603.03294](https://arxiv.org/html/2603.03294v1)

### Inferences
- Suggested metric family (my design, not from the sources): hard-violation rate at top-1 and top-k (share of recommendations whose site temperature, rainfall, pH or frost risk fall outside EcoCrop [min, max]); soft-violation severity (normalised distance outside the optimum band); violation under shift (same metric on held-out regions); and feasible-recall (share of agronomically feasible crops that appear in the top-k). Report these next to accuracy and show an accuracy-versus-violation Pareto curve.
- Caveat to state: EcoCrop envelopes are expert opinion with coarse annual aggregates, so "violation" is a proxy. Validate with a small agronomist-labelled audit sample, and run a sensitivity analysis on threshold width.
- Because dataset labels in Kaggle-style data may themselves violate envelopes, report the label-violation rate too; if training labels violate the rules, a model that obeys them can lose accuracy, and that finding is itself a dataset-quality result.

### Gaps
- No citeable prior metric definition for crop recommendation. The metric above is a proposal.
- I did not verify the rate at which public crop-recommendation labels violate EcoCrop envelopes. This is a quick experiment the project could run itself.

---

## 4. LLM / agent advisory systems for farmers (2023-2026): systems, hallucination, benchmarks

### Takeaway
Deployed systems are RAG-centred (Farmer.Chat and the AIEP MVPs) with human or extension-agent mediation and voice interfaces, while academic LLMs (AgriGPT family) and benchmarks (AgriBench-13K, AgriEval, AgroBench, AGREASON, DG-EVAL) are growing fast. Hallucination is acknowledged as a safety risk. Evidence of real-world outcome benefit from LLM advisory is thin, and I found no benchmark that scores crop recommendation feasibility specifically.

### Cited Findings
- Farmer.Chat (Digital Green, with Microsoft Research and partners): generative-AI chatbot for extension, retrieving from Digital Green's video transcripts, annotated call-centre logs and government material. Reported as of a later version: 15,000+ farmers, 300,000+ queries, four countries (India, Ethiopia, Nigeria, Kenya), six languages (English, Hindi, Telugu, Amharic, Swahili, Hausa), 4,500+ extension agents using it in Kenya and India as of 1 January 2024. The 100x cost reduction ($35 to $0.35 per farmer) is an early estimate and not a measured result. — [arXiv 2409.08916](https://arxiv.org/html/2409.08916v2); [OpenAI customer story](https://openai.com/index/digital-green); [O'Reilly Radar](https://oreilly.com/radar/generative-ai-for-farming). Counts differ between the OpenAI story (emphasises India and Kenya) and the academic paper (four countries); IFPRI gives larger figures ([IFPRI](https://www.ifpri.org/?p=159972)); all are self-reported.
- Farmer.Chat user research: 300+ participants across focus groups, interviews, usability tests and surveys; high practicality, ease of interaction and user agency, particularly for women and low-literacy farmers (self-reported attitudes). — [arXiv 2409.08916](https://arxiv.org/pdf/2409.08916.pdf)
- AIEP (Gates Foundation, GIZ, CLEAR Global) technical-learnings paper: five AI advisory MVPs in Kenya and Bihar; modular architecture with an interface layer (IVR, WhatsApp, app) handling ASR, MT and TTS; 60 Decibels survey of 800+ farmers gave average NPS 60 (global benchmark 46, Kenya 26, Bihar 40); 33% of lower-education farmers said information was not easy to understand; golden Q&A sets proposed for LLM evaluation. — [arXiv 2601.11537](https://arxiv.org/html/2601.11537v1)
- ASR for Indian agricultural contexts, benchmarked on Farmer.Chat recordings in Hindi, Telugu and Odia: current multilingual ASR is not yet accurate enough for reliable use. — [arXiv 2602.03868](https://arxiv.org/html/2602.03868)
- Kisan Call Centre (KCC) data: government dataset of farmer queries and Farm Tele Advisor answers on AIKosh; one paper cites 32 million+ queries (2006-2023); AgriLLM used ~4 million Tamil Nadu queries; KisanSLM on AIKosh is fine-tuned on KCC (no benchmark results in the listing). — [AIKosh KCC](https://aikosh.indiaai.gov.in/home/datasets/details/kisan_call_centre_kcc_transcripts_of_farmers_queries_and_answers.html); [AgriLLM arXiv 2407.04721](https://arxiv.org/pdf/2407.04721); [AIKosh KisanSLM](https://aikosh.indiaai.gov.in/home/models/details/kisan_chat.html)
- **KisanVaani**: the search returned nothing on it. UNVERIFIED; do not cite.
- AgriGPT ecosystem: Agri-342K instruction data, Tri-RAG, evaluation suite AgriBench-13K (13 task categories, 12,780 samples, with a 600-item Mini subset and similarity filtering against leakage); follow-ups AgriGPT-VL (ICLR 2026 per its listing) and AgriGPT-Omni (speech, vision, text, multilingual). Performance claims are the authors' own. — [AgriGPT arXiv 2508.08632](https://arxiv.org/abs/2508.08632v1); [AgriGPT-VL arXiv 2510.04002](https://arxiv.org/html/2510.04002v2); [AgriGPT-Omni arXiv 2512.10624](https://arxiv.org/html/2512.10624v1)
- Other benchmarks: AgriBench (Zhou and Ryo; multimodal, MM-LUCAS, 5 MM-LLMs tested; flagged work in progress; note the name clash with AgriGPT's AgriBench-13K); AgroBench (VLM benchmark with expert-agronomist annotation, 203 crop and 682 disease categories; most open VLMs near random on weed identification); AgriEval (Chinese text benchmark, 14,697 multiple-choice and 2,167 open-ended, 51 LLMs, most under 60% accuracy; AAAI). — [AgriBench arXiv 2412.00465](https://arxiv.org/pdf/2412.00465); [AgroBench HF](https://huggingface.co/papers/2507.20519); [AgriEval arXiv 2507.21773](https://arxiv.org/abs/2507.21773v1)
- AGREASON: 100 expert-curated open-ended agricultural reasoning questions, 13 models, LLM-as-judge against expert answers. Cited via a search summary of arXiv 2505.19259; I did not confirm that identification, treat as probable. — [arXiv 2505.19259](https://arxiv.org/pdf/2505.19259v2)
- GPT-4 on agronomy questions: correct but generic compared with expert answers (earlier work, exam-style). — [arXiv 2310.06225](https://arxiv.org/pdf/2310.06225.pdf)
- A Japanese rice case study had 12 crop scientists and 14 LLMs score rice cultivation recommendations on seven criteria (single crop and region). — [arXiv 2512.21066](https://arxiv.org/pdf/2512.21066)
- DG-EVAL / fine-tuning conversational AI for advisory (arXiv 2603.03294): atomic-fact verification (recall, precision, contradiction) against expert-curated ground truth; fine-tuning on curated data improves fact recall and F1 while keeping relevance. — [arXiv 2603.03294](https://arxiv.org/html/2603.03294v1)
- Nature Food 2023 Perspective, "Large language models and agricultural extension services" (Tzachor et al.), examines GPT-based chatbots as an extension interface. I did not see its text on hallucination. A TechRadar article mentions a farmer in China who lost a sesame crop after following a chatbot's chemical mix; this is secondhand. — [Nature Food s43016-023-00867-x](https://www.nature.com/articles/s43016-023-00867-x); [CGIAR piece](https://www.cgiar.org/news-events/news/can-we-trust-ai-to-generate-agricultural-extension-advisories); [TechRadar](https://www.techradar.com/pro/why-general-purpose-ai-falls-short-in-agriculture)
- RAG versus fine-tuning case study in agriculture. — [arXiv 2401.08406](https://arxiv.org/html/2401.08406v2) (title only from snippet; results not read)
- Kisan AI (arXiv 2605.00133): a multilingual web app pairing profit-aware Random Forest, a Prophet price forecaster and a chatbot (not voice). Kannada voice recommender (arXiv 2507.08832): Random Forest for suitability (98.5% reported) plus LSTM price forecasting, with ASR and TTS; preprint, not independently verified. — [arXiv 2605.00133](https://arxiv.org/html/2605.00133); [arXiv 2507.08832](https://arxiv.org/html/2507.08832v1)
- Kissan-Dost (arXiv 2602.08593): conversational IoT assistant; 90-day, two-site pilot with five participants comparing baseline, dashboard-only and chatbot-only phases (dashboard use faded; chatbot used nearly daily); controlled tests on 99 sensor-grounded queries reached over 90% correctness with subsecond latency. Per-difficulty faithfulness figures I saw came from a third-party review and are not reproduced here. — [arXiv 2602.08593](https://arxiv.org/html/2602.08593v1)

### Inferences
- Most current evaluation is (a) exam-style or LLM-as-judge text quality, or (b) satisfaction and NPS. None measures whether a recommended crop or practice is agronomically feasible for the user's actual plot, or whether the farmer's outcome improved. A feasibility checker built from EcoCrop-like rules can double as an automatic safety metric for LLM advisory.
- Self-reported usage figures and "cost per farmer" claims are program-level evidence, and should be flagged as such in a report.
- Near-term LLM role in a crop recommender: explanation and interface layer on top of a verified recommender with a hard feasibility gate, rather than the recommender itself.

### Gaps
- No peer-reviewed independent evaluation of Farmer.Chat's agronomic accuracy found; figures are self-reported.
- Primary text for AgroLLM, DG-EVAL and AIEP was not opened (WebFetch blocked), so details of their retrieval, guardrails and metric definitions are unconfirmed.
- No identified benchmark for crop-recommendation feasibility or hallucination in recommendation (as opposed to Q&A).

---

## 5. Farmer-in-the-loop: preference elicitation, risk attitude, local knowledge, feedback loops, extension workflows, UX, trust and adoption

### Takeaway
The evidence consistently says trust and delivery channel matter as much as model quality. Farmers value AI most when an extension agent or local entrepreneur mediates, voice helps low-literacy users, and risk preferences are heterogeneous and unstable, so a recommender should elicit and track them rather than assume a profit-maximising farmer. Rigorous outcome evidence for digital advisory is positive but modest.

### Cited Findings
- Meta-analysis (Fabregas, Kremer and Schilbach): digital information provision raised yields by about 4% and the odds of adopting recommended inputs by about 22%; effects modest in absolute terms but large relative to delivery cost. — [CGIAR/ageconsearch results](https://cgspace.cgiar.org/server/api/core/bitstreams/86ed465e-b660-49cc-a116-76332bc0b555/content) (snippet-level attribution; verify)
- Nigeria RCT, site-specific nutrient recommendations (792 households): improved fertilizer management practices and maize yields without necessarily raising fertilizer use; small gains in net revenue. RiceAdvice RCT in Kano reported impacts on yields and profitability (as summarised by a secondary paper). — [PMC10859166 / related results](https://pmc.ncbi.nlm.nih.gov/articles/PMC10859166/) (snippet only)
- Registered trials with no results yet: Odisha mobile-delivered extension for rice; Uganda "Virtual Agronomist" AI-assisted advisory starting March 2026. — [AEA registry 8560](https://www.socialscienceregistry.org/trials/8560); [AEA registry 18049](https://www.socialscienceregistry.org/trials/18049)
- CIMMYT 2026 Tropentag abstract: across interviews in India, Sri Lanka, Kenya and Malawi, farmers value AI most when an extension agent or village-level woman entrepreneur mediates; extension officers sometimes certify AI advice they cannot verify, eroding trust. — [Tropentag 2026 abstract](https://www.tropentag.de/2026/abstracts/links/Krishna_HbU8vA4v.pdf)
- IFPRI: trust remains a key barrier to generative AI in extension; many tools are one-way expert advice lacking dialogic, peer-exchange qualities. — [IFPRI blog](https://www.ifpri.org/blog/grounding-ai-in-practice-what-extension-gets-wrong-what-extension-gets-right-and-what-ai-can-learn/); [IFPRI voice lessons from India](https://www.ifpri.org/blog/generative-ai-powered-voice-technology-in-agricultural-advisory-services-lessons-from-india/)
- Trust in conversational systems for new internet users: a five-user study with low text literacy found 2-3 attempts needed to complete a voice crop-information query, and low trust ratings whenever the bot failed to understand. — [arXiv 2111.13310](https://arxiv.org/pdf/2111.13310)
- Fieldwork reports trust as the most critical and difficult element for AI tools in this setting. — [NSF PAR 10309061](https://par.nsf.gov/servlets/purl/10309061)
- Risk and preference elicitation: self-reported risk attitude and Holt-Laury lottery correlate only weakly and risk preferences vary over time (Swiss study); lottery measures failed to predict real farming behaviour in one US study; risk-averse Danish farmers were less likely to adopt crop-change adaptation; a UK study found cropping patterns reflect objectives other than profit; a French choice-experiment study found heterogeneous crop-attribute preferences. — [ETH research collection](https://www.research-collection.ethz.ch/entities/publication/791b5519-a6d0-4c40-8d5a-35f146e454ef); [Mitig Adapt Strateg Glob Change s11027-023-10077-2](https://link.springer.com/article/10.1007/s11027-023-10077-2); [JCU paper](https://researchonline.jcu.edu.au/44670/1/2158244013486491.full.pdf)
- Risk-aware guidance of crop management using bandit-style methods. — [arXiv 2210.04537](https://arxiv.org/pdf/2210.04537) (title only from snippet)
- Voice-first designs: Kannada voice crop recommender (ASR plus TTS) and AIEP's IVR/WhatsApp interfaces; ASR accuracy for Hindi, Telugu, Odia remains a bottleneck (see Q4). — [arXiv 2507.08832](https://arxiv.org/html/2507.08832v1); [arXiv 2601.11537](https://arxiv.org/html/2601.11537v1); [arXiv 2602.03868](https://arxiv.org/html/2602.03868)

### Inferences
- A farmer-in-the-loop crop recommender should (a) elicit a small set of preference parameters (risk tolerance, input budget, labour, market access, household food needs) with behaviourally anchored items rather than abstract lotteries, (b) keep them editable and re-elicit over seasons because stated risk is unstable, and (c) record accept/reject plus the reason as feedback.
- Local knowledge can enter as soft evidence, such as farmer-reported past crop outcomes on the plot, and as veto rules ("never plant X: no water in dry season"). Veto and acceptance data are also a source of labels beyond the Kaggle-style dataset.
- The extension officer is a design target, not a bystander: given the Tropentag finding about officers certifying advice they cannot check, show them the rule trace and envelope margin behind each recommendation so that they can verify and not merely endorse.
- Evaluation should combine (i) offline constraint and shift metrics, (ii) lab or field usability and trust measures with low-literacy and multilingual participants, and (iii) if feasible a small cluster-randomised pilot. Report effect sizes with expectations calibrated to the meta-analytic range (single-digit percent yield gain).

### Gaps
- No located CHI, CSCW or COMPASS paper specifically on a crop recommender with extension officers in the loop; the closest are Farmer.Chat and the AIEP report. A targeted search by title in the ACM DL (not reachable here) is needed.
- No located controlled comparison of voice versus text recommendations on trust or adoption outcomes.
- No identified study of preference elicitation inside a crop-recommendation system with ML, as opposed to survey economics of risk attitudes.
- Kisan-Dost's pilot has five participants; the evidence base for trust effects is mostly qualitative or self-reported.

---

## 6. Open gaps and concrete, separable paper ideas, with target venues

### Takeaway
Three separable papers follow directly from the evidence gaps: (A) a constraint-violation metric and benchmark with knowledge-injection comparison under spatial shift, (B) a provenance-grounded prior (EcoCrop-derived versus hand-set) with a priors-sensitivity study, and (C) a farmer/extension-officer-in-the-loop evaluation of the rule-traced recommender. Venues below are my suggestions from the field's usual outlets and sources named in the brief, not verified calls for papers.

### Cited Findings
- Gap evidence supporting the ideas: spatial CV is rarely used in crop-recommendation studies and performance drops sharply when it is (AUC 0.89 to about 0.55-0.62 in one reviewed study). — [openreview d98322](https://openreview.net/pdf/d98322f420352d30dbbcfdf98214588321c045ba.pdf) (attribution not fully verified)
- No crop-recommendation paper with LTN, semantic loss, PSL or monotone-GBDT plus shifted evaluation was located (see Q2).
- No constraint-violation metric in crop recommendation was located (see Q3).
- Digital-advisory outcome evidence is modest, and trust depends on human mediation (see Q5).

### Inferences
**Paper A: "Do agronomic constraints help where it matters? Knowledge injection for crop recommendation under spatial and data-scarcity shift"**
- Design: build the dataset or use public data with region labels; leave-region-out (and leave-year-out if available) splits; few-shot per-crop subsets (e.g. 5, 10, 25, 100 examples per crop) and rare-crop recall. Compare: baseline GBDT/NN; envelope features from EcoCrop (via Recocrop); monotone or shape-constrained GBDT; soft penalty or semantic-loss variant; hard feasibility mask; distillation from rule teacher. Controls: shuffled-prior and perturbed-prior. Metrics: top-1/top-k accuracy, macro-F1, hard-violation rate, soft-violation severity, feasible-recall, calibration; paired bootstrap or block-bootstrap over regions.
- Hypothesis to test honestly: no gain on IID, gain on shifted and scarce regimes, zero hard violations with the mask at small accuracy cost.
- Venues (suggested): Computers and Electronics in Agriculture; Knowledge-Based Systems; a workshop on AI for agriculture or climate (e.g. at NeurIPS/ICLR; names unverified for the coming cycle).

**Paper B: "Where do crop-feature priors come from? Provenance, sensitivity and the cost of arbitrary priors"**
- Design: construct priors three ways (hand-set 0-1 table; EcoCrop-trapezoid-derived; agronomist-elicited with a documented protocol and inter-rater agreement); quantify downstream sensitivity (rank stability, accuracy, violation rate) under controlled perturbation; audit the label-violation rate in public crop-recommendation data against EcoCrop envelopes; release the prior table in an open, versioned, machine-readable form (and a CSV export of the Recocrop parameters, noting its licence status must be checked).
- Venues (suggested): Semantic Web Journal or Journal of Web Semantics (if the resource is packaged as an ontology/KG with SKOS/OWL mapping to AGROVOC and Crop Ontology); Data in Brief or Scientific Data for the resource; Environmental Modelling and Software for the sensitivity side.

**Paper C: "Rule-traced recommendations with farmers and extension officers: a mixed-methods evaluation"**
- Design: within-subject or cluster-randomised comparison of (1) plain recommendation, (2) recommendation plus rule trace and feasibility margins, delivered in local language by voice and text, with extension officers as intermediaries. Outcomes: comprehension (teach-back), calibrated trust (agreement with advice when correct versus when deliberately infeasible seeded items), decision quality against an agronomist panel, willingness to act, and usability measures; elicit risk and budget preferences with behaviourally anchored items and track their change. Ethics: IRB, consent suited to low literacy, no real-harm seeded errors in field settings (use hypothetical plots for seeded-error trials). Start with a small usability study, then a limited pilot, and register outcomes; calibrate expectations to the roughly 4% yield / 22% adoption meta-analytic range.
- Venues (suggested): ACM COMPASS, CHI or CSCW (the brief names these); Computers and Electronics in Agriculture for a more applied version.

**Cross-cutting recommendations**
- Report violation rate as a first-class metric next to accuracy in all three.
- Include the LLM only as an explanation/interface layer behind a hard feasibility gate; evaluate it with a fact-verification protocol in the style of DG-EVAL on a small expert-labelled set.

### Gaps
- I could not verify venue deadlines, scope or formats; all venues above are suggestions.
- Datasets with region labels and agronomist-validated suitability ground truth were not identified; building a small expert-labelled audit set is a prerequisite for Papers A and B.
- Licence terms of EcoCrop and Recocrop parameters for redistribution were not verified.
- Because full texts were not opened, a careful second pass over Farmer.Chat, AIEP, AgroLLM, DG-EVAL, the KGML review and the spatial-CV review is recommended once network access to arxiv.org, mdpi.com and ncbi.nlm.nih.gov is allowed.
