# Decision factors for real crop recommendation beyond N, P, K, pH, temperature, humidity, rainfall (state of the literature, 2020-2026)

**Method and reliability statement (read first).** Research was done with web search only. Search returned abstract/snippet-level summaries. Direct page fetches failed because arxiv.org, mdpi.com and link.springer.com are not in the session's allowed network domains (they would need to be allowed in the session's network settings for full-text verification). Therefore: (a) every cited item below was *located in search results* and is described only at abstract/snippet level; (b) numbers (accuracies, percentages) are as reported by the source and were not verified against the full text; (c) items marked **[UNVERIFIED]** come from background knowledge or were not located, and must be checked before citation; (d) several located items are preprints/non-peer-reviewed (flagged). The search engine's summaries sometimes carried the wording of the sources; I kept only claims the summaries attributed to a specific source.

---

## 1. What do published crop-recommendation reviews say is missing (baseline problem statement)?

### Takeaway
Reviews and recent papers converge on the same critique: most recommenders are classifiers over a handful of soil-weather variables, are region-specific, generalise poorly, and ignore economics, deployment, and adoption. A few 2025-26 systems add price/profit features, but typically as one more classifier input, not as a decision problem.

### Cited Findings
- A CEUR-WS paper on crop recommendation systems names reliance on region-specific initiatives as a key limitation of the literature — [CEUR Vol-3992 p09](https://ceur-ws.org/Vol-3992/p09.pdf)
- An ensemble-ML survey argues most systems use narrow ML models, citing feature-independence assumptions, non-linearity, overfitting and poor cross-regional generalisation — [ensemble survey (conference submission docx, 2026; low-provenance)](https://submission-hk.aconf.org/hk/2026/05/paper_1197772_j4acw1drxwx2mrxh_v1.docx)
- Ommane et al. (Research Square preprint, Sept 2022), "Machine Learning based Recommender Systems for Crop Selection: A Systematic Literature Review", PRISMA protocol; literature matrix lists 44 crops with features such as rainfall, temperature, cost, soil, pH; notes expert consultation is slow/expensive — [Research Square rs-1224662](https://www.researchsquare.com/article/rs-1224662/latest.pdf) (preprint; check whether a peer-reviewed version exists)
- Mancer, Terrissa & Ayad, systematic review of crop recommendation for Agriculture 4.0 (ML + IoT integration, research gaps) — [CEUR Vol-3992](https://ceur-ws.org/Vol-3992/p09.pdf)
- "Crop recommendation in precision agriculture: a systematic literature review of methods, trends, and challenges" (Oladipe, African Scientific Reports, 2026) concludes scalable and explainable AI is needed — [ASR](https://asr.nsps.org.ng/index.php/asr/article/view/590)
- An Indian smart-crop-advisory review notes small geographic coverage and lack of discussion of deployment constraints (multilingual UI, offline use), and cites farmer perception/adoption work as a separate strand — [Atlantis Press PDF](https://www.atlantis-press.com/article/126025676.pdf)
- The widely used Kaggle "Crop Recommendation" dataset has 2,200 rows, 100 per crop for 22 crops, with N, P, K, temperature, humidity, pH, rainfall; one paper states it was obtained from a secondary source with unclear origin — [Springer s44230-024-00081-3 (search result)](https://link.springer.com/10.1007/s44230-024-00081-3), [IEEE DataPort](https://ieee-dataport.org/documents/crop-recommendation)
- A preprint on crop+fertilizer recommendation reports >99% accuracy for some ML models with no demonstration of transfer to new regions/farms — [Preprints.org 202503.0376](https://www.preprints.org/manuscript/202503.0376/v1) (preprint)
- A causal-inference paper evaluates digital agriculture recommendations (relevant to measuring real recommendation impact rather than classification accuracy) — [arXiv 2211.16938](https://arxiv.org/pdf/2211.16938) (located by title only; content not verified)

### Inferences
- Because the benchmark dataset has 100 balanced rows per crop and no location, price, season, or management field, accuracies near 99% measure separability of synthetic-looking feature clusters, not decision quality. (Inference; I did not find a published critique of this specific dataset — the search for one returned nothing.)
- The right evaluation unit is expected farm outcome (net return, risk, sustainability), not label accuracy against a "suitable crop" label.

### Gaps
- No located systematic review that explicitly audits economic/risk/temporal coverage of recommenders in a table; I could not read the full texts of the reviews above.
- No located critique of leakage/synthetic structure in the 22-crop Kaggle dataset.

---

## 2. Soil: lab tests vs sensors, SOC, texture, CEC, EC, micronutrients, Soil Health Card, SoilGrids/HWSD

### Takeaway
The soil layer a real recommender needs is a *deficiency/constraint* profile (S, Zn, B, acidity, SOC, texture/water holding) interpreted with agronomic thresholds and fertilizer-response rules, not raw NPK numbers. India's Soil Health Card (SHC) gives 12 parameters and region-level evidence of widespread Zn/B/S deficiency; SoilGrids offers gridded soil properties with quantified uncertainty where no lab test exists.

### Cited Findings
- SHC reports 12 parameters including S (secondary macro) and Zn, Fe, Cu, Mn, B (micro); fertilizer recommendations are generated from ICAR Soil Test-Crop Response (STCR) equations or State General Fertilizer Recommendations — [IES Arthapedia SHC](https://ies.gov.in/arthapedia/concept/soil-health-card-shc)
- Official statement tied to the 2017-19 SHC cycle: ~36.9% samples Zn-deficient, 31.3% B-deficient, 28.8% S-deficient (All-India) — [PIB document (Aug 2025)](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/aug/doc2025816613501.pdf) (as summarised by search; confirm figures in the PDF)
- A study of ~242,827 surface soil samples from 615 districts, 28 states, found widespread S and micronutrient deficiencies including multi-nutrient cases — [Scientific Reports s41598-021-99040-2](https://www.nature.com/articles/s41598-021-99040-2)
- Card validity: one government document says a card is issued once every 3 years, another says every 2 years (sources differ) — [IES Arthapedia](https://ies.gov.in/arthapedia/concept/soil-health-card-shc) vs [Parliament doc AU2544](https://eparlib.nic.in/bitstream/123456789/976182/1/AU2544.pdf)
- Assam government page notes follow-up on identified deficiencies needs more attention (SHC data exist but action lags) — [Assam Dir. Agri](https://diragri.assam.gov.in/node/92883)
- SoilGrids 2.0 (Poggio et al. 2021, SOIL 7:217-240): 250 m global maps from ~240,000 observations and >400 covariates; SOC, total N, coarse fragments, pH(water), CEC, bulk density, texture at six depths to 200 cm; uncertainty via quantile regression forests — [Copernicus SOIL](https://soil.copernicus.org/articles/7/217/2021/)
- Manipur: ~90% soils acidic (moderately-strongly acidic, humus-rich, low base saturation); valley soils low in available P and flood-prone; FYM+NPK boosted productivity — [Manipur Horticulture, Soil of Manipur](https://horticulture.mn.gov.in/soil-of-manipur/), [ICAR state profile](https://icar.org.in/en/node/17274)
- Manipur GIS+AHP suitability (AUC Geographica 2024): 57% (12,660 km2) of area suitable for agriculture; highly suitable land mostly Imphal valley; hills = 96% and 97% of unsuitable and permanently unsuitable land; relates to altitude, slope, soil quality and flood risk — [AUC Geographica](https://karolinum.cz/data/clanek/12654/Geogr_59_1_0093.pdf), DOI 10.14712/23361980.2024.6
- ICAR profile: jhum (shifting) cultivation, low fertilizer use, low HYV coverage, gall midge and blast are listed production constraints for Manipur — [ICAR](https://icar.org.in/en/node/17274)

### Inferences
- A recommender should take as inputs: acidity/lime requirement (critical in NE India), SOC, texture/water-holding, S/Zn/B status, drainage/flood-proneness, and use STCR/GFR-style response logic to output fertilizer cost per crop (feeds the economics layer).
- Where lab values are absent (most NE hill farms), SoilGrids/ISRIC priors with their uncertainty bands should propagate into the recommendation as uncertainty, not be treated as point measurements. (Accuracy of SoilGrids at Manipur hill scale was not located; likely poor given sparse training data — unverified.)

### Gaps
- Not located: sensor-vs-lab comparison literature (low-cost NPK sensors, EC/moisture probes); HWSD citation; micronutrient critical-limit tables; evidence quantifying how SoilGrids error propagates into crop choice. [UNVERIFIED: HWSD v2, FAO/IIASA; low-cost NPK sensor reliability concerns]

---

## 3. Climate and weather: seasonality, forecasts, ENSO/monsoon, CMIP6, extremes, data products

### Takeaway
Weather enters a real decision as a *forecast distribution over the coming season* (and sowing window), not a long-term mean. The best causal evidence (RCT in India) shows a monsoon-onset forecast changes area cultivated, inputs and crop choice and raises welfare; gridded rainfall products disagree materially over India, and IMD data are weak in Himalayan terrain.

### Cited Findings
- Burlig, Jina, Kelley, Lane, Sahai (NBER WP 32173, Feb 2024; updated Dec 2024): 250 villages randomised to control/forecast/insurance; forecast of monsoon onset given 4-6 weeks ahead; "bad news" farmers cut cultivated area and some inputs, "good news" farmers raised input spending; insurance raised investment but did not change crops; forecasts raised a welfare index by 0.06 SD — [NBER](https://www.nber.org/papers/w32173), [EPIC](https://epic.uchicago.edu/research/long-range-forecasts-as-climate-adaptation-experimental-evidence-from-developing-country-agriculture/)
- Earlier onset linked to higher yields for rice and cotton; later onset pushes toward lower-value subsistence crops — [UChicago EPIC](https://epic.uchicago.edu/?p=25691)
- ICRISAT/Rao et al. ENSO-rainfall-yield link and value of seasonal forecasts in semi-arid Andhra Pradesh; a related bio-economic model recommended fallowing much of the land under deficient rainfall and farmers agreed — [core.ac.uk 211015007](https://core.ac.uk/download/211015007.pdf), [core.ac.uk 219474615](https://core.ac.uk/download/219474615.pdf)
- 2026 arXiv decision-theory framework for designing monsoon-onset forecasts for heterogeneous farmers; notes IMD Kerala-onset forecast correlates poorly with onset elsewhere — [arXiv 2603.07893](https://arxiv.org/html/2603.07893) (preprint)
- IMD Mausam SANKALP platform integrates historical, real-time and forecast information for crop-centric decision support — [IMD SANKALP](https://mausam.imd.gov.in/imd_latest/contents/agromet/kalp/sankalp.pdf); WMO note on Indian farmers using forecasts to time sowing — [WMO](https://wmo.int/node/39104)
- Gridded rainfall vs IMD: CHIRPS and ERA5 outperform other satellite/reanalysis products on extremes while GPCC and MSWEP best capture extreme magnitude/duration/frequency (Atmospheric Research study) — [PMC11589684 / related](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589684); daily monsoon ranking APHRODITE > MSWEP > CHIRPS — [PMC11589684](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589684); a 2023 Remote Sensing study found CHIRPS and NASA POWER below, ERA5 and PERSIANN-CDR above, IMD mean 3.05 mm/day, with sub-regional variation — [MDPI Remote Sensing 15(13):3443](https://mdpi.com/2072-4292/15/13/3443); ERA5 best event detection in semi-arid Tamil Nadu — [Springer s00704-024-05191-3](https://link.springer.com/article/10.1007/s00704-024-05191-3)
- Quantile-mapped CHIRPS-to-IMD 0.05 deg dataset; hybrid products still biased; IMD has high uncertainty in Himalayan terrain owing to low station density — [PMC10762040](https://pmc.ncbi.nlm.nih.gov/articles/PMC10762040)
- District-level CMIP6-based yield projection for India using 8 GCMs — [Economics of Disasters and Climate Change 2025 (IDEAS record, search-located)](https://ideas.repec.org/a/spr/masfgc/v30y2025i3d10.1007_s11027-025-10205-0.html) (record identity inferred from search result; check)
- Sclerotinia rot in Indian mustard: weather-based risk models for early/timely/late sowing, validation R2 0.75-0.78, late-October sowing highest risk (up to 39.4%) — [Frontiers Plant Sci. 2025, 1650230](https://www.frontiersin.org/articles/10.3389/fpls.2025.1650230/full)

### Inferences
- Season (Kharif/Rabi/Zaid) must be a hard filter/index on the choice set, with sowing window and onset-date uncertainty as state variables. (No Kharif/Rabi-specific recommender paper was located in this search; the multi-criteria Rajasthan Kharif ranking in section 5 is the only seasonal example found.)
- Product choice matters: for NE India, using IMD/ERA5/CHIRPS interchangeably is risky given documented disagreement and sparse stations; the recommender should carry product ensemble spread.

### Gaps
- Not located: S2S/seasonal-forecast skill for NE India specifically; CMIP6 downscaling for Manipur; NASA POWER evaluation for NE hills; heat-stress and flood extreme-event models integrated in a recommender. [UNVERIFIED background: growing-degree-day phenology, ENSO teleconnection strength to NE India rainfall, which is known to be weaker/ambiguous]

---

## 4. Yield, yield gap, attainable yield, and "suitable" vs "most profitable"

### Takeaway
GAEZ (FAO/IIASA, v5 released 2025) provides crop-specific suitability classes and attainable yield for 52 crops at ~1 km, giving a physical upper bound and a yield-gap measure; a recommender should use expected *realised* yield (gap-adjusted, farm-specific) and then convert to net return.

### Cited Findings
- GAEZ v5 (2025): 30 arc-second (~1 km) key outputs; matches agroclimatic, soil, terrain data with crop requirements to estimate attainable yield for 52 crops; seven suitability classes; yield gap = attainable minus actual — [FAO GAEZ](https://www.fao.org/gaez), [FAO State of Land and Water 2025, annex](https://openknowledge.fao.org/server/api/core/bitstreams/889f7d6d-4d61-40eb-88f9-fddfc44bc817/content/state-of-the-worlds-land-and-water-resources-for-food-and-agriculture-2025-2025/annexes-1.html)
- Global 2001-2020 baseline: cereal yields slightly above 50% of attainable (gap ~2,200 kg/ha); roots/tubers about half of attainable; largest cereal gap in Africa — [FAO SOLAW 2025](https://openknowledge.fao.org/server/api/core/bitstreams/889f7d6d-4d61-40eb-88f9-fddfc44bc817/content/state-of-the-worlds-land-and-water-resources-for-food-and-agriculture-2025-2025/capitalizing-agribusinesses-supply-chain.html)
- Hybrid process-based + deep learning models outperform PBMs and DL alone in a crop dry-biomass case study (2025) — [arXiv 2504.16141](https://arxiv.org/html/2504.16141v1) (preprint)
- Conformal prediction proposed for calibrated yield-forecast intervals (2026) — surfaced in [arXiv 2501.07185 search group](https://arxiv.org/html/2501.07185v1) (the yield-conformal paper itself was not individually identified; weeding paper is 2501.07185)

### Inferences
- "Agronomically suitable" (GAEZ class, soil-weather match) and "most profitable" diverge whenever price, cost, labour, risk differ; the recommender should output a ranking by risk-adjusted net return conditional on suitability constraints.

### Gaps
- Not located: GAEZ validation for NE India hill agriculture; ICAR district yield-gap (frontline demonstration) datasets; crop-model (DSSAT/APSIM/WOFOST) calibration for Manipur crops. [UNVERIFIED: Global Yield Gap Atlas, Fischer et al. GAEZ v4 documentation — mentioned only in search summary, not independently located]

---

## 5. Economics: costs, MSP/price volatility, forecasting, net return, risk (CVaR/Markowitz), insurance, labour, market access

### Takeaway
Profit-aware recommenders exist but mostly bolt a price feature or forecast onto a classifier. Risk-aware crop planning (portfolio, CVaR) is a separate OR/agricultural-economics literature that has not been merged with ML recommenders; Indian mandi price forecasting (Agmarknet) is mature enough to supply inputs.

### Cited Findings
- Kisan AI (arXiv 2605.00133, 2026): Random Forest with market-price feature added to agronomic inputs, self-reported 99.3% accuracy, Prophet six-month price forecast, disease detection, 9-language chatbot using Claude API — [arXiv 2605.00133](https://arxiv.org/html/2605.00133) (preprint, self-reported)
- Hybrid framework for Karnataka (arXiv 2507.08832, 2025): Random Forest agronomic suitability (98.5% reported) + LSTM harvest-time price forecast, voice interface — [arXiv 2507.08832](https://arxiv.org/html/2507.08832v1) (preprint)
- Sam & D'Abreo (arXiv 2505.21201, 2025), "Crop recommendation with machine learning: leveraging environmental and economic factors": economic inputs include operational cost, fixed cost, total cost of cultivation, MSP; Random Forest with lag variables best — [arXiv 2505.21201](https://arxiv.org/pdf/2505.21201) (preprint)
- Agmarknet price forecasting: Manogna et al. 2025 (Sci. Rep., DOI 10.1038/s41598-025-05103-z) 23 commodities, daily wholesale prices Jan 2010-Jun 2024, deep learning handles volatility/nonlinearity — [PMC12215695](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12215695/); Paul et al. 2025 (Intell. Syst. Account. Finance Manag.) 19 commodities, 143 markets, 2010-2022, DL outperformed ML/stochastic — [IDEAS](https://ideas.repec.org/a/wly/isacfm/v32y2025i1ne70002.html); exogenous-variable models lowered error (Sci. Rep. 2024) — [DOAJ](https://doaj.org/article/3c3f82bed9ae413d868a2b0d8830f1de); groundnut DL benchmark Rajkot/Junagadh 2004-2024 — [ICAR JISAS](https://epubs.icar.org.in/index.php/JISAS/article/view/185933); daily mandi prices volatile, weakly autocorrelated, shaped by arrivals/seasonality/weather — [Research Square rs-11149500](https://www.researchsquare.com/article/rs-11149500) (preprint)
- Portfolio/risk: CVaR crop planting and insurance model (Stony Brook) — [Uryasev CS_Crop_Insurance](https://uryasev.ams.stonybrook.edu/wp-content/uploads/2011/12/CS_Crop_Insurance_PR_PEN_VaR_CVaR_Cardinality.pdf); KIT study using SSA price/yield fluctuations and Sharpe ratio for 1-, 3-, 5-crop mixes in South Korea — [KIT](https://publikationen.bibliothek.kit.edu/1000080669/6974258); 2025 MDPI Agriculture stochastic programming over 7 years with price/sales regressions — [IDEAS jagris v15 i16 p1736](https://ideas.repec.org/a/gam/jagris/v15y2025i16p1736-d1723023.html); small-farm portfolio-theory study finding risk-minimising portfolios become conservative with limited diversification — [Research Square rs-8533836](https://assets-eu.researchsquare.com/files/rs-8533836/v1/aa44cc8b4b97050ac99e95ed.html) (preprint); mean-expected-shortfall wheat variety mixes — [TAMU](https://animalscience.tamu.edu/?p=6516) (hosting page; authorship not verified)
- Risk-averse stochastic optimisation: Bayesian optimisation + CVaR with APSIM to choose cultivar and management under weather uncertainty — [arXiv 2208.04840](https://arxiv.org/abs/2208.04840)
- India: MSP effectively limited mainly to rice and wheat; in 2017-18 prices of several pulses/oilseeds fell below MSP; risk-averse households choose low-return enterprises — [ProQuest 2534620710](https://www.proquest.com/docview/2534620710); PMFBY insured sums tied to MSP-based value for MSP crops, farm-gate price otherwise — [Vision IAS PMFBY](https://visionias.in/current-affairs/schemes/ministry-of-agriculture-farmers-welfare/pradhan-mantri-fasal-bima-yojana-pmfby) (secondary source); PMFBY issues: delayed crop-cutting experiments, delayed claims — [The Wire](https://thewire.in/agriculture/india-needs-to-make-crop-insurance-work-for-its-farmers); enrolment claim of ~50% voluntary non-loanee enrolment is from promotional 2026 government material — [PIB 2026 doc](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/aug/doc_9735_20260829_18493301.pdf), conflicting with "small percentage enrol regularly" in other sources
- 2025 Springer paper asking whether crop insurance affects crop-diversification preference in India (findings not seen) — [IDEAS](https://ideas.repec.org/a/spr/masfgc/v30y2025i3d10.1007_s11027-025-10205-0.html) (identity uncertain)
- Insurance vs forecast in India RCT: insurance changed investment but not crop choice — [NBER w32173](https://www.nber.org/papers/w32173)

### Inferences
- Net return per crop = E[yield | forecast, soil, management] x E[price at harvest] - cost (seed, fertilizer from STCR, labour, irrigation) +/- MSP/insurance floor; recommendation should present the return distribution and tail risk, not a point class.
- MSP/PMFBY alter the payoff distribution for specific crops (floor on price or yield), so they are decision parameters, not background facts.

### Gaps
- No located paper implementing mean-CVaR with Agmarknet-based price distributions plus crop-model yields at smallholder scale for NE India. Cost-of-cultivation open datasets (CACP) and labour/market-access data for Manipur not located. [UNVERIFIED: CACP cost of cultivation reports, FAOSTAT price series, e-NAM coverage in Manipur]

---

## 6. Sustainability: water, irrigation, N/fertilizer emissions, carbon, biodiversity, soil health

### Takeaway
Multi-criteria and optimisation studies include water footprint and environmental criteria, but they are regional planning tools (country/basin scale), not farm-level recommenders.

### Cited Findings
- Integrated MCDM crop-mix optimisation using total water footprint, Shannon equitability, total output and downside yield variation (country level) — [PubMed 31838415](https://www.pubmed.gov/31838415/)
- NW China crop-mix optimisation combining suitability, competitiveness, intercropping with water consumption and productivity — [WUR edepot 659700](https://edepot.wur.nl/659700)
- Greek farm-level decision-support model for crop plan under gross-profit and water-use objectives; one case improved gross profit only ~0.09% while shifting toward cotton — [CEUR Vol-3930 paper25](https://ceur-ws.org/Vol-3930/paper25.pdf)
- Kharif crop ranking in Rajasthan with TOPSIS, VIKOR, Exprom2 on area, yield, cost and price; pearl millet ranked best — [DOAJ Agronomy Apr 2020](https://doaj.org/article/b789d4f1025e44f8b46774083c964884)
- DEA + ELECTRE IV sustainability ranking of horticultural crops incl. carbon footprint — [Renewable Agriculture and Food Systems](https://resolve.cambridge.org/core/journals/renewable-agriculture-and-food-systems/article/multicriteria-sustainability-performance-assessment-of-horticultural-crops-using-dea-and-electre-iv-methods/1132E93329EA688861590C27AA8368CF)
- Australian land-use multi-objective model under future climate (2025): higher-value crops may maximise regional economic benefit at comparable water use — [MDPI Agriculture 15(20):2133](https://www.mdpi.com/2077-0472/15/20/2133)
- Iran water-energy-food nexus MOGWO-3D with IPCC AR6 projections (2026) — [AGRIS record](https://agris.fao.org/search/ru/records/6943cde6f2f3b97244079f25); multiobjective irrigation water allocation (farm income, groundwater sustainability, environmental flows), arXiv 2601.19746 — [arXiv](https://arxiv.org/html/2601.19746v1) (preprint)
- Integrated prediction + multi-objective optimisation under climate and carbon-market conditions (Agriculture 16(11):1163) — [MDPI](https://www.mdpi.com/2077-0472/16/11/1163) (abstract-level)
- Explainable multi-objective crop recommender (IRJET 2026): top-5 crops over yield potential, water efficiency, economic return, environmental impact; weighted-sum + SHAP/LIME — [Issuu IRJET](https://issuu.com/irjet/docs/explainable_multi-objective_crop_recommendation_a) (low-rigour venue; verify)

### Inferences
- NE India rainfed hills make water footprint less binding than soil erosion, acidity, and jhum cycle length; sustainability criteria should be context-weighted (erosion/slope, SOC trajectory) rather than imported from irrigated-plain studies.

### Gaps
- Not located: N2O/GHG emission-factor integration in a recommender; biodiversity indicators; soil-health trajectory models (e.g., RothC/Century) linked to crop choice. [UNVERIFIED]

---

## 7. Temporal planning: rotations, intercropping, legume residuals, sequential decisions (MDP/RL/bandits)

### Takeaway
Rotation optimisation has an RL/optimisation literature with open simulators (CyclesGym, WOFOSTGym) and a 2026 review, but sample inefficiency and constraint handling remain open; recommenders for one season ignore carry-over effects.

### Cited Findings
- CyclesGym (NeurIPS 2022): RL environment on the multi-year multi-crop Cycles model with nitrogen-fertilisation and crop-planning case studies — [NeurIPS poster](https://neurips.cc/virtual/2022/poster/55732)
- CropGym (2021) and Kallenberg et al. (Environmental Data Science): RL for weekly nitrogen decisions on PCSE, near-optimal vs expert practice — [Cambridge](https://www.cambridge.org/core/product/358749FAFAA4990B1448DAB7F48D641C), [arXiv 2104.04326](https://arxiv.org/abs/2104.04326v2)
- WOFOSTGym (2025): 23 annual + 2 perennial crops, multi-year multi-crop multi-farm, framed as POMDP — [arXiv 2502.19308](https://arxiv.org/html/2502.19308v2); comparative DRL study for crop production management — [arXiv 2411.04106](https://arxiv.org/html/2411.04106v1)
- TU Wien: model-based RL + symbolic planning for organic rotations (Wagner 2024 thesis) — [TU Wien](https://repositum.tuwien.at/bitstream/20.500.12708/197369/1/Wagner%20Magnus%20-%202024%20-%20Crop%20rotation%20optimization%20for%20organic%20farming%20systems%20by...pdf); DQN rotation planner using successor-crop suitability matrices, NDVI, contribution margin, N demand, judged realistic by experts — [TU Wien handle](https://repositum.tuwien.at/handle/20.500.12708/188009)
- Dong & Liu (2026), Advances in Resources Research 6(4):3489-3523: "data-model-decision" framework; process-based, data-driven, hybrid modelling; multi-objective optimisation and RL for yield/economics/soil health — [J-STAGE](https://www.jstage.jst.go.jp/article/arr/6/4/6_3489/_article); Yang & Yang (Resources Data Journal 2026) on AI-driven rotation design with soil microbiomes — [J-STAGE](https://www.jstage.jst.go.jp/article/rdj/5/0/5_457/_article/-char/ja)
- Legume residual effects: Kumar Rao & Rupela 1998 review (IGP, rice-wheat systems) — [ICRISAT OAR](https://oar.icrisat.org:443/6780/1/FactorsAffectingBiological...Plain_82-104_1998.pdf); Kakraliya et al. 2018 chapter "Nitrogen and Legumes: A Meta-analysis" — [ResearchGate](https://researchgate.net/profile/Sandeep-Sihag/publication/326227137_Nitrogen_and_Legumes_A_Meta-analysis/links/5b44ca31458515b4f66018aa/Nitrogen-and-Legumes-A-Meta-analysis.pdf) (numbers not seen); 2025 Frontiers trials of summer legumes before kharif rice show effects on soil nutrients and NUE — [Frontiers fsufs.2025.1535162](https://www.frontiersin.org/articles/10.3389/fsufs.2025.1535162/full) (single-site)
- Chickpea can fix at least 80% of its N need; IGP-specific information "very scanty" — [ICRISAT/core.ac.uk 211008881](https://core.ac.uk/download/211008881.pdf) (as summarised; attribution to Saraf et al. from search summary)

### Inferences
- A season-by-season MDP over crop, with state = (SOC/N pool, disease inoculum proxy, last crops, cash/credit), and reward = risk-adjusted net return, is the natural formulation; contextual bandits are a lightweight alternative when only farmer feedback (not simulators) is available. No located paper applies bandits to crop choice (searched only indirectly) — treat as a gap.

### Gaps
- No pooled quantitative residual-N credit for pulses after rice in India located; no located work on pest/disease carry-over in rotation optimisers; intercropping/jhum-cycle optimisation for NE India not located.

---

## 8. Pest/disease and phenology (sowing windows)

### Takeaway
Weather-based disease risk models by sowing date exist for individual crop-pathogen pairs; no located recommender combines them with sowing-window optimisation and climate projections.

### Cited Findings
- Sclerotinia rot of mustard by sowing window (see section 3) — [Frontiers 2025](https://www.frontiersin.org/articles/10.3389/fpls.2025.1650230/full)
- Manipur-specific pests: gall midge and blast in rice are noted production constraints — [ICAR](https://icar.org.in/en/node/17274)
- Kisan AI includes an image-based disease detection module (detection, not risk-conditioned crop choice) — [arXiv 2605.00133](https://arxiv.org/html/2605.00133)

### Inferences
- Disease/pest pressure could enter as a yield-loss multiplier distribution conditioned on sowing date and seasonal weather forecast.

### Gaps
- The search did not find any study linking CMIP6-based future pest/disease risk to optimised sowing windows. No growing-degree-day phenology work was located in this session. [UNVERIFIED background]

---

## 9. Best published systems that integrate several factors, and what they lack

All entries below are **abstract/snippet-level**; none could be read in full.

| # | System (source) | Factors beyond NPK/pH/weather | Lacks |
|---|---|---|---|
| 1 | Kisan AI, arXiv 2605.00133 (2026, preprint) | market price feature, 6-mo Prophet price forecast, disease detection, multilingual chatbot | cost model, risk, rotation, uncertainty; self-reported 99.3% accuracy on a classifier; no field validation |
| 2 | Karnataka hybrid RF+LSTM, arXiv 2507.08832 (2025) | harvest-time price forecast, voice interface | cost, risk, sustainability, temporal planning |
| 3 | Sam & D'Abreo, arXiv 2505.21201 (2025) | operational/fixed/total cost, MSP, lag variables | risk, forecast uncertainty, rotation, water/sustainability |
| 4 | Explainable multi-objective recommender, IRJET (2026) | yield potential, water efficiency, economic return, environmental impact, SHAP/LIME | weighted-sum with fixed weights; rigour unknown; no uncertainty/rotation |
| 5 | Crop recommendation with uncertainty quantification (UTS, entropy-based) | probabilistic confidence | no economics/sets; [UTS repository PDF](https://opus.lib.uts.edu.au/bitstream/10453/195230/2/An%20approach%20for%20crop%20recommendation%20with%20uncertainty%20quantification%20based%20on%20machine%20learning%20for%20sustainable%20agricultural%20decision-making.pdf) |
| 6 | Risk-averse stochastic optimisation (Bayesian opt + CVaR + APSIM), arXiv 2208.04840 | cultivar/management under weather risk, CVaR | not a recommender interface; price not modelled (not verified) |
| 7 | CVaR planting and insurance model (Stony Brook) | CVaR, insurance, climate phases | older; no ML; US-style |
| 8 | Integrated MCDM crop-mix (PubMed 31838415) | water footprint, diversity, downside yield variation | national scale, no farm data |
| 9 | Australian multi-objective land-use under climate (MDPI Agriculture 15(20)) | climate projections, economic, water | regional planner, not farm-level |
| 10 | Rajasthan Kharif MCDM (TOPSIS/VIKOR/Exprom2) | area, yield, cost, price, season | static, no uncertainty, no soil |
| 11 | TU Wien DQN rotation planner | successor-crop matrices, NDVI, contribution margin, N demand | Europe/organic; no price risk or climate forecast |
| 12 | CyclesGym/WOFOSTGym-based RL | multi-year dynamics, N management | agronomic reward mostly; economics/market limited; not smallholder |

### Inferences
- No located system combines (i) soil-constraint interpretation, (ii) seasonal forecast uncertainty, (iii) price and cost distributions, (iv) risk measure, (v) multi-season carry-over, and (vi) validation against farmer outcomes. The union is the research gap.

---

## 10. Right problem formulation

### Takeaway
Formulate as a *decision under uncertainty*: choose a crop (or crop plan per field/season) from a feasibility-filtered action set to maximise a risk-adjusted utility of net return with sustainability constraints/objectives, and report a set or ranking with coverage-type guarantees.

### Cited Findings
- MCDM (TOPSIS/VIKOR/AHP/ELECTRE/weighted-sum) is the dominant method family in crop-ranking papers — see section 6 sources.
- CVaR/portfolio formulations handle risk — section 5 sources.
- MDP/POMDP with multi-year simulators for sequential decisions — section 7 sources.
- Conformal prediction used to make set predictors that drive downstream actions with guarantees (precision weeding, at least 90% of weeds sprayed) — [arXiv 2501.07185](https://arxiv.org/pdf/2501.07185)
- Probabilistic/uncertainty-aware crop recommendation via entropy exists — [UTS](https://opus.lib.uts.edu.au/bitstream/10453/195230/2/An%20approach%20for%20crop%20recommendation%20with%20uncertainty%20quantification%20based%20on%20machine%20learning%20for%20sustainable%20agricultural%20decision-making.pdf)

### Inferences
- Proposed layers: (1) feasibility/suitability filter (soil constraints, season, water) giving candidate set; (2) conditional distribution of yield and price per candidate (forecast-conditioned); (3) cost and policy payoffs (MSP/PMFBY); (4) risk-adjusted utility (mean-CVaR); (5) sustainability constraints; (6) set-valued output with calibrated coverage; (7) rolling/sequential extension.
- No located paper uses conformal sets as the action space for crop choice, nor combines expected-utility choice with conformal coverage.

### Gaps
- Not located: formal decision-theoretic treatment with elicited farmer risk preferences in India; evidence on how farmers use ranked vs set outputs.

---

## 11. Open gaps and separable paper ideas (my proposals, built on cited gaps; not published claims)

### Takeaway
Three separable papers can each be done with public data and without field trials, though validation vs farmer outcomes would strengthen any of them.

### Inferences (proposals)
1. **Benchmark/critique paper: "What do crop-recommendation accuracies measure?"** Show that the 22-crop Kaggle dataset labels are near-trivially separable and that decision-relevant metrics (regret in net return computed from price/cost/yield data, spatial-block cross-validation using district-level data, SoilGrids/ERA5/IMD input-product sensitivity) rank models differently. Design: assemble district-level crop area/yield, Agmarknet prices, cost of cultivation, SoilGrids/ERA5/CHIRPS/IMD features for Manipur + neighbouring NE states and a comparison region; compare classifiers vs profit-regret under leave-district-out CV. Venues: Computers and Electronics in Agriculture; Agricultural Systems; ML-for-agriculture workshops (e.g., NeurIPS/ICLR climate and ag workshops) [UNVERIFIED venue fit].
2. **Risk-aware, forecast-conditioned crop choice (mean-CVaR with price and yield distributions), with conformal set output.** Design: yield distribution from district yield + weather ensemble (seasonal forecast or climatology resampling); price distribution from Agmarknet-trained forecaster (cite Manogna 2025 / Paul 2025 benchmarks); cost from CACP; MSP/PMFBY as payoff modifiers; evaluate by retrospective out-of-sample simulation over 10+ seasons (realised net return, CVaR, coverage). Venues: Agricultural Systems; European Journal of Agronomy; Computers and Electronics in Agriculture; Agricultural Economics / Food Policy for the policy-payoff angle.
3. **Multi-season rotation/fallow recommender for NE India (rice-fallow pulses, legumes, lime/SOC dynamics) as a constrained MDP or contextual bandit.** Design: use CyclesGym/WOFOSTGym-style simulator or a simplified SOC/N-pool model; include legume N credit, disease carry-over penalty, and acidity; compare against myopic recommender over 5-10-season horizons; sensitivity to simulator misspecification. Requires parameter evidence that I could not locate (see gaps). Venues: Field Crops Research; Agricultural Systems; Environmental Data Science; NeurIPS/ICML ag workshops.

### Gaps
- Evidence base for parameterising idea 3 for Manipur crops was not located. Data availability for Manipur-level cost, price (mandi coverage) and yield was not verified. Venue suitability is my judgement, not checked against current scopes.

---

## Source-access caveats for the report writer
- Full-text fetches failed for arxiv.org, mdpi.com, link.springer.com (host not allowed in this session). All claims are from search-result summaries; the search tool's summaries occasionally included its own caveats, which are preserved above.
- Items to re-verify before citing in a paper: PMFBY numbers; SHC deficiency percentages; the CMIP6 India yield paper identity (IDEAS record id masfgc v30 i3 may be the Springer crop-insurance/diversification paper rather than the CMIP6 one - the two search snippets were not clearly separable); the "Dong & Liu" review authorship (search tool identified them as Lingfeng Dong and Yajia Liu); IRJET and conference-submission items.
