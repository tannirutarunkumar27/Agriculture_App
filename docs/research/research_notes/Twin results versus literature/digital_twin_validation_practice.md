# Validation practice in agricultural digital twin papers (soil, water, irrigation, greenhouse, crop)

Scope and method caveats (read first)
- Reachable sources in this session: Crossref API, OpenAlex API (abstracts), and web-search snippets. MDPI, PMC, ScienceDirect, arXiv, EuropePMC, Semantic Scholar and the WUR repository were blocked by the network proxy. So no full text was read. Every statement about a paper's content below is from its abstract (via OpenAlex/Crossref) unless labelled "snippet-level, unverified".
- "Verified via Crossref" = DOI, title, authors, venue, year, volume/pages matched a Crossref record. This verifies the citation only, not any claim about what the paper says.
- A claim that "no paper reports a persistence baseline" is an abstract-level finding only. A full-text screen could change it.
- Two corrections to the brief: Verdouw et al. 2021 "Digital twins in smart farming" is in Agricultural Systems (vol 189, 103046), not Computers and Electronics in Agriculture. Purcell and Neubauer is Smart Agricultural Technology vol 3, 100094 (Crossref issued date 2023-02; OpenAlex lists 2022, online-first).
- Prior in-repo survey `docs/research/reports/Crop advice factors and twin.md` covers twin requirements and a C1-C6 checklist; its Kritzinger classification is marked "from memory, unverified" there. This file extends it to validation practice and does not repeat it.

## 1. Which agricultural digital twin papers exist (2019-2026), what link and data do they use, and how do they validate?

### Takeaway
Soil/irrigation "digital twins" are mostly a water-balance or crop model, an ML forecaster or an RL controller, fed by IoT sensors and weather or satellite data. They are validated by goodness-of-fit (R2, RMSD, accuracy) on the same site or on simulation, or at best by a one-season field or trial run. In the abstracts I screened I found no persistence or climatology baseline reported. The closest to our design is SWIM2 (Ghent/Flanders): a soil water balance model plus sensors, probabilistic forecasts, tested in real irrigation trials. It is the main prior-art comparator for Paper 7.

### Cited Findings

All entries below are verified via Crossref or OpenAlex for bibliographic data. Content claims are from the abstract unless stated.

