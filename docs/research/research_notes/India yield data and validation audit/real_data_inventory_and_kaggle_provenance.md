# Real measured soil/weather data in India and Kaggle Crop Recommendation provenance

Research date: 2026-12-07. Method note: WebFetch could not open any page (every host failed DNS or was refused by the proxy), and Bash `curl` was refused for all the sites below. Only WebSearch (snippet-level summaries) and the OpenAlex and Crossref APIs worked. Claims from WebSearch summaries are marked "(search summary; page not opened)". Abstracts retrieved through OpenAlex are marked "(OpenAlex abstract)". Nothing was verified against a full text or a primary portal page.

Hosts that could NOT be opened from this environment, so the owner must download or inspect them manually:
www.kaggle.com, soilhealth.dac.gov.in, data.gov.in, agritech.tnau.ac.in, iiss.icar.gov.in, ies.gov.in, ckandev.indiadataportal.com, data.mendeley.com, agris.fao.org, zenodo.org, figshare.com, imdpune.gov.in, mausam.imd.gov.in, indiawris.gov.in, vdsa.icrisat.org and www.icrisat.org, tnau.ac.in, icar.gov.in, nbsslup.icar.gov.in, keralaagriculture.gov.in, agmarknet.gov.in, pib.gov.in. Only `raw.githubusercontent.com` answered with a 301.

## 1. Where real measured N, P, K, pH, OC, rainfall and humidity can be obtained

### Takeaway
The only open source of measured available N, P, K, pH and OC at village or grid level is the national Soil Health Card (SHC) lab data. It is exposed through the SHC portal and republished on data.gov.in-style and third-party portals. I could not open any of them to confirm the terms. IMD gauge-based gridded rainfall (0.25 degrees) is free to download and citable, but it is interpolated, not a point measurement. Station humidity and station rainfall are mostly not open (paid or request-based, or API with IP whitelisting). Kerala and Tamil Nadu have no openly downloadable soil-test table that I could find.

### Cited Findings

