# Digital twins for crop and farm decision support (state of the art 2025-2026), with emphasis on crop recommendation

**Method and reliability caveat (read first).** All evidence below comes from WebSearch result summaries and snippets. WebFetch was blocked in this session (arxiv.org, ncbi.nlm.nih.gov and mdpi.com did not resolve), so NO full text was opened. Statements are limited to what the search results reported. Items I could not confirm are marked **[UNVERIFIED]**. Items that are my own reasoning are placed under "Inferences". About 14 search calls were made; coverage of the older seminal literature (crop-model coupling, DA) is secondary-source based.

---

## 1. Definitions and architectures of agricultural digital twins; authoritative surveys 2021-2026

### Takeaway
Reviews converge on a twin as a physical entity + virtual entity + a (bidirectional, near-real-time) link between them, and repeatedly report that most "agricultural digital twins" in the literature are conceptual, monitoring-only, or do not reach twin level. The anchor papers are Pylianidis et al. 2021 (CEA), Verdouw et al. 2021 (Agricultural Systems), Tagarakis et al. 2024 (Sensors), and a cluster of 2025-2026 reviews.

### Cited Findings
- Pylianidis, Osinga, Athanasiadis, "Introducing digital twins to agriculture", Computers and Electronics in Agriculture 184 (2021) 105942. Reviewed 2017-2020 literature, identified 28 use cases, compared them with other disciplines, and proposed a roadmap of use cases of growing complexity. Later papers describe the finding as: agricultural DTs were at a preliminary stage and described superficially. — [Wageningen repository](https://edepot.wur.nl/544863); search summary at [Typeset](https://typeset.io/papers/introducing-digital-twins-to-agriculture-22zuwgme1u)
- Pylianidis's 2023 Wageningen PhD thesis "Operationalizing digital twins in agriculture with machine learning" contains the above paper as chapter 2 (possibly useful for calibration/validation methodology; not read). — [Wageningen repository](https://edepot.wur.nl/544863) (as reported in search summary)
- Verdouw, Tekinerdogan, Beulens, Wolfert, "Digital twins in smart farming", Agricultural Systems 189 (2021). Defines the concept, develops a typology, and proposes a design/implementation framework: a control model based on a general systems approach plus an implementation model built on the IoT-A reference architecture; validated in five IoF2020 use cases (arable, dairy, greenhouse horticulture, organic vegetables, livestock). The abstract states DTs as a central means for farm management enable decoupling of physical flows from their planning and control. The four-type typology could not be confirmed from snippets. — [IDEAS/RePEc](https://ideas.repec.org/a/eee/agisys/v189y2021ics0308521x20309070.html)
- Tagarakis et al., "Digital Twins in Agriculture and Forestry: A Review", Sensors 24(10):3117 (May 2024). Scope: open-field agriculture, livestock, forestry; four research questions. Proposes a sector-specific working definition: a virtual representation of a physical system and its biotic and abiotic surroundings, which can be updated through information exchange with the physical system. Finding: many studies label themselves DTs but the level of digital representation often does not reach DT level, partly because agricultural/forestry environments are open systems without discrete boundaries; "a long way towards achieving full digital twin". — [Sensors / doi](https://doi.org/10.3390/s24103117); [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11125315/)
- Wang (2024), Electronics, reviews 70 papers covering reference architectures and open issues; reference architecture has at least three parts (physical entity, virtual entity, link). Another review distinguishes digital shadows from true twins, requiring synchronised real-time data and feedback. (Attribution of the "digital shadow" statement to a specific paper was not resolved in the snippet.) — [MDPI Electronics 13(11):2209](https://www.mdpi.com/2079-9292/13/11/2209/pdf)
- Awais et al. (May 2025), AgriEngineering: systematic review of 167 studies (2018-2025) on precision agriculture/smart farming, proposing a framework integrating IoT, UAVs, ML and remote sensing. — [AgriEngineering 7(5):137](https://www.mdpi.com/2624-7402/7/5/137)
- Melesse (Jan 2025), Heliyon: crop-monitoring-focused review comparing physics-based, agent-based, data-driven, hybrid and spatial DT modelling approaches; states DT technology in agriculture is still early-stage. — [Heliyon PDF](https://iris.unica.it/bitstream/11584/443525/1/1-s2.0-S2405844025005171-main_Heliyon.pdf)
- Zhang et al. (Apr 2025), Agriculture 15(9):903: broad review with layering/classification of DT systems and future directions. — [MDPI](https://mdpi.com/2077-0472/15/9/903)
- Critical review in Agriculture 16(12):1286 (2026): bibliometric search March 2025, screened 2016-2025 literature, 178 publications to full-text assessment; focuses on conceptual foundations, architectures and development constraints (authors not captured). — [MDPI](https://www.mdpi.com/2077-0472/16/12/1286)
- Ambreen et al. (Dec 2025), Scientific Inquiry and Review 9:4: AI-driven DTs for crop and livestock management; barriers = data integration, infrastructure, complexity. Lower-tier venue. — [JUMT](https://journals.umt.edu.pk/index.php/SIR/article/download/8095/4028?inline=1)
- Enhancing Smart Agriculture by Implementing Digital Twins: A Comprehensive Review (2023, PMC10459062): reports sensor data are hard to obtain, virtual-representation methods all have limitations, and agricultural DTs are costly. (Authors/journal not captured.) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10459062/)
- Greenhouse: "Digital Twins in greenhouse horticulture: A review" (Wageningen). — [WUR](https://research.wur.nl/en/publications/digital-twins-in-greenhouse-horticulture-a-review/) (title only seen)
- Rao and Neethirajan (2025), Sensors: PRISMA review of dairy DT architectures (122 studies 2010-2025). Livestock, outside crop scope. — [PMC12390163](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12390163/)
- Operational/institutional example: NASA's Agricultural Digital Twin pairs the Land Information System (LIS) hydrology with DSSAT, simulating e.g. a corn variety's response to Iowa drought; NASA describes it as decision support, not a tool that tells farmers which crop to plant. — [NASA ESTO](https://esto.nasa.gov/nasa-agricultural-digital-twin-will-help-farmers-improve-crop-yield-forecasts/); related USDA-ARS project coupling APEX/DSSAT with LIS: [ARS](https://www.ars.usda.gov/research/project?accnNo=445679)
- Other DT-adjacent items seen but not examined: "Using I4.0 digital twins in agriculture" ([arXiv 2301.09682](https://arxiv.org/pdf/2301.09682)); "From Digital Twins to Digital Twin Prototypes" ([arXiv 2401.07985](https://arxiv.org/pdf/2401.07985)); Digital Twin Prototypes for smart-farming integration testing ([arXiv 2311.05748](https://arxiv.org/pdf/2311.05748)).

### Inferences
- A credible-twin checklist can be assembled from the reviews: (i) identifiable physical counterpart (field/plot/farm), (ii) state-bearing virtual model (mechanistic or hybrid, not only a lookup/ML regressor), (iii) data-driven synchronisation (assimilation or recalibration from sensors/RS), (iv) feedback/decision loop (what-if scenarios or control), (v) quantified uncertainty and validation. A dashboard fails (ii)/(iv); an offline simulator fails (i)/(iii); a static ML classifier on tabular data fails nearly all.
- Under Tagarakis' and Pylianidis' findings, a crop recommender that sits on simulated tabular data would be at best a "digital model" (no live link) and should not be called a twin without a defined sync mechanism.

### Gaps
- Exact four-type typology of Verdouw et al. and Pylianidis's roadmap levels not confirmed (full texts not opened).
- Authors/venue details for the 2026 Agriculture critical review and the PMC10459062 review not captured.
- No agriculture-specific ISO 23247-style standard or consensus definition was found; not searched exhaustively.

---

## 2. Coupling crop process models with ML, data assimilation, remote sensing, IoT; hybrid/physics-informed approaches

### Takeaway
Data assimilation of RS-derived LAI (and soil moisture) into WOFOST-type models with EnKF is the mature, best-documented "twin-like" sync mechanism; hybrid ML approaches are moving from emulators/feature-generation toward end-to-end differentiable crop models (NeuralCrop, AgriPINN) and PINNs for soil water. I found no live end-to-end DSSAT/APSIM + IoT + assimilation twin.

### Cited Findings
- Data assimilation (DA) reviews: Jin et al. 2018, "A review of data assimilation of remote sensing and crop models", Eur. J. Agronomy 92:141-152; a 2019 Agricultural and Forest Meteorology review "Assimilation of remote sensing into crop growth models: Current status and perspectives" (focus on selection criteria and performance challenges; authors not captured). — [UCL repository PDF](https://discovery-pp.ucl.ac.uk/id/eprint/10077870/7/1-s2.0-S0168192319302175-main.pdf); search summary
- Seminal: de Wit and van Diepen (2007), "Crop model data assimilation with the Ensemble Kalman filter for improving regional crop yield forecasts", Agric. and Forest Meteorology; Pauwels et al. (2007) coupled WOFOST with a hydrology model and assimilated LAI and soil moisture with an EnKF. — [KU Leuven PDF](https://lirias.kuleuven.be/bitstream/123456789/526376/3/WRR_Pauwelsetal07_hydrocrop.pdf); [TU Delft repository](https://repository.tudelft.nl/file/File_eb2621ef-0f6d-4a3f-90ad-c45a4fa5a954)
- Sentinel-1/2 joint assimilation of LAI and soil moisture into WOFOST for winter wheat yield; Landsat/MODIS LAI assimilation into WOFOST also reported (details not captured). — [Sensors 19(14):3161](https://doi.org/10.3390/s19143161) (title seen via search)
- Ensemble design matters: performance of Monte-Carlo DA depends strongly on which variables are perturbed. — [Agronomy 10(3):446](https://www.mdpi.com/2073-4395/10/3/446)
- Applied case: Kalman-filter state correction with Sentinel-2 LAI and Planet soil moisture on a 1 ha potato field; assimilation moved the yield estimate closer to measured. — [WUR edepot 638921](https://edepot.wur.nl/638921). Maize/soybean WOFOST study: LAI assimilation improved yield, especially with in-situ LAI. — [CEUR Vol-3930 paper14](https://ceur-ws.org/Vol-3930/paper14.pdf)
- PCSE: Python Crop Simulation Environment, implements WOFOST (7.3 and 8.1 with PCSE 6.0; 8.1 has full crop N dynamics), LINGRA, LINTUL3; formerly PyWOFOST; separates parameters, rates and states; EUPL licence; WOFOST used operationally in the MARS crop yield forecasting system. This makes PCSE the natural open engine for state-update/EnKF experiments. — [PCSE docs](https://pcse.readthedocs.io/); [background](https://pcse.readthedocs.io/en/5.5.1/pcse_intro.html)
- DSSAT: standalone Cropping System Model released via IBSNAT (1989) for comparing options; used by NASA/USDA with LIS. — [UGA news](https://newswire.caes.uga.edu/story/8647/decision-support-system-for-agrotechnology-transfer.html); [NASA ESTO](https://esto.nasa.gov/nasa-agricultural-digital-twin-will-help-farmers-improve-crop-yield-forecasts/)
- Hybrid taxonomy: 2025 systematic review (arXiv 2504.16141) splits hybrid process-based/DL into DL-informed PBMs and PBM-informed DL; reports hybrids generally outperform PBM-only and DL-only and generalise better to unseen locations; also argues differentiability is under-exploited in crop modelling. — [arXiv 2504.16141](https://arxiv.org/pdf/2504.16141)
- Earlier integration patterns (2022 review): (1) crop-model outputs as features, (2) ML to estimate missing model inputs, (3) ML meta-models/emulators for speed. Wageningen-linked "ML vs crop growth models: an ally, not a rival". — [WUR edepot 587049](https://edepot.wur.nl/587049)
- NeuralCrop (arXiv 2512.20177): differentiable hybrid built on LPJmL; ML components trained end-to-end; first trained to emulate the process model then fine-tuned on observations; reported robust under unseen conditions where pure ML degrades. — [arXiv 2512.20177v2](https://arxiv.org/pdf/2512.20177v2)
- AgriPINN (arXiv 2601.16045): LINTUL5 crop-growth ODE as soft constraint; claimed ~8x faster inference than LINTUL5 and up to 43% RMSE reduction vs DL baselines (alphaxiv summary; unreviewed preprint). — [arXiv 2601.16045](https://arxiv.org/pdf/2601.16045)
- KGML: Remote Sensing of Environment 2023 paper coupling a GRU surrogate of the ecosys process model with data assimilation for crop yield ([NSF PAR](https://par.nsf.gov/servlets/purl/10481179)); Nature Communications KGML for agroecosystem carbon ([article](https://www.nature.com/articles/s41467-023-43860-5.pdf)); 2025 waterlogging transfer learning from APSIM into gridded crop models ([AGRIS](https://agris.fao.org/search/en/records/6798b935d6a63682f04507ca)).
- Process-based synthetic pretraining: potato yield CNN pretrained on crop-model-generated data then fine-tuned on observations. — [arXiv 2307.13466](https://arxiv.org/pdf/2307.13466)
- Soil-water PINNs: Bandai and Ghezzehei, HESS 26:4469 (2022), PINN for the Richards equation incl. layered soils via domain decomposition ([HESS](https://hess.copernicus.org/articles/26/4469/2022/)); Xie, Yao, Jiang, physics-constrained deep learning for root-zone soil moisture from few sensors ([arXiv 2403.08154](https://arxiv.org/pdf/2403.08154v1.pdf), attribution from search summary); EGU 2026 abstract claiming a PINN beats HYDRUS-1D on six years of German lysimeter data (conference abstract, not peer reviewed) ([EGU26-10088](https://meetingorganizer.copernicus.org/EGU26/EGU26-10088.html)).
- Soil-moisture data-driven twin SWIM² recalibrated twice weekly during irrigation trials. — [EGU25-4273](https://meetingorganizer.copernicus.org/EGU25/EGU25-4273.html)
- The search found no concrete DSSAT or APSIM + IoT + DA implementation combined in one live twin; DSSAT examples are NASA/USDA, sensor-assimilation examples use WOFOST.

### Inferences
- The lowest-risk, most defensible twin core for a small research group is PCSE/WOFOST (open, Python, state variables exposed) + EnKF over LAI/soil-moisture/biomass states + Sentinel-2 LAI (Sentinel-1 for soil moisture/biomass proxy) + station weather. DSSAT/APSIM are heavier to wrap for state-level assimilation (file-based I/O) unless using their Python interfaces (not verified).
- Differentiable/hybrid models matter for twins because they allow gradient-based parameter/state calibration, but NeuralCrop/AgriPINN are preprints (2025-2026) and not yet validated for crop choice.

### Gaps
- No verified coverage of APSIM, AquaCrop, STICS, ORYZA, CROPGRO coupling papers or 4DVar/particle-filter crop applications (not found in searches; need targeted queries). Landsat/MODIS-specific papers only named, not read.
- Quantified accuracy gains of DA for yield (e.g., % RMSE reduction) not captured.

---

## 3. Using a twin for crop recommendation (candidate-crop simulation, ensembles, risk-adjusted ranking, what-if)

### Takeaway
The needed ingredients exist separately (crop-model scenario evaluation, CVaR/risk-averse optimisation, probabilistic yield models), but I found no peer-reviewed system that ranks candidate crops with a calibrated, assimilation-updated process model and risk-adjusted scoring. Most "crop recommendation" literature is tabular ML. The single twin-plus-recommender paper found is an arXiv preprint.

### Cited Findings
- Banerjee, Mukherjee, Kamboj (2025), "Precision Agriculture Revolution: Integrating Digital Twins and Advanced Crop Recommendation for Optimal Yield", arXiv 2502.04054: pairs a crop recommendation model with a DT framework that simulates crop development scenarios for the recommended crops. Search summaries did not show a probabilistic output, a process model or real-field validation; full text not read. **[UNVERIFIED details]** — [arXiv 2502.04054](https://arxiv.org/pdf/2502.04054)
- Akhavizadegan, Ansarifar, Wang, "Risk-averse stochastic optimization for farm management practices and cultivar selection under uncertainty" (arXiv 2208.04840): evaluates each candidate decision by running the crop model under every weather scenario, uses CVaR (CVaR with tail parameter 1 = expected-value optimisation, 1/|S| = worst case), searches planting date, N amount/date, density, cultivar maturity by parallel Bayesian optimisation over 25 US Corn Belt locations. Cultivar/management, not across-crop choice. — [arXiv 2208.04840](https://arxiv.org/pdf/2208.04840)
- Sunflower phenotype optimisation under climate uncertainty using crop models (expected yield and CVaR as two objectives). — [arXiv 1509.05697](https://arxiv.org/pdf/1509.05697)
- Bandit-style sequential management guidance comparing CVaR with a yield-excess metric (2022). — [arXiv 2210.04537](https://ar5iv.labs.arxiv.org/html/2210.04537)
- CVaR planting-date/insurance optimisation using ENSO-phase scenarios (Florida case study); Liu et al. 2008 on crop insurance under climate variability. — [Stony Brook PDF](https://uryasev.ams.stonybrook.edu/wp-content/uploads/2011/12/CS_Crop_Insurance_PR_PEN_VaR_CVaR_Cardinality.pdf); [Academia](https://www.academia.edu/22770296/Optimizing_Crop_Insurance_under_Climate_Variability). Caveat: CVaR can be over-conservative ([arXiv 2004.02402](https://arxiv.org/pdf/2004.02402)).
- Patents (not peer reviewed) describe ML producing a yield probability distribution to recommend a crop and yield guarantee. — [USPTO 12052943](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12052943)
- Typical recommenders in the literature (2025 conference/journal papers) are ML on soil/weather features; none of the results reported farmer-facing evaluation or yield outcomes. — e.g. [SciTePress 2025](https://scitepress.org/publishedPapers/2025/138908/pdf/index.html); [SciTePress 2025b](https://scitepress.org/publishedPapers/2025/139072/pdf/index.html)
- Hybrid surrogate-in-the-loop evidence: crop-model emulators/meta-models are an established integration pattern that would allow thousands of scenario runs ([WUR edepot 587049](https://edepot.wur.nl/587049)).

### Inferences
- A credible recommender-twin pipeline: for each (field, candidate crop, sowing date, cultivar), run an ensemble of (weather scenarios from historical resampling or seasonal forecasts) x (parameter posterior from calibration) x (initial-state ensemble from assimilation) -> yield/profit distribution -> rank by expected utility, CVaR, probability of failure, or stochastic dominance; add what-if for irrigation/N.
- This combination (across-crop ranking + DA-conditioned ensemble + risk metric) appears to be an uncovered niche in what I found, but absence in 2-3 searches is weak evidence; run a systematic search before claiming novelty.
- Crop models for 52 crops do not exist at equal fidelity (WOFOST/DSSAT/APSIM cover a limited list); a twin-driven recommender must restrict to crops with calibrated models or use an ML surrogate, which re-introduces data-quality problems.

### Gaps
- No farmer-evaluation or counterfactual-outcome evidence for any recommender.
- Whether arXiv 2502.04054 includes any process-model or validation component could not be verified.
- No evidence found on price/economic layers coupling to twin outputs (not searched).

---

## 4. Synthetic generators as seed twins: AgriField-Manipur and validity pitfalls

### Takeaway
A rule-plus-stochastic generator is a legitimate seed for pipeline development, stress-testing, and method comparison, but it is not a twin and cannot validate agronomic claims. Any model trained and tested on it can learn the generator's rules (circularity), so accuracy numbers are about recovering the generator, not the world.

### Cited Findings
- IEEE DataPort lists AgriField-Manipur (v2025.1) as a "realistic hybrid" data resource for smart farming/IoT/ML in the Manipur valley, with daily time series of temperature, humidity, soil moisture, soil pH, rainfall and district-level crop suitability parameters; DOI 10.21227/kbpa-7d35; author Elangbam Bony Kumar Singh (Manipur Institute of Technology). The 52-crop / 260-field counts and the "simulated, constraint-based" description were NOT confirmed from the listing snippet (they come from the assignment brief). — [IEEE DataPort](https://ieee-dataport.org/documents/agrifield-manipur-hybrid-smart-farming-dataset-valley-agriculture-v20251)
- Synthetic data are common in crop-recommendation work: a 2026 MDPI paper merged a Kaggle IoT-derived dataset with CTGAN synthetic rows and tested on both versions (leakage risk depends on split procedure, not seen). — [MDPI Eng. Proc. 82(1):95](https://mdpi.com/2673-4591/82/1/95)
- A Mendeley "Crop recommendation" dataset is itself CTGAN-generated from data collected from Tamil Nadu agricultural websites. — [Mendeley Data](https://data.mendeley.com/datasets/vynxnppr7j)
- Methodological critiques: a benchmarking study reports crop-recommendation studies share limitations including ad hoc model selection and no formal statistical validation, and used a locked test set excluded from K selection, training and hyperparameter tuning. (Paper identity not captured in snippet.) — [JNSPS](https://journal.nsps.org.ng/index.php/jnsps/article/download/3291/534/19325)
- General synthetic-data evaluation literature (details from search snippets only; **[UNVERIFIED]** since papers not opened): "Beyond TSTR" argues Train-on-Synthetic-Test-on-Real scores conflate class ratio with fidelity ([NeurIPS 2026 listing](https://neurips.cc/virtual/2026/178256)); rule-adhering synthetic data evaluated with TSTR ([arXiv 2209.06679](https://arxiv.org/pdf/2209.06679)); independent rule-auditing of real vs synthetic data ([ACL 2026](https://aclanthology.org/2026.acl-long.1995.pdf)); survey on tabular generation evaluation ([arXiv 2503.05954](https://arxiv.org/pdf/2503.05954)).

### Inferences
- Legitimate uses: (a) unit/integration testing and ablations of a twin pipeline with known ground truth (the generator IS the ground truth, so identifiability of parameters and DA convergence can be tested); (b) controlled benchmarking of recommender or uncertainty methods where the data-generating process is known (e.g., recover true optimal crop); (c) privacy-safe demos; (d) pretraining/warm-start followed by fine-tuning on real data (cf. potato pretraining study, arXiv 2307.13466).
- Pitfalls: (1) circularity - if labels (crop suitability) are rule outputs, a classifier learns the rule table, so 99% accuracy shows nothing; (2) constraint-derived features are near-deterministic, causing leakage across fields/days (random splits over daily records of the same field inflate scores; use leave-field-out and leave-district-out); (3) distributional realism untested vs real Manipur observations (no ground truth, no real-world dependence structure, weather-yield correlations as encoded by the author); (4) autocorrelation in daily series; (5) reviewer perception - use the word "synthetic benchmark" not "digital twin dataset".
- Mitigations: report generator rules in the paper; hold out rule perturbations (train on generator version A, test on version B with changed thresholds); add noise/misspecification robustness experiments; compare against an independent process model (WOFOST/PCSE) and any real station/yield statistics; use a rule-extraction audit to show what the model learned.

### Gaps
- Could not verify AgriField-Manipur's generator construction, counts, or any peer-reviewed paper describing/validating it.
- No agricultural-specific paper on circularity of rule-based synthetic crop data was found; arguments above are general.

---

## 5. Validation of twins: fidelity metrics, calibration, reviewer expectations

### Takeaway
No consolidated standard of fidelity metrics for agricultural twins was found; practice is borrowed from crop modelling (RMSE/NRMSE/R2/bias against field trials) plus DA-specific checks. Reviews criticise superficial description and lack of validation, which is exactly what reviewers will probe.

### Cited Findings
- Frontiers in Plant Science 2026 modular twin for controlled-environment agriculture: maximum-likelihood calibration; RMSE 0.221 g, NRMSE 6.62% - but evaluated on synthetic data from a known parameter set, not field trials. — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2026.1864757/full)
- SWIM² soil-moisture twin: recalibrated twice weekly during irrigation trials (continuous recalibration as sync). — [EGU25-4273](https://meetingorganizer.copernicus.org/EGU25/EGU25-4273.html)
- Penn State digital-twin-driven sim2real strawberry work reports F1 0.92/0.81 and 1.4 mm sizing error (R2 0.92) vs caliper, and checked twin topography/texture realism (vision, not crop growth). — [Penn State](https://pure.psu.edu/en/publications/from-simulation-to-field-validation-a-digital-twin-driven-sim2rea/)
- Reviews attribute slow adoption to superficial DT descriptions (Pylianidis 2021, via secondary sources) and note most deployments are conceptual/experimental (Tagarakis 2024). — see Q1 citations.
- Locked-test-set, leakage-free protocol example in crop recommendation benchmarking. — [JNSPS](https://journal.nsps.org.ng/index.php/jnsps/article/download/3291/534/19325)

### Inferences
- Reviewer-expected evidence for a twin claim (my synthesis): (1) calibration vs independent multi-season, multi-site field-trial data with out-of-sample years (leave-one-season-out); (2) state-level fidelity (LAI, biomass, soil water trajectories), not only end-of-season yield; (3) probabilistic calibration of ensembles (CRPS, rank histogram/PIT, spread-skill, reliability of exceedance probabilities); (4) DA ablation (open loop vs assimilated; innovation statistics); (5) decision-level metrics for recommenders (regret vs oracle crop, rank correlation, top-k hit, realised profit vs baselines) and sensitivity to weather scenario sets; (6) latency/sync-lag and sensor-failure robustness for the "live" claim.
- Synthetic-only validation should be labelled verification (does code recover known truth), not validation (does it match reality).

### Gaps
- No agriculture-specific guideline for twin fidelity metrics found; need a targeted search (e.g., ISO 23247, "sim-to-real gap crop model", Pylianidis thesis).
- Reviewer expectations at specific journals (CEA, Agricultural Systems) are my inference, not sourced.

---

## 6. Open gaps and concrete paper ideas with venues

### Takeaway
The clearest gaps: (a) no validated across-crop recommender driven by a data-assimilated process-model ensemble with risk metrics; (b) no honest benchmark methodology for synthetic crop-recommendation datasets; (c) no standard twin-fidelity/maturity protocol. Three separable papers follow.

### Cited Findings (supporting the gaps)
- Twins in agriculture: mostly conceptual, early stage, few validated — [Tagarakis 2024](https://doi.org/10.3390/s24103117); [Melesse 2025](https://iris.unica.it/bitstream/11584/443525/1/1-s2.0-S2405844025005171-main_Heliyon.pdf); [Pylianidis 2021](https://edepot.wur.nl/544863)
- Risk-averse crop-model-in-the-loop decision exists for cultivar/management but not across-crop choice — [arXiv 2208.04840](https://arxiv.org/pdf/2208.04840)
- Hybrid/differentiable crop models are new and mostly preprints — [arXiv 2504.16141](https://arxiv.org/pdf/2504.16141); [arXiv 2512.20177](https://arxiv.org/pdf/2512.20177v2); [arXiv 2601.16045](https://arxiv.org/pdf/2601.16045)
- Crop-recommendation ML literature lacks rigor/statistical validation and often uses synthetic (CTGAN) data — [JNSPS](https://journal.nsps.org.ng/index.php/jnsps/article/download/3291/534/19325); [Mendeley](https://data.mendeley.com/datasets/vynxnppr7j)

### Inferences (proposed papers; all designs are my proposals)
1. **Risk-aware crop ranking from a data-assimilated crop-model ensemble ("twin-in-the-loop recommender").**
   Design: PCSE/WOFOST for a small set (e.g., 4-6 crops that WOFOST supports with published parameters, e.g., wheat, maize, rice, potato, soybean - check parameter availability in PCSE crop files) at 1-3 real regions with open weather (e.g., ERA5/station) and public yield statistics or trial data. Ensemble = weather resamples x parameter priors x EnKF-assimilated Sentinel-2 LAI. Output yield distribution per crop; rank by mean, CVaR, P(yield < threshold), stochastic dominance. Baselines: tabular ML recommender (Kaggle-style), climatology-only, open-loop model. Metrics: regret vs realised best crop, CRPS/PIT calibration, rank correlation, value of assimilation (open-loop vs DA) across lead times in-season. Contribution: first (as far as found) DA-conditioned across-crop risk ranking with decision-level evaluation. Target venues: Agricultural Systems; Computers and Electronics in Agriculture; Field Crops Research (if agronomic emphasis); Environmental Modelling and Software for the pipeline.
2. **A leakage-aware benchmark and audit protocol for synthetic crop-recommendation data (using AgriField-Manipur as the case study).**
   Design: Treat the generator as ground truth. Experiments: (i) random vs leave-field/leave-district/leave-season splits; (ii) rule-perturbation shift (train generator v A, test v B); (iii) rule-extraction audit (does the model recover the rule table); (iv) compare with real or process-model outputs for a subset; (v) TSTR/TRTS and fixed-evaluator metrics. Show how apparent accuracy collapses/changes. Contribution: methodology + recommendations for reporting synthetic-data results; also quantifies when synthetic seeds are useful (pretrain-then-fine-tune with small real data). Target venues: Computers and Electronics in Agriculture; Smart Agricultural Technology; Ecological Informatics; ML-in-agri workshops (e.g., NeurIPS/ICLR climate-and-ag workshops - venue specifics not verified).
3. **Twin maturity and fidelity protocol for crop-level digital twins, with a reproducible open-source reference implementation.**
   Design: define levels (model, shadow, twin, controlling twin) with testable criteria (sync, feedback, UQ, validation) based on Verdouw/Tagarakis/Pylianidis; implement a reference twin (PCSE + EnKF + Sentinel-2) and apply the protocol to it and to 10-20 published "agri DT" papers (re-scoring), reporting inter-rater agreement. Contribution: a rubric reviewers can use against relabelled dashboards/simulators. Target venues: Computers and Electronics in Agriculture (review/perspective), Biosystems Engineering, Agricultural Systems.
- Optional extension: differentiable hybrid (e.g., neural parameterisation of a WOFOST-like model) calibrated by gradient descent as the twin's engine; risky given preprint-stage methods.
- Realistic risk: access to field-trial/yield ground truth for Manipur is probably the binding constraint; design 1 may need to use a region with open data (not verified for any specific region).

### Gaps
- Novelty claims were not verified through a systematic literature search; absence in these searches is weak evidence.
- Venue acceptance criteria and special issues on digital twins (2026) not checked.
- No verified list of open field-trial datasets with state-level observations for validation.

---

## Source-quality notes
- Preprints (arXiv 2502.04054, 2512.20177, 2601.16045, 2504.16141) are not peer reviewed as far as I could confirm; patents are not validation evidence.
- "Beyond TSTR (NeurIPS 2026)" and "ACL 2026" items were seen only as search-result summaries; verify before citing.
- The search tool mixed secondary summaries with source pages; all numeric claims above are as reported in those summaries, not re-checked in full texts.
- Network note: arxiv.org, www.ncbi.nlm.nih.gov, www.mdpi.com were not reachable via WebFetch in this session; allowing them would let full texts of Tagarakis 2024, arXiv 2502.04054 and NeuralCrop be verified.