Soil water / irrigation twins
- SWIM2 (Hendrickx, Janssens, Vanderborght et al.), "Uncertainty-aware irrigation scheduling based on probabilistic site-specific soil moisture predictions with SWIM2: A case study in Flanders", Agricultural Water Management, 2026, DOI 10.1016/j.agwat.2026.110300 (verified via OpenAlex; Crossref lookup not run). Physical-virtual link: in situ sensors and soil samples feed Bayesian inverse modelling of a soil water balance model. Output: probabilistic 10-day soil moisture forecasts with deterministic or ensemble weather forecasts. Reported: "high detection rate and accuracy in predicting water stress triggering the irrigation threshold"; the full ensemble was "slightly better reliability at longer lead times"; at short lead times the distribution was "dominated by the SWIM2 parameter uncertainty". Evaluated on real-time field use. No naive baseline is mentioned in the abstract. — [OpenAlex record](https://doi.org/10.1016/j.agwat.2026.110300)
- SWIM2 conference abstract (Hendrickx et al., EGU25, DOI 10.5194/egusphere-egu25-4273): the model estimated 12 parameters with DREAM(zs); in 2022 it guided irrigation in a celery trial, and in 2023 in celery, chicory, leek and sweet potato trials. It was "calibrated two times a week", with scheduling based on the predicted probability of water stress over the following four days. The abstract says "We validated and implemented SWIM2 in commercial fields and irrigation trials" and that it "accurately predicts soil moisture". — [OpenAlex record](https://doi.org/10.5194/egusphere-egu25-4273)
- Qin et al. 2025, "Digital twin-enabled intelligent irrigation-drainage system for precision water-salt management in saline agroecosystems", Agricultural Water Management, DOI 10.1016/j.agwat.2025.109957. Link: IoT multi-layer sensing, LSTM and a closed-loop irrigation-drainage plant in saline plots, NW China. Reported "R2 = 0.97 for soil electrical conductivity and R2 = 0.92 for water content". Validation is regression fit; the abstract names no baseline, split or independent site. — [OpenAlex record](https://doi.org/10.1016/j.agwat.2025.109957)
- Bellvert et al. 2023, "Assimilation of Sentinel-2 Biophysical Variables into a Digital Twin for the Automated Irrigation Scheduling of a Vineyard", Water, DOI 10.3390/w15142506. Link: water-balance scheduling software with fAPAR assimilation. Reported fAPAR vs in situ fIPAR "R2 ranging from 0.61 to 0.91, and a root mean square deviation (RMSD) of 0.10"; twin evapotranspiration vs remote-sensing ET "RMSD values of 0.98 mm/day and 1.14 mm/day". The comparator is another model product, not a naive baseline. — [OpenAlex record](https://doi.org/10.3390/w15142506)
- Vaessen, Maestrini, Sijbrandij et al. 2025, "Soil moisture data assimilation in a digital twin of potato fields" (Precision Agriculture 25 proceedings, Wageningen Academic, DOI 10.1163/9789004725232_165; pages 1263-1272, verified via Crossref). A negative result: "in these datasets data assimilation with soil moisture does not significantly improve predicted yield accuracy." Three Dutch datasets, simulated. — [OpenAlex record](https://doi.org/10.1163/9789004725232_165)
- Xu et al. 2026, "IrriTwin", Journal of Hydrology, DOI 10.1016/j.jhydrol.2026.136034. A model-in-the-loop RL scheduler on a soil water model plus the GreenLab crop model. Validation is simulation only: "under the same total irrigation amount, the SAC-based strategy achieves higher fruit biomass than baseline methods", with stability under "simulated rainfall and irrigation-failure disturbances". Baselines are other policies, not persistence. — [OpenAlex record](https://doi.org/10.1016/j.jhydrol.2026.136034)
- Wang and Camps 2025, "A Novel AI-Based Framework for Forecasting Root-Zone Soil Moisture and Optimizing Irrigation Strategies Using the AI4WATER Digital Twin", DOI 10.3233/faia250614. Proposes a 14-day SSM/RZSM forecast over Iberia. The abstract gives no accuracy figures or baseline. — [OpenAlex record](https://doi.org/10.3233/faia250614)
- Camps et al. 2024, "AI4WATER: A Digital Twin for Irrigated Agriculture", IGARSS 2024, DOI 10.1109/igarss53475.2024.10641740. The twin "is being created"; satellite EO plus "a network of 20 soil moisture probes and 2 meteo stations will be used to train the DT". It is a project description with no validation yet. — [OpenAlex record](https://doi.org/10.1109/igarss53475.2024.10641740)
- Casadesús et al. 2026, "Application of digital twins for upscaling irrigation management from farms to communities of several thousand irrigated plots", Acta Horticulturae, DOI 10.17660/actahortic.2026.1468.57. Irridesk.district, AquaCrop-like simulation per plot, Sentinel-2 FAPAR assimilation. The abstract I saw was truncated before results. — [OpenAlex record](https://doi.org/10.17660/actahortic.2026.1468.57)
- Parewai and Köppen 2025, "A Digital Twin Approach for Soil Moisture Measurement with Physically Based Rendering Simulations and Machine Learning", Electronics, DOI 10.3390/electronics14020395. A lab image-based wet/normal/dry classifier with "classification accuracy of 96.66% compared to actual soil", captured "under controlled conditions". No baseline is mentioned. — [OpenAlex record](https://doi.org/10.3390/electronics14020395)
- Twin-labelled irrigation items appearing in OpenAlex search with no abstract and zero citations (not assessed): Kausar et al. 2026, Next Research, DOI 10.1016/j.nexres.2026.102299, "digital twin-inspired irrigation framework for soil moisture forecasting and relay-state advisory support"; a Zenodo item "Digital twin-driven IoT-enabled smart agriculture for Pakistan" (DOI 10.5281/zenodo.22830112). Both unassessed.

Greenhouse, vertical farm, aquaponics, orchard, crop
- Jans-Singh, Leeming, Choudhary et al. 2020, "Digital twin of an urban-integrated hydroponic farm", Data-Centric Engineering, DOI 10.1017/dce.2020.21. Link: 89 variables from a wireless sensor network plus "unstructured manual records". Reported a bespoke temperature forecaster, "root mean squared error < 1.3 C", and that the paper shows "the limitations of data collection in a commercial environment". The abstract reports no comparison to a naive baseline. This is the closest published statement of data-limitation honesty. — [OpenAlex record](https://doi.org/10.1017/dce.2020.21)
- Ghandar, Ahmed, Zulfiqar et al. 2021, "A Decision Support System for Urban Agriculture Using Digital Twin: A Case Study With Aquaponics", IEEE Access 9:35691-35708, DOI 10.1109/ACCESS.2021.3061722 (verified via Crossref). The abstract says "Empirical results are provided that evaluate the use of data driven decision analytics and a digital twin model to plan production from the aquaponic system during a three month trial." A second set of results evaluates a modelling framework for large-scale urban agriculture. No baseline is stated in the abstract. — [OpenAlex record](https://doi.org/10.1109/access.2021.3061722)
- Ariesen-Verschuur, Verdouw, Tekinerdogan 2022, "Digital Twins in greenhouse horticulture: A review", Computers and Electronics in Agriculture, DOI 10.1016/j.compag.2022.107183 (verified via OpenAlex). It identifies "8 articles that explicitly address Digital Twins in greenhouse horticulture and 115 studies that implicitly apply the Digital Twin concept". "More advanced applications, including predictive and prescriptive capabilities ... are still in an early stage of development." — [OpenAlex record](https://doi.org/10.1016/j.compag.2022.107183)
- van Evert et al. 2024, "Operational yield forecasting and crop management with a digital twin" (WUR publication, no DOI found; unverified via Crossref). Abstract snippet: forecasts must be "(1) frequently updated and (2) sufficiently accurate. This second point is problematic in practice, because crop models tend to deviate from reality, due to insufficient calibration, and because not all relevant processes are in[cluded]" (truncated). Cite only after the record is checked. — OpenAlex search result, title match only
- Onwude et al. 2024, Scientia Horticulturae, DOI 10.1016/j.scienta.2024.113129: mechanistic digital replica of orange growth driven by measured weather; no validation figures seen. Not a soil/irrigation twin.

Screen tally (abstract level, 13 empirical papers screened: SWIM2 x2, Hendrickx 2026, Qin, Bellvert, Vaessen, IrriTwin, Wang & Camps, Camps, Casadesús, Jans-Singh, Ghandar, Parewai)
- 0 of 13 abstracts mention a persistence, climatology or "last value carried forward" baseline.
- 1 of 13 (IrriTwin) compares against "baseline methods", which are other control policies, in simulation only.
- 3 of 13 report an in-field trial or real-time operation (SWIM2 x2 forms, Ghandar 3 months); 1 reports a lab test; at least 2 are projects or frameworks without results.
- 1 of 13 reports a negative or null finding (Vaessen). Hendrickx 2026 reports that short-lead skill is dominated by parameter uncertainty.
- This is a convenience sample, not a systematic review, and full texts were not read.

### Inferences
- The common validation pattern is "model output vs held sensor reading, report R2/RMSE", sometimes in a one-season trial. Persistence-skill reporting appears to be rare to absent. If true at full-text level, Paper 7's explicit persistence and LVCF comparison is more rigorous than most of the field, even though the result is negative.
- SWIM2 is the nearest prior art: water-balance plus sensors plus uncertainty plus real irrigation trials. Paper 7 must cite it and say what differs: SWIM2 uses Bayesian inverse modelling with irrigation applied by the project; Paper 7 uses EKF plus conformal intervals on two commercial-style farms without irrigation records.
- Vaessen et al. show that a null or negative assimilation outcome is publishable in this venue family, with modest framing.

### Gaps
- Full-text validation details (splits, baselines) for every paper above were not accessible; abstracts only.
- Two Hendrickx papers have no read results section, so the true baseline question is open for SWIM2.
- No systematic search of 2019-2022 irrigation twin papers beyond the OpenAlex top relevance hits; the 5,218 OpenAlex hits for "digital twin irrigation soil moisture" were not screened beyond the first 25.

## 2. What do the review papers say about validation, baselines and "conceptual only"?

### Takeaway
All reviews agree adoption is early. The ones I could characterise say most twins are concept or prototype level, and the 2026 systematic review explicitly names "scarce large-scale field validation". None of the reviews, from abstract-level evidence, treats naive-baseline comparison as a validation criterion. Verdouw's "validation" means qualitative framework application across five use cases.

### Cited Findings

Bibliographic table (all verified via Crossref unless noted)

| Review | Exact citation | Status |
|---|---|---|
| Pylianidis, Osinga, Athanasiadis | Computers and Electronics in Agriculture 184 (2021), 105942, DOI 10.1016/j.compag.2020.105942 | verified via Crossref |
| Verdouw, Tekinerdogan, Beulens, Wolfert | Agricultural Systems 189 (2021), 103046, DOI 10.1016/j.agsy.2020.103046 | verified via Crossref (journal differs from brief) |
| Nie, Wang, Li | Turkish Journal of Agriculture and Forestry 46(5) (2022), 642-661, DOI 10.55730/1300-011x.3033 | verified via Crossref |
| Peladarinos, Piromalis, Cheimaras | Sensors 23(16) (2023), 7128, DOI 10.3390/s23167128 | verified via Crossref |
| Purcell, Neubauer | Smart Agricultural Technology 3 (2023), 100094, DOI 10.1016/j.atech.2022.100094 | verified via Crossref |
| Purcell, Neubauer, Mallinger | Current Opinion in Environmental Sustainability 61 (2023), 101252, DOI 10.1016/j.cosust.2022.101252 | verified via Crossref |
| Tagarakis, Benos, Kyriakarakos, Pearson, Sorensen, Bochtis | Sensors 24(10) (2024), 3117, DOI 10.3390/s24103117 | verified via Crossref |
| Escriba-Gelonch, Liang, van Schalkwyk, Fisk, Long, Hessel | J Agric Food Chem 72(19) (2024), 10737-10752, DOI 10.1021/acs.jafc.4c01934 | verified via Crossref |
| Ghandar, Ahmed, Zulfiqar, Hua, Hanai, Theodoropoulos | IEEE Access 9 (2021), 35691-35708, DOI 10.1109/ACCESS.2021.3061722 | verified via Crossref |
| Wang Li | Electronics 13(11) (2024), 2209, DOI 10.3390/electronics13112209 | verified via OpenAlex only |
| Zhang, Zhu, Chang | Agriculture 15(9) (2025), 903, DOI 10.3390/agriculture15090903 | verified via OpenAlex only |
| Pereira, Piazza, Usman et al. | Smart Agricultural Technology (2026), 102283, DOI 10.1016/j.atech.2026.102283 | verified via OpenAlex only |
| Silva, Rodriguez-Sedano, Baptista | Sensors 23(2) (2023), 1007, DOI 10.3390/s23021007 | verified via OpenAlex only |
| Nasirahmadi, Hensel | Sensors 22(2) (2022), 498, DOI 10.3390/s22020498 | verified via OpenAlex only |
| Ariesen-Verschuur, Verdouw, Tekinerdogan | Computers and Electronics in Agriculture 2022, 107183, DOI 10.1016/j.compag.2022.107183 | verified via OpenAlex only |
| Rao, Neethirajan (dairy, analogue) | Sensors 25(16) (2025), 4899, DOI 10.3390/s25164899 | verified via OpenAlex only |
| Knibbe et al. | NJAS Impact in Agricultural and Life Sciences 2022, DOI 10.1080/27685241.2022.2150571 | verified via OpenAlex only |

What each says (abstract-level unless flagged)
- Pylianidis et al. 2021: "We report a literature review of digital twins in agriculture, covering years 2017-2020. We identify 28 use cases ... We compare reported benefits, service categories, and technology readiness levels to assess the level of digital twin adoption in agriculture." — [OpenAlex abstract](https://doi.org/10.1016/j.compag.2020.105942). Snippet-level, unverified: readiness is banded as conceptual (TRL 1-2), prototype (TRL 3-6) and deployed (TRL 7-9); later authors summarise that most identified twins were concepts or prototypes, and that "digital twins have not been established in agriculture yet" (this quote is relayed via Wang Li 2024). The exact counts per band were not retrieved.
- Verdouw et al. 2021: defines the concept, builds a typology and a conceptual design framework; "The framework is applied to and validated in five smart farming use cases of the European IoF2020 project, focussing on arable farming, dairy farming, greenhouse horticulture, organic vegetable farming and livestock farming." This is conceptual-framework validation, not predictive-accuracy validation. — [OpenAlex abstract](https://doi.org/10.1016/j.agsy.2020.103046)
- Tagarakis et al. 2024: "in spite of the remarkable progress, there is a long way towards achieving full digital twin"; it examines "integration and maturity level", and proposes "a new sector-specific definition for digital twins". A search snippet adds that the level of representation "in many cases ... does not reach the DT level" (snippet-level, unverified). The share of digital model/shadow/twin was not retrieved. — [OpenAlex abstract](https://doi.org/10.3390/s24103117)
- Purcell and Neubauer 2023: a systematic literature review; their definition emphasises "high-fidelity modelling and bi-directional data streams", plus "data, modelling and what-if simulation". By that definition a read-only shadow is not a twin. The abstract states no validation statistic. — [OpenAlex abstract](https://doi.org/10.1016/j.atech.2022.100094)
- Escriba-Gelonch et al. 2024: a critical review organised by lifecycle step (edaphic, phytotechnologic, postharvest, farm infrastructure), with "supporting case studies" and "challenges and limitations ... regarding the complexity of managing such an amount of data". No validation statistic in the abstract. — [OpenAlex abstract](https://doi.org/10.1021/acs.jafc.4c01934)
- Peladarinos et al. 2023: challenges named are "data privacy concerns, the need for high-quality data for accurate simulations and predictions, and the complexity of integrating multiple data sources". — [OpenAlex abstract](https://doi.org/10.3390/s23167128)
- Nie et al. 2022: AI and DT survey; concludes DTs "have great potential" and discusses challenges. No validation critique in the abstract. — [OpenAlex abstract](https://doi.org/10.55730/1300-011x.3033)
- Ghandar et al. 2021 is a case study, not a review (three-month aquaponics trial; see Question 1).
- Wang Li 2024: "With seventy published papers ... the progress in this area is relatively slower than in industries like manufacturing." — [OpenAlex abstract](https://doi.org/10.3390/electronics13112209)
- Zhang et al. 2025: names "data acquisition issues, integration difficulties, and the standardization of 3D crop models" as technical challenges. — [OpenAlex abstract](https://doi.org/10.3390/agriculture15090903)
- Pereira et al. 2026: 62 primary studies (from 6,968 records, 2016-January 2026); "key research gaps related to the lack of standardized architectures, limited cross-asset integration, and scarce large-scale field validation." This is the best direct quote on missing validation. — [OpenAlex abstract](https://doi.org/10.1016/j.atech.2026.102283)
- Silva et al. 2023 (soil quality twins, systematic review): 158 articles found, 11 aligned; "it was not possible to find any published paper on the use of digital twins for soil quality improvement within a model predictive control context." — [OpenAlex abstract](https://doi.org/10.3390/s23021007)
- Ariesen-Verschuur et al. 2022: "the concept of the Digital Twin is in a seminal phase in greenhouse horticulture". — [OpenAlex abstract](https://doi.org/10.1016/j.compag.2022.107183)
- Rao and Neethirajan 2025 (dairy nutrition DTs): 122 studies; the classification framework includes a validation dimension ("conceptualized, validated, and deployed"); the abstract is truncated before the validation findings. Relevant only as an analogue that reviews are starting to code validation explicitly. — [OpenAlex abstract](https://doi.org/10.3390/s25164899)
- Thelen, Zhang, Fink et al. 2022, "A comprehensive review of digital twin - part 2: roles of uncertainty quantification and optimization" (Structural and Multidisciplinary Optimization, DOI 10.1007/s00158-022-03410-x): a cross-domain source treating UQ as a core DT component. Abstract not available. — [OpenAlex record](https://doi.org/10.1007/s00158-022-03410-x)

### Inferences
- None of the agricultural reviews I could read at abstract level sets a quantitative validation standard or asks for naive baselines. A reviewer will therefore judge Paper 7 against the manufacturing/engineering VVUQ culture (Question 5) rather than an agricultural checklist, which works in our favour because our baseline-first design exceeds the agricultural norm.
- "Conceptual only / prototype" is the dominant finding of the maturity reviews. A transparent "prototype digital shadow" label matches the field's own taxonomy and avoids an overclaim critique.
- The phrases "scarce large-scale field validation" (Pereira 2026) and "limited ... real-world" give citable support for stating that a two-farm, one-season study is small but typical.

### Gaps
- Exact percentages of papers that are conceptual, prototype or deployed (Pylianidis, Tagarakis) were not retrieved; full texts are behind blocked hosts. The report writer should not state numbers.
- Whether any review explicitly lists "no baseline comparison" as a shortcoming could not be checked beyond abstracts. Purcell, Escriba-Gelonch, Peladarinos and Nie full texts remain unread.
- No 2025-2026 review explicitly about validation of agricultural DTs was found, apart from Pereira 2026 (interoperability focus) and Rao 2025 (dairy).

## 3. Evidence on irrigation twins with reported errors and baselines

### Takeaway
Reported errors are fit statistics (R2 0.92 for water content, RMSD about 1 mm/day for ET, RMSE under 1.3 C for greenhouse temperature). Comparators are other models or other control policies. Real water-saving comparisons against farmer practice are rare in the abstracts I saw; SWIM2 trials are the best example, and quantitative skill versus a naive forecaster is not reported at abstract level.

### Cited Findings
- Qin 2025: LSTM "R2 = 0.97 for soil electrical conductivity and R2 = 0.92 for water content", plus "closed-loop water reuse strategies enhanced water-use efficiency without increasing salinity risks". No stated baseline. — [OpenAlex](https://doi.org/10.1016/j.agwat.2025.109957)
- Bellvert 2023: ET comparison RMSD 0.98 mm/day (actual ET) and 1.14 mm/day (potential ET) against remote-sensing products; the abstract says "A site-specific automated irrigation scheduling was successfully adopted". — [OpenAlex](https://doi.org/10.3390/w15142506)
- Hendrickx 2026 and the SWIM2 EGU abstract: detection rate and accuracy for threshold crossing; probabilistic forecasts calibrated twice weekly. See Question 1. A forecast-skill number versus persistence is not given in the abstracts.
- Silva 2023 found no soil-quality twin in an MPC context in the literature it searched (11 of 158 articles relevant). — [OpenAlex](https://doi.org/10.3390/s23021007). A search for soil-moisture twins with MPC also returned only 2026 conference items (Negi and Yoshida, MLMI 2026, DOI 10.1145/3841358.3841400, a physics-informed twin with RL and MPC; abstract not assessed for results).
- Short-lead soil-moisture forecasting is known to be hard to beat with persistence (snippet-level, unverified, all 2026 preprints): an SMCast preprint (arXiv 2610.07060) reports that a direct model "struggled to beat persistence" in early lead times, persistence skill +52.0% vs the model's +62.6% with a residual variant; a zero-shot foundation-model study on in situ sensors (arXiv 2610.30971) reports beating persistence, seasonal-naive and 7-day climatology by 21-76% at sub-daily leads but losing beyond some lead. Neither could be fetched; these IDs and numbers are search-snippet only. Rabiei and Babaeian 2025 (deep-learning short and mid-term soil moisture forecasting; Arizona record) was not found in Crossref; unverified.

### Inferences
- Persistence is a known strong competitor for soil moisture because of soil memory. Paper 7 losing to persistence at 6/24/72 h is consistent with the literature's snippet-level view, and framing it so (with the caveat that these are preprints) makes the negative result plausible rather than suspicious.
- A skill-vs-persistence plus skill-vs-LVCF table for imputation is a genuine contribution in this literature if full-text checks confirm that the twin papers rarely report it.

### Gaps
- No irrigation twin with a head-to-head against rule-based irrigation (calendar, fixed threshold) and reported water-saving percentages was verified at full-text level.
- No MPC soil-moisture twin with measured errors was found in verified sources.

## 4. Sobering results and "model-data mismatch because irrigation records are missing"

### Takeaway
There is solid hydrology/data-assimilation literature that unmodelled or unrecorded irrigation is the dominant systematic mismatch between models and soil moisture observations, and that it degrades assimilation. This supports Paper 7's diagnosis. Within agricultural twin papers themselves, honest negative findings are scarce (Vaessen is the clearest).

### Cited Findings
- Kumar, Peters-Lidard, Santanello et al. 2015, "Evaluating the utility of satellite soil moisture retrievals over irrigated areas and the ability of land data assimilation methods to correct for unmodeled processes", Hydrology and Earth System Sciences 19(11):4463-4478, DOI 10.5194/hess-19-4463-2015 (verified via Crossref; title truncated by the query field, full title taken from the OpenAlex/web record). Snippet-level, unverified: when a model lacks irrigation, assimilated observations carry "a systematic bias" during irrigation periods, and typical bias-correction strategies "become problematic when unmodeled processes dominate". — [HESS DOI](https://doi.org/10.5194/hess-19-4463-2015)
- Abolafia-Rosenzweig, Livneh, Small et al. 2019, "Soil Moisture Data Assimilation to Estimate Irrigation Water Use", Journal of Advances in Modeling Earth Systems, DOI 10.1029/2019ms001797 (verified via OpenAlex). Snippet-level, unverified: the method is most sensitive to unknown irrigation timing and to model-observation bias; broader use needs methods to determine irrigation schedule and correct biases. — [OpenAlex](https://doi.org/10.1029/2019ms001797)
- Vaessen et al. 2025: assimilating soil moisture into a potato twin "does not significantly improve predicted yield accuracy" in three Dutch datasets. — [OpenAlex](https://doi.org/10.1163/9789004725232_165)
- Jans-Singh et al. 2020: "limitations of data collection in a commercial environment" and confounded drivers ("the effects of external temperature and ventilation are confounded"). — [OpenAlex](https://doi.org/10.1017/dce.2020.21)
- van Evert et al. 2024: crop models "tend to deviate from reality, due to insufficient calibration, and because not all relevant processes are in[cluded]" (truncated, unverified via Crossref). 
- Hendrickx 2026: at short lead times the forecast distribution was "dominated by the SWIM2 parameter uncertainty". — [OpenAlex](https://doi.org/10.1016/j.agwat.2026.110300)
- No paper was found whose stated headline was "twin loses to persistence" or "outage fill beaten by last-value-carried-forward".

### Inferences
- Paper 7's diagnosis can cite Kumar 2015 and Abolafia-Rosenzweig 2019 as established mechanisms. The paper should say its conclusion is "consistent with" them, not proven, unless an ablation adds known irrigation or rain back in (for example, synthetic or reconstructed irrigation records as a check).
- A candid negative result with a diagnosed mechanism is rare in this literature; it is novel as a contribution type, though novelty reviewers may judge it a "negative result" rather than a method advance.

### Gaps
- No agricultural twin paper reporting persistence/LVCF losses was found, so absence of precedent is only abstract-level evidence.
- Kumar 2015 and Abolafia-Rosenzweig 2019 quotes come from search snippets; fetch full text to quote them.

## 5. What would a reviewer expect before accepting a twin paper?

### Takeaway
Agricultural reviews give no explicit checklist. The engineering and medical twin literature does: VVUQ (verification, validation, uncertainty quantification), a clear definition of intended use and fidelity requirement, and independent validation data. A reviewer from agricultural hydrology will add standard soil-moisture practice: calibration/validation split, independent site, benchmark skill scores and a sensitivity analysis. The list below mixes verified sources with my own synthesis; the latter is labelled.

### Cited Findings
- NASEM, "Foundational Research Gaps and Future Directions for Digital Twins" (National Academies Press, 2024, DOI 10.17226/26894; verified via Crossref). The report is widely summarised as treating VVUQ as central; the quoted text was not retrieved here (secondary mention in An and Cockrell, arXiv 2405.05301, DOI 10.48550/arxiv.2405.05301, verified via OpenAlex). Content claim unverified.
- Sel, Hawkins-Daarud, Chaudhuri et al. 2025, "Survey and perspective on verification, validation, and uncertainty quantification of digital twins for precision medicine", npj Digital Medicine, DOI 10.1038/s41746-025-01447-y (verified via OpenAlex): "We examine the critical role of Verification, Validation, and Uncertainty Quantification (VVUQ) for digital twins". Cross-domain, not agricultural.
- Waters 2025, "Testing, Evaluation, Verification and Validation (TEVV) of Digital Twins: A Comprehensive Framework", arXiv 2507.04555 (OpenAlex record only; not fetched). 
- Thelen et al. 2022 part 2 on UQ in DTs (see Question 2).
- Kochunas and Huan 2021, "Digital Twin Concepts with Uncertainty for Nuclear Power Applications", Energies 14(14):4235, DOI 10.3390/en14144235 (verified via OpenAlex): notes "Much of the literature at this time is dedicated to the conceptualization of digital twins" (the abstract is truncated).
- Torfs et al. 2022, "The transition of WRRF models to digital twin applications", Water Science and Technology, DOI 10.2166/wst.2022.107 (verified via OpenAlex), asks "When is a model's predictive power acceptable for a DT?". This is the closest water-sector prior statement of an acceptance question.
- Uhlenkamp et al. 2022, "Digital Twins: A Maturity Model for Their Classification and Evaluation", IEEE Access 10, DOI 10.1109/ACCESS.2022.3186353 (verified via OpenAlex): 7 categories and 31 ranked characteristics (context, data, computing capabilities, model, integration, control, human-machine interface), validated on five use cases. Usable to score Paper 7's maturity explicitly.

Reviewer checklist (my synthesis, not from a single source; unverified as a published standard)
1. Intended use and fidelity requirement stated up front (what decision, what error tolerance).
2. Calibration and validation separated in time (and ideally by site); no tuning on test period; leakage controls for rolling-origin replay.
3. An independent site or season; one season on two farms will be read as limited and must be called so.
4. Naive baselines: persistence, climatology/seasonal naive, and a simple water-balance model without filtering; skill scores against them; per-lead-time results.
5. Uncertainty: interval coverage and width reported (conformal gives marginal coverage, so report conditional coverage by regime, e.g. irrigation/rain events).
6. Sensitivity analysis on key parameters (FAO-56 Kc, depletion fraction, EKF Q/R) and on missing inputs; an ablation that restores rain/irrigation where possible.
7. Data quality: sensor calibration, outage patterns, and imputation compared with LVCF and interpolation.
8. Open code and data or a clear access statement; reproducible replay.
9. Honest claim level: replay-validated is not field-validated; what-if outputs are not validated against real interventions.

### Inferences
- Paper 7 already meets items 2 (if the replay is rolling-origin), 4, 5 (if coverage is reported), 7 and 9; it is weaker on 3 and 6, and on closing the loop for item 9 (what-if has no ground truth without an irrigation log). A sensitivity analysis and an outage-pattern analysis are cheap additions.
- Expect the common critique "this is not a digital twin"; Question 6 addresses how to pre-empt it.

### Gaps
- No agricultural-specific consensus checklist exists in the sources reachable; the NASEM quote was not retrieved.
- Journal-specific reviewer guidelines (CEA, Agricultural Water Management, Sensors) were not checked.

## 6. Definitions and maturity scales

### Takeaway
Kritzinger et al. 2018 is the standard source for the digital model / digital shadow / digital twin distinction by direction and automation of data flow. Agricultural papers either adopt a bidirectional-twin definition (Purcell and Neubauer) or propose domain-specific definitions and TRL bands (Tagarakis, Pylianidis). Paper 7 is a digital shadow with an advisory (human-mediated) return path.

### Cited Findings
- Kritzinger, Karner, Traar, Henjes, Sihn 2018, "Digital Twin in manufacturing: A categorical literature review and classification", IFAC-PapersOnLine 51(11):1016-1022, DOI 10.1016/j.ifacol.2018.08.474 (verified via Crossref). Crossref holds no abstract.
- The content of the scale (recalled from memory, unverified here; also unverified in the in-repo report): digital model has manual data flow in both directions; digital shadow has automatic physical-to-digital flow and manual digital-to-physical; digital twin has automatic flow in both directions. A search snippet independently describes a shadow as "only provides for a flow of data from the real world to the virtual representation" (unattributed snippet; consistent with this).
- Barbie and Hasselbring 2024, "From Digital Twins to Digital Twin Prototypes", IEEE Access, DOI 10.1109/ACCESS.2024.3406510 (verified via OpenAlex): "there is no consensual definition of what a digital twin is".
- Purcell and Neubauer 2023 define the twin by "high-fidelity modelling and bi-directional data streams" and what-if simulation (see Question 2).
- Pylianidis et al. 2021 use TRL bands conceptual / prototype / deployed (snippet-level) and a roadmap of increasing complexity. — [abstract](https://doi.org/10.1016/j.compag.2020.105942)
- Tagarakis et al. 2024 assess "integration and maturity level" and propose a sector-specific definition for biotic/abiotic systems. — [abstract](https://doi.org/10.3390/s24103117)
- Verdouw et al. 2021 define the twin as "a digital equivalent of a real-life object of which it mirrors its behaviour and states over its lifetime in a virtual space" and develop a typology. — [abstract](https://doi.org/10.1016/j.agsy.2020.103046)
- Uhlenkamp et al. 2022 offer a 7-category, 31-characteristic maturity model. — see Question 5.
- Torfs et al. 2022 note "lack of consensus and understanding ... when it comes to the definition" of twins in the water sector.

### Inferences
- Under Kritzinger, Paper 7 is a digital shadow: automatic sensor-to-model flow, manual advisory feedback to the farmer. Under Purcell's bidirectional definition it is not a twin. Calling it a "prototype digital shadow" is accurate under both and is what the reviews would call a prototype-level (TRL 3-6) system. Verdouw's broader "mirrors states over its lifetime" fits a shadow only if the state mirror is maintained continuously, which a replay does not demonstrate. Tag it as replayed, not live.
- Using the Uhlenkamp maturity model to self-score Paper 7 would pre-empt definition disputes.

### Gaps
- Kritzinger's actual wording and figures were not read; the definition above must be re-checked against the paper before it is quoted.
- No agricultural paper that adopts Kritzinger's three-way split explicitly was verified at full-text level (Tagarakis likely does; unverified).

## Overall novelty and publishability reading (for the verdict writer; this is inference, not a cited finding)
- Defensible novelty: a replay-validated, baseline-first, uncertainty-quantified shadow on two real farms with an explicit negative result and a diagnosed mechanism (missing irrigation/rain). At abstract level, I found no twin paper reporting persistence/LVCF comparisons or a diagnosed negative.
- Risks: (a) SWIM2 occupies the closest design space with real irrigation trials, so the positioning must be explicit; (b) "digital twin" is contested, so use "prototype digital shadow"; (c) a two-farm, one-season, negative result suits a modest venue (workshop, data/methods or sensor-oriented journal, or a "validation and negative results" angle) better than a top-tier twin journal; (d) the diagnosis is a hypothesis unless an ablation tests it.
- Cheapest strengthening steps drawn from the reviewer checklist: sensitivity analysis, conditional coverage by event type, a rain-reconstructed ablation, an explicit maturity self-assessment, and a release of code and replay data.