Soil Health Card data
- The SHC reports 12 parameters: N, P, K, S (macro), Zn, Fe, Cu, Mn, B (micro), and pH, EC, OC. (search summary; page not opened) — [PIB release listing the 12 parameters](https://pib.gov.in/PressReleasePage.aspx?PRID=2113718)
- The SHC portal is described as the source for a "Soil Nutrient Analysis" dataset with lab-tested macronutrients, OC, pH, salinity and micronutrients, listed at village granularity, updated yearly, and carrying an Open Data Commons Attribution licence on the mirror. Mirror only; the licence on the official portal itself is unverified. (search summary; page not opened) — [India Data Portal mirror (CKAN dev)](https://ckandev.indiadataportal.com/dataset/soil-health-card)
- A third-party aggregator, Dataful, lists SHC data with year, district, village and location-wise N, P, K, S, OC, pH for Kerala. It was not opened and is likely a paid or registration service. (search summary; page not opened) — [Dataful Kerala SHC dataset](https://dataful.in/datasets/24073/)
- An AIKosh (IndiaAI) listing exists for an "SHC dataset" with nutrient profiles and fertilizer recommendations; the listed size was small. (search summary; page not opened) — [AIKosh SHC dataset](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html)
- Published use of SHC lab data at scale: a Scientific Reports paper links "over 27 million soil tests drawn from a nationwide soil health program" with health survey data. (OpenAlex abstract) — [Soil micronutrients linked to human health in India, Sci Rep 2023](https://doi.org/10.1038/s41598-023-39084-8)
- Published use of grid-level SHC data: Meghalaya district soil-fertility maps made from "grid-wise soil health data collected from SHC Portal" (acidity, salinity, OC, P, K). (OpenAlex abstract) — [Zenodo 2022](https://doi.org/10.5281/zenodo.7067233)
- Published use of SHC samples: 329 geo-referenced SHC samples from Thaticherla village, Anantapur, Andhra Pradesh, with pH, EC, OC, available N, P, K, S. (OpenAlex abstract) — [Int J Environ Geoinformatics 2024](https://doi.org/10.30897/ijegeo.1465671)
- Published use in Bemetara district, Chhattisgarh: 14,491 geo-referenced SHC records for nutrient mapping. (search summary; page not opened) — [AGRIS record](https://agris.fao.org/search/es/records/6474af6bf2e6fe92b3631b27)
- Other SHC-based mapping papers found via Crossref (titles only, not read): "Mapping soil organic carbon with Soil Health Card observations and multisensor satellite data in Odisha" ([DOI](https://doi.org/10.21203/rs.3.rs-11377365/v1), preprint 2026) and "Digital mapping of soil health card parameters and nutrient management zones in the Thar Desert regions of India using quantile regression forest" ([DOI](https://doi.org/10.1007/s12517-023-11670-0), 2023).
- SHC measurement caveat: the card is issued on a cycle of two years per one source and three years per another, and sampling is grid-based, with 2.5 ha grids for irrigated and 10 ha for rain-fed land. Sources conflict on the cycle. (search summary; page not opened) — [ICAR Harit Dhara article](https://iiss.icar.gov.in/eMagazine/v4i1/12.pdf); [India.gov.in SHC page](https://www.india.gov.in/spotlight/soil-health-card)

data.gov.in
- I found no page confirming a data.gov.in SHC district or state nutrient dataset, its licence (NDSAP / GODL), or its API key procedure. A search summary only said an API key requires registration, and flagged this as unverified. Treat as unverified. — no source

Kerala and Tamil Nadu soil data
- Kerala: no state-wide open soil-test table found. Studies found are regional: the CTCRI cassava study (nine districts) described soils as acidic, medium OC, low-to-medium available N, high-to-very-high available P, low-to-medium available K. (search summary; page not opened) — [krishi.icar.gov.in record](https://krishi.icar.gov.in/jspui/handle/123456789/54624)
- Kerala soil-test labs historically used ten fertility classes based on Bray-1 P and NH4OAc K, which differs from the Olsen P used in SHC (1988 study, old). (search summary; page not opened) — [ICAR e-Pubs, JISCAR](https://epubs.icar.org.in/index.php/JISCAR/article/download/135031/53629/397360)
- Kerala-specific field-sensor dataset: a JXCT 7-in-1 sensor study in Idukki reports 300 (cardamom), 320 (black pepper) and 300 (coffee) samples with moisture, temperature, pH, EC, N, P, K. XGBoost accuracy 91.2%. These are low-cost sensor readings, not lab values. (OpenAlex abstract) — [ITEGAM-JETIA 2024](https://doi.org/10.5935/jetia.v10i49.1219)
- Tamil Nadu: TNAU publishes a soil rating chart (see section 2). I found no open TN soil-test table. — gap

Rainfall and humidity
- IMD gridded daily rainfall is 0.25 x 0.25 degrees over mainland India from 1901, built from 6955 rain gauge stations in the original 1901-2010 development (Pai et al. 2014, MAUSAM). Interpolated from gauges, so modelled/gridded, not a point gauge measurement; lower station density in the Himalaya. (search summary; page not opened) — [Earth Engine catalog entry](https://developers.google.com/earth-engine/datasets/catalog/IMD_RAINFALL)
- IMD's Pune portal offers the 0.25 degree product as downloadable (NetCDF and binary) with a request to cite Pai et al. (2014); mirrors at Stanford and IRI carry restrictions. (search summary; page not opened) — [IMD NetCDF page](https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_NetCDF.html); [IRI/LDEO IMD overview](https://iridl.ldeo.columbia.edu/SOURCES/.IMD/overview.html)
- IMD station data (AWS/ARG) has an API reference that lists relative humidity at 08:30 and 17:30 IST and daily rainfall; one unofficial copy says users must supply a public IP for whitelisting. (search summary; page not opened) — [IMD API reference](https://api.imd.gov.in/public/api_reference.html)
- IMD regional centres describe a paid, request-based data supply process with written application stating period, location and purpose. (search summary; page not opened) — [IMD Patna data supply procedure](https://mausam.imd.gov.in/patna/mcdata/Data_Supply_Procedure(ENGLISH).pdf)
- In 2018 IMD began publishing station-wise rainfall for AWS/ARG one week at a time; community scripts automated retrieval. Current status unknown. (search summary; page not opened) — [India Water Portal](https://www.indiawaterportal.org/climate-change/climate/station-wise-hourly-rainfall-data-imd-now-available)
- ICAR AICRPAM agromet stations list daily RH and rainfall, but some access needs an ICAR login. (search summary; page not opened) — [krishi.icar.gov.in ObservationData](https://krishi.icar.gov.in/ObservationData)

ICRISAT
- ICRISAT VDSA meso-level (district) database: district-level data for 19 or 20 states, 314 districts, 1966-67 to 2017-18 per the sources; described as open access with "over 2,800 users from more than 45 countries" having downloaded datasets. It is agricultural economics and area/production/yield/input data, not soil N, P, K. Licence name not found. (search summary; page not opened) — [VDSA meso flyer](https://vdsa.icrisat.org/Include/document/Meso_flyer.pdf); [Meso-level database coverage, OAR ICRISAT](https://oar.icrisat.org/7238)
- ICRISAT Soil Fertility Atlas 2011 exists in OAR; contents and coverage not read. — [OAR ICRISAT](https://oar.icrisat.org/6297/1/Soil_Fertility_Atlas_2011.pdf)

### Inferences
- For measured N, P, K, pH and OC at village or block level, SHC is the only candidate. The practical route is the SHC portal's reports or the data.gov.in or India Data Portal mirror, plus manual download by the owner.
- SHC available N is KMnO4 alkaline-permanganate (an index of N, not true mineral N), P is Olsen, K is NH4OAc. Treat values as lab-measured but method-dependent, and sample selection is farmer-initiated or grid-based, not random.
- For rainfall, the defensible phrasing is "gauge-derived gridded product". True gauge series need the IMD data supply route or the weekly AWS/ARG pages.
- For Kerala and Tamil Nadu, nothing openly downloadable and measured at district level was found beyond SHC itself. The Idukki sensor paper is real field data but is sensor-based and not shared as far as I verified.

### Gaps
- Official terms of SHC data (licence, bulk download, API) not verified; soilhealth.dac.gov.in was blocked.
- data.gov.in dataset IDs, GODL licence status and API key requirement unverified; host blocked.
- No source found for KVK soil test data, NBSS&LUP open data, CWC/India-WRIS terms, Agmarknet terms, or humidity data openly available at district level. The search for India-WRIS returned nothing relevant.
- Kerala Soil Survey Department and KAU soil testing labs: whether they publish open data is unverified.
- Temporal coverage (SHC cycle 1 2015-17, cycle 2 2017-19, and later) not verified in this session.

## 2. SHC nutrient classes and cut-offs; verification of our cut points

### Takeaway
The N and P cut-offs 280/560 and 10/25 kg/ha are corroborated by an ICAR-hosted table citing Dhyan-Singh et al. (2005) and by an ICAR Harit Dhara article summary. The K lower cut-off 108 used in the repo is NOT corroborated by any source I could reach. The sources found give 120 (ICAR table), 110 (TNAU), 112 (a lab-kit table), and 125. I could not read the official SHC guideline or Methods Manual.

### Cited Findings
- Repo constant for reference: `NUTRIENT_LIMITS = {"n": (280.0, 560.0), "p": (10.0, 25.0), "k": (108.0, 280.0)}` in `/home/user/Agriculture_App/cropdss/advisor.py` line 37.
- An ICAR-hosted table, attributed to Dhyan-Singh et al. (2005), gives low below 280, medium 280-560, high above 560 kg/ha N; P low below 10, medium 10-25, high above 25 kg/ha; K low below 120, medium 120-280, high above 280 kg/ha. (search summary; page not opened) — [ICAR e-Pubs Indian Farming/IJAgS result](https://epubs.icar.org.in/index.php/IndFarm/article/download/105423/41277/273019)
- The ICAR Harit Dhara 2021 article has a table "Parameters in Soil Health Cards and their critical limits"; one search summary read its values as N 280/560, P 10/25, K 120/280, but another search could not retrieve the table values. Conflicting retrieval; treat as unconfirmed. (search summary; page not opened) — [ICAR Harit Dhara](https://iiss.icar.gov.in/eMagazine/v4i1/12.pdf)
- TNAU soil rating chart, as summarised: N 240/480 kg/ha, P 11/22, K 110/280. (search summary; page not opened) — [TNAU soil rating chart](https://agritech.tnau.ac.in/agriculture/agri_soil_soilratingchart.html)
- A lab-kit table gave K2O classes with a medium band of 112-280 kg/ha; other Indian studies use 125/250 or 137/337 for K (the latter from a Punjab chapter in K2O). (search summary; page not opened) — [Plant Archives table](https://www.plantarchives.org/article/46-54%20(36).pdf); [IPI chapter](https://www.ipipotash.org/uploads/udocs/257-Chapter3.pdf)
- The PIB press release says the card gives nutrient status as "low, medium and high" and dose recommendations; it did not show the cut-offs. (search summary; page not opened) — [PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=2113718)
- A nutrient-index method cites Ramamoorthy and Bajaj (1969), weighting low/medium/high as 1/2/3. The 1969 paper itself was not found. (search summary; page not opened) — [MASU journal](https://masujournal.org/store_file/archive/102-10-12-317-324.pdf)

### Inferences
- 108 (K) is plausibly the older Ramamoorthy and Bajaj class limit commonly quoted in Indian literature (from my own background knowledge, not verified in this session). It differs from the 120 in the ICAR table. Either mark the repo values as "commonly used" with a cited source, or switch K to whichever source the owner confirms from the Methods Manual.
- A state-aware classification is the safest design. TNAU and Kerala use their own classes, so a single national cut point set is an approximation for those states.

### Gaps
- Official operational guidelines or Methods Manual text was not accessed. The owner should open the SHC Operational Guidelines / "Methods Manual: Soil Testing in India" (Department of Agriculture and Farmers Welfare) and check K, and also the OC and pH classes, which I did not research.

## 3. Kaggle Crop Recommendation Dataset (Ingle): provenance and critiques

### Takeaway
The dataset's stated provenance is that it was built by augmenting rainfall, climate and fertilizer datasets for India. Nobody I found documents real field measurement. Exactly 100 rows per crop across 22 crops (2,200 rows) and 99.5%+ accuracy under random forest are widely reported. A 2026 audit paper says the data "look augmented". I could not open the Kaggle page itself.

### Cited Findings
- A Figshare entry for a "Crop Recommendation dataset" carries the description "build by augmenting datasets of rainfall, climate and fertilizer data available for India", fields N, P, K ratios, temperature, humidity, pH, rainfall (mm), credits data gathered by ICFA, India, and names the Indian Chamber of Food and Agriculture as copyright holder. It matches the Kaggle description as I recall it; the Kaggle page was not opened. (search summary; page not opened) — [Figshare 26308696](https://figshare.com/articles/dataset/Crop_Recommendation_dataset/26308696)
- Row structure: 2,200 rows, 22 crops, 100 per crop, no missing values. (search summary of several papers; pages not opened) — [Heliyon 2024 uses a Kaggle set with 11 agricultural and 10 horticultural crops](https://doi.org/10.1016/j.heliyon.2024.e25112); [MDPI Eng Proc 82/95](https://mdpi.com/2673-4591/82/1/95)
- LEAF-Audit (2026): reproduces a published dual-model RF framework (99.55% recommendation accuracy), finds on the two public datasets that "recommendation accuracy is saturated: Random Forest (99.52%) and Naive Bayes (99.47%) are equivalent within a ±0.5-point margin, and the data look augmented". (OpenAlex abstract) — [Beyond Saturated Scores, DOI 10.59543/mwg5gs97](https://doi.org/10.59543/mwg5gs97)
- "Beyond accuracy in crop classification" (2026) uses a 2200-record crop-label benchmark, reports mean accuracy 99.59% (RF), 99.23% (XGBoost), 98.32% (FT-Transformer), and states it is "not a validated farm recommendation system"; accuracy fell to 86.96% under perturbations of 0.20 training standard deviations. It does not itself declare the data synthetic. (OpenAlex abstract) — [DOI 10.20935/acadai8570](https://doi.org/10.20935/acadai8570)
- Uncritical use: KRISHI.AI (Sci Rep 2026) uses N, P, K, pH, temperature, humidity, rainfall across 22 crop classes and reports 99.39% test accuracy with no stated concern about provenance. (OpenAlex abstract) — [DOI 10.1038/s41598-026-68815-w](https://doi.org/10.1038/s41598-026-68815-w)
- Heliyon 2024: five ML models on "a dataset sourced from the Kaggle repository" with precision up to 99.3% (AUC 1.0). (OpenAlex abstract) — [DOI 10.1016/j.heliyon.2024.e25112](https://doi.org/10.1016/j.heliyon.2024.e25112)
- One paper describes it as "collected using IoT sensors" and cites Kaggle, which is a mischaracterisation relative to the augmentation statement. (search summary; page not opened) — [MDPI Eng Proc 82/95](https://mdpi.com/2673-4591/82/1/95)
- Other Kaggle crop datasets exist that state themselves as synthetic (e.g., nishchalchandel), which is a different dataset from Ingle's. (search summary; page not opened) — [Kaggle nishchalchandel](https://www.kaggle.com/datasets/nishchalchandel/crop-recommendation)
- Papers augmenting the set with CTGAN to 3,200 rows exist, treating the original as base data. (search summary; page not opened) — [arXiv 2204.11340 and others in results](https://arxiv.org/pdf/2204.11340)

### AgriField Manipur
- AgriField-Manipur v2025.1 on IEEE DataPort (DOI 10.21227/kbpa-7d35) states that field-level values are "synthetically generated due to limited real-time sensor deployment", with behaviour following references such as IMD, NASA POWER and ICAR-NEH soil reports; variables listed were temperature, humidity, soil moisture, pH, rainfall and district-level crop suitability, and the snippet did not mention N, P, K. (search summary; page not opened) — [IEEE DataPort AgriField Manipur](https://ieee-dataport.org/documents/agrifield-manipur-hybrid-smart-farming-dataset-valley-agriculture-v20251)

### Inferences
- The Kaggle set is an augmented, not directly measured, dataset. Its near-perfect separability is consistent with augmentation by crop-specific ranges, and the 2026 audit corroborates "looks augmented", but I did not find a paper whose primary claim is a forensic proof of synthesis beyond the audit abstract. Our own repo experiments are the stronger evidence.
- Published work mostly treats it as a benchmark and reports saturated accuracy. Few authors flag provenance.

### Gaps
- The Kaggle page text, licence and download count not verified. Original author statements not read.
- Full text of LEAF-Audit not read, so exactly how it argues "augmented" (for example duplicate or distribution tests) is unknown.
- No paper found whose title or abstract directly says the Ingle dataset is "synthetic"; searches of arXiv returned nothing useful (the arXiv query returned no results).

## 4. Published real-field-data crop recommendation papers in India with measured N, P, K

### Takeaway
Genuine field studies exist but are small and mostly sensor-based. The best-sized lab-based example I found is the Pune soil laboratory study; I could not confirm its sample size.

### Cited Findings
- Idukki, Kerala: 300 cardamom + 320 black pepper + 300 coffee sensor samples (920), JXCT 7-in-1 sensor, XGBoost accuracy 91.2%. (OpenAlex abstract) — [ITEGAM-JETIA 2024](https://doi.org/10.5935/jetia.v10i49.1219)
- Pune: "real-world results from soil laboratories in Pune", with N, P, K, OC, pH, EC, 94.1% +/- 0.31% 5-fold CV accuracy, 96% holdout, SMOTE balancing. Sample size not stated in the abstract. (OpenAlex abstract) — [IJCISIM 2026](https://doi.org/10.70917/ijcisim-2026-2761)
- Mizoram: 89 samples with N, P, K (mg/kg) from a 7-in-1 soil sensor on ESP32, labels rice and maize. (search summary; page not opened) — [IEEE DataPort / Mizoram sensor dataset](https://ieee-dataport.org/keywords/smart-farming-internet-things-esp32-agriculture-dataset-soil-moisture-soil-ph-temperature)
- Zotlang, Champhai, Mizoram crop recommendation dataset collected September to November 2024; NPK content not confirmed. (search summary; page not opened) — [IEEE DataPort](https://ieee-dataport.org/documents/ai-driven-crop-recommendation-dataset-advancing-precision-farming-zotlang-champhai)
- Computers 2023: IoT-enabled soil nutrient analysis and crop recommendation model with sensors, cloud storage and an Android app; sample size not stated in the abstract. (OpenAlex abstract) — [DOI 10.3390/computers12030061](https://doi.org/10.3390/computers12030061)
- Anakapalle, Andhra Pradesh: IoT device measuring humidity, temperature, pH, N, P, K for tomato disease prediction (not crop recommendation). (OpenAlex abstract) — [Sensors 2024](https://doi.org/10.3390/s24196177)
- Soil-fertility field studies with lab-measured nutrients: 200 geo-referenced samples in Biswanath, Assam ([DOI](https://doi.org/10.9734/ijpss/2023/v35i82891)); 125 samples in Southern Telangana ([DOI](https://doi.org/10.14719/pst.10050)). (OpenAlex abstracts) These are fertility surveys, not crop recommenders.
- A dataset described as "rds_crop_soil_dataset_2020_2025" with 1,500 samples and 19 features aligned with SHC, used in a 2026 paper; its provenance (real or generated) is not stated in the abstract and should be treated as unverified. (OpenAlex abstract) — [IRJMS 2026](https://doi.org/10.47857/irjms.2026.v07i03.011474)
- A Mendeley "Soil Nutrient Dataset for Crop Advice" turned up in search; provenance not opened. — [Mendeley 6n3jjhncbp](https://data.mendeley.com/datasets/6n3jjhncbp)

### Inferences
- No paper found combines lab-measured SHC-type N, P, K with agronomist-validated crop labels at more than low thousands of samples. This is the gap the app's validation protocol could fill.

### Gaps
- Sample sizes for the Pune and Computers 2023 studies unverified. No systematic literature search was done beyond the OpenAlex queries above; Crossref and DataCite searches for datasets were not completed.
- KVK soil-test data, Agmarknet and CWC data were not researched to a usable level.
