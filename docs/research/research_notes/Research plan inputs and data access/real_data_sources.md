# Real agronomic data sources for evaluating crop recommendation in Manipur / North-East India

**Verification status for the whole note (read first).** In this session WebFetch could not resolve almost every host (data.gov.in, data.icrisat.org, dx.doi.org, zenodo.org, data.mendeley.com, ieee-dataport.org, desagri.gov.in, agrimanipur.mn.gov.in, krishi.icar.gov.in, dataful.in, agmarknet.ceda.ashoka.edu.in all returned "ENOTFOUND", i.e. outside the allowed network list). Only github.com loaded. Therefore **every entry below is UNVERIFIED (search summary only)** unless it says otherwise; the only page actually opened was the CropHarvest GitHub README. Anything I could not find is written "not found". The project owner should open each page once (from a normal network) before relying on a licence, variable name or coverage claim. Date of research: 2026-12-01.

---

## 1. Which real sources give crop yield / area / production labels for Manipur?

### Takeaway
Real Manipur yield labels exist as (a) official district-wise area-production-yield (APY) series from the Directorate of Economics & Statistics (DES, Delhi) via data.gov.in / India Data Portal / UPAg, and (b) Manipur Agriculture Department annual APY PDFs for ~9 valley and hill districts. The ICRISAT DLD is the classic research-grade district panel, but search results do not confirm Manipur is in it (one ICRISAT-linked study explicitly dropped NE states except Assam for missing variables). Expect only ~9 to 16 districts and ~25 years: a small-N, high-noise panel, not a large benchmark.

### Cited Findings

**Entry 1.1 - ICRISAT District Level Database (DLD) and dashboard** - UNVERIFIED (search summary only)
- Contents: district-level data 1966-2017 for 592 districts in 20 states per the Dataverse description; a Tata-Cornell note gives 571 districts, 20 states, 1966-2020 (the two sources disagree on counts/years). Area, production, yield file covers 20 major crops (cereals, pulses, oilseeds, cotton, sugarcane, total fruits and vegetables); crop-wise irrigated area for selected crops only; fertilizer consumption is a separate module. Granularity: district x year. "Unapportioned" = current district boundaries; "apportioned" = new districts' data returned to parent districts by area share (versions on 1966, 1991, 2001 boundaries). — [Dataverse/ICAR Krishi record](https://krishi.icar.gov.in/ohs-2.3.1/index.php/record/view/662239); [Cornell TCI](https://tci.cornell.edu/?p=1300); [ICRISAT apportioned documentation PDF](https://vdsa.icrisat.org/Include/document/all-apportioned-web-document.pdf)
- Manipur coverage: **not confirmed**. An older documentation version describes 311 districts in 19 states, 1966-67 to 2011-12 ([ICRISAT doc](https://vdsa.icrisat.org/Include/document/all-apportioned-web-document.pdf)); an ICRISAT-linked typology study excluded "north-eastern states of India (except Assam)" for lack of data on key variables ([Crop Livestock Typology record](https://krishi.icar.gov.in/ohs-2.3.1/index.php/record/view/182215)). Treat Manipur as probably absent until the state list in the DLD file is checked.
- Licence: no CC licence found; one Dataverse record says "No waiver has been selected" and defers to Dataverse terms of use ([search result summary](https://dx.doi.org/10.21421/D2/R9ENIK)). Not found otherwise.
- Access: web dashboard and downloads at data.icrisat.org/dld; scripted download through the Dataverse API at dataverse.icrisat.org; DOI cited as 10.21421/D2/XFB1BZ ([Krishi record](https://krishi.icar.gov.in/ohs-2.3.1/index.php/record/view/662239)). Format: not found (assume CSV/Excel).
- Derived reuse: a Mendeley Data release built from the unapportioned data, 560 districts, 20 states, 1990-2015 ([Mendeley](https://data.mendeley.com/datasets/ywp3y5j9vv/1)).
- Effort: low (hours) to download; the unknown is whether Manipur rows exist. Risk: old end year, district boundary changes, 20 crops only.

**Entry 1.2 - ICRISAT VDSA / VLS household panel (Village Dynamics Studies Knowledge Bank)** - UNVERIFIED (search summary only)
- Contents: long-term household survey data since 1975 for six VLS villages (Andhra Pradesh, Maharashtra) plus 42 villages in India and Bangladesh under VDSA from 2009; "differential access for different types of users", raw data with variable labels. — [VDSA Knowledge Bank poster](https://vdsa.icrisat.org/Include/posters/VDSKB.pdf); [VDSA Timeline Flyer](https://vdsa.icrisat.org/Include/posters/VDSA_Timeline_Flyer.pdf)
- Manipur coverage: **none found**; the described villages are in peninsular/semi-arid India (the SAT) and Bangladesh. Not usable for Manipur recommendation; useful only as a method template (farm-level cost, input and return panel).
- Licence/access: login-based knowledge bank, "access via request" per the flyer; one portal link was a raw IP address, so confirm the official vdsa.icrisat.org route. Format not found. An ICRISAT Dataverse record of a VDSA-derived non-farm economy household panel exists (not checked).
- Verdict: do not budget time for it for Manipur.

**Entry 1.3 - DES "District-wise, season-wise crop production statistics" on data.gov.in (OGD India)** - UNVERIFIED (search summary only)
- Contents: crop area (hectare) and production (tonnes) by district, crop, season, year. Yield must be computed. — [data.gov.in catalog entry](https://www.data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0) (listed in search results; page not opened)
- Manipur coverage and year range: **not found** (a data.gov.in Manipur-specific filter was not seen).
- Licence: Government Open Data License - India (GODL-India), gazetted Feb 2017, permits commercial and non-commercial use of non-sensitive public-funded data; text at data.gov.in/government-open-data-license-india — [Wikipedia on NDSAP/GODL](https://en.wikipedia.org/wiki/National_Data_Sharing_and_Accessibility_Policy); [data.gov.in brochure](https://data.gov.in/sites/default/files/brochure.pdf) (secondary summaries; primary Gazette text not opened).
- Access: free account on data.gov.in, API key from My Account, call with api-key=... and resource_id=...; CSV/JSON/XML via API or download. The key location in query string vs header is from a third-party client's docs, so verify — [datagovindia Python wrapper](https://pypi.org/project/datagovindia/0.4); [community post](https://community.data.gov.in/?p=113873). Note that some third-party API directories show a Bearer header; do not rely on those.
- Effort: low (half a day incl. API scripting). Risk: resource-level licence tags can differ; datasets get re-uploaded; check update date.

**Entry 1.4 - India Data Portal "Crop Wise Area Production Yield (APY)" (DES-sourced)** - UNVERIFIED (search summary only)
- Contents: district-wise area, production, yield for major and minor crops in all seasons; older record: 1997-2021, 712 districts, 35 states/UTs; a newer record: 1997-2023, 740 districts, retrieved 26 Feb 2026, source DES, extraction page listed as data.desagri.gov.in. — [India Data Portal APY](https://ckandev.indiadataportal.com/dataset/area-production-yield-apy); [resource page](https://ckandev.indiadataportal.com/dataset/area-production-yield-apy/resource/ead44f5f-6471-48ec-a488-4b5894302aaa)
- Manipur coverage: expected as a state in "35 states/UTs" but **not confirmed**; per-district completeness for Manipur not found. Note the hostname "ckandev" suggests a development instance; verify the production URL.
- Licence: **not found** ("MIT" shown for a different, state-level AIKosh dataset only; do not transfer it).
- Access: CKAN resource download, format not found. Effort: low. Best bulk candidate for the Manipur yield panel along with 1.3.

**Entry 1.5 - Unified Portal for Agricultural Statistics (UPAg, upag.gov.in) and NEDFi DataBank mirror** - UNVERIFIED (search summary only)
- UPAg launched 15 Sep 2023 by DA&FW as a central hub for crop production, market and price data — [Vikaspedia](https://en.vikaspedia.in/agriculture/agri-directory/unified-portal-for-agricultural-statistics); [Chronicle India](https://www.chronicleindia.in/current-affairs/9617-india-launches-unified-portal-for-agricultural-statistics-upag).
- NEDFi DataBank reproduces UPAg figures for Manipur: season-wise foodgrain area and production 2019-20 to 2023-24 and a district-wise foodgrain table for 2022-23; fuller pages require login — [NEDFi season-wise](https://databank.nedfi.com/node/438); [NEDFi Manipur cereals](https://databank.nedfi.com/manipur-agriculture/cereal-crops). Whether UPAg offers bulk district download is **not found**.
- Risk: foodgrain-only in the NEDFi view; login walls; licence not found.

**Entry 1.6 - Manipur Agriculture Department "Area, Production & Yield" PDFs (agrimanipur.mn.gov.in)** - UNVERIFIED (search summary only)
- Contents: district-wise tables, area in thousand ha, production in thousand MT, yield in MT/ha, for 2018-19 and 2019-20 (districts named in the 2019-20 file: Imphal East, Imphal West, Thoubal, Bishnupur, Chandel, Churachanpur, Tamenglong, Senapati, Ukhrul). Reported state paddy: about 602 thousand t, 2.58 t/ha (2018-19); about 446 thousand t, 2.35 t/ha (2019-20). — [2019-20 PDF](https://agrimanipur.mn.gov.in/wp-content/uploads/2021/08/agrimanipur.gov.in_area-production-yield-for-the-year-2019-2020.pdf); [2018-19 PDF](https://agrimanipur.mn.gov.in/wp-content/uploads/2021/08/agrimanipur.gov.in_area-production-yield-for-the-year-2018-2019.pdf)
- Format: PDF (needs table extraction). Licence: not found (state-government publication; request permission for redistribution). Other years: not found beyond these two files. The Agriculture Dept Annual Administration Report 2025-26 is a current departmental source ([Assembly PDF](https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%202025-26_Agriculture%20Department.pdf)); it reported Kharif 2025 main paddy about 164,660 ha with estimated 330,570 MT clean rice (same search summary).
- Risk: the Manipur tables show 9 districts, while Manipur had 16 districts after 2016 reorganisation; whether newer tables cover all 16 is **not found**. Also 2019-20 vs 2018-19 paddy fell ~26%, which is either a real shock or reporting noise; treat as high-uncertainty labels.

**Entry 1.7 - Commercial aggregators (IndiaStat / IndiaStatDistricts, Dataful)** - UNVERIFIED (search summary only)
- IndiaStatDistricts has district-wise rice area/production/yield by season for Manipur districts (e.g., [Chandel rice](https://www.indiastatdistricts.com/MANIPUR/chandel/agriculture/rice)); Dataful lists Manipur year-district-crop irrigated area (1998-99 to 2004-05, 2021-22 to 2023-24) ([Dataful](https://dataful.in/datasets/4066)) and district/village-wise Manipur soil health ([Dataful SHC Manipur](https://dataful.in/datasets/24077/)). Paid/subscription; redistribution terms restrict reuse; secondary sources, so use only to cross-check.

**Entry 1.8 - Mendeley Data: national crop yield dataset (Crop, Season, Crop_Year, State, Annual_Rainfall, Area, Production, Pesticide, Fertilizer, Yield)** - UNVERIFIED (search summary only)
- 27 states + 3 UTs, 1997-2020, 19,689 rows, 10 features, DOI 10.17632/ncw2vbcgnk.2 — [Mendeley](https://data.mendeley.com/datasets/ncw2vbcgnk). State level only (no district), Manipur presence not confirmed, licence not found. Inference: the row count and column list resemble the widely circulated Kaggle "India crop production" file, so check provenance before using it as a "real" benchmark; state-level data cannot support leave-district splits.

### Inferences
- The only plausible Manipur district-year yield panel is DES APY (1.3/1.4) cross-checked against Manipur Agriculture Dept PDFs (1.6); ICRISAT DLD adds long history only if Manipur rows exist.
- District reorganisation (9 hill/valley districts to 16) means the unit for leave-district splits must be fixed (pre-2016 districts or an apportioned scheme).

### Gaps
- Whether Manipur is in ICRISAT DLD, and its licence, could not be confirmed (host blocked).
- Whether DES APY for Manipur has per-district rows for all 16 districts and which years: not found.
- No source states Manipur yield at block or village level; not found.

---

## 2. Market prices, cost of cultivation, MSP

### Takeaway
Daily mandi prices for Manipur markets exist in Agmarknet, accessible through data.gov.in API and a cleaned CEDA-Ashoka mirror, but Manipur market density is low. Cost of cultivation is the weak link: the national Comprehensive Scheme (CCPC) reports exist, but I found no evidence that Manipur-specific cost series are published, so a net-return label must either use national/NE proxy costs or a primary survey.

### Cited Findings

**Entry 2.1 - Agmarknet via data.gov.in "Current Daily Price of Various Commodities from Various Markets (Mandi)"** - UNVERIFIED (search summary only)
- Daily market prices and arrivals; the India Data Portal copy lists fields: report_date, state_name, district_name, market_center, latitude, longitude, commodity, variety, arrivals_tonnes, min_price, max_price, modal_price, price_unit — [data.gov.in resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi); [India Data Portal APMC](https://ckandev.indiadataportal.com/dataset/apmc-arrivals-and-prices). Agmarknet itself covers over 300 commodities and 1,500 varieties.
- Manipur: third-party sites list daily prices for Imphal, Thoubal, Moreh, Bishenpur, Lamlong Bazaar ([NaPanta example](https://napanta.com/agri-commodity-prices/manipur/gulli/07-Jan-2025), not official). Official Manipur market list and history length: not found.
- Licence: GODL-India presumed for data.gov.in resources, but resource-level licence not verified. Agmarknet web reports (commoditywise daily report) are scrape-only without API.
- History caveat: the data.gov.in "current" resource is a rolling daily feed, not an archive; the India Data Portal copy claimed 2019-2025 (not confirmed). Historic series need the CEDA mirror (2.2) or your own daily snapshots.
- Effort: medium (API paging, state filter = Manipur, commodity name harmonisation).

**Entry 2.2 - CEDA Ashoka "Agmarknet" cleaned dataset** - UNVERIFIED (search summary only)
- Cleaned market-level Agmarknet data for about 344 commodities, populated monthly; arrivals series listed as starting 2000; warning that some markets appear under two IDs. — [CEDA Agmarknet README](https://agmarknet.ceda.ashoka.edu.in/README.html); download of raw files for individual research is mentioned. Licence: not found. Access: web download (registration not confirmed).
- Best candidate for historical Manipur modal prices; effort low-medium.

**Entry 2.3 - e-NAM** - UNVERIFIED (search summary only)
- A 2026 PIB document says the e-NAM live price dashboard is public ([PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/apr/doc2026413845801.pdf)); which Manipur mandis are integrated and any bulk/API access: **not found**. Not recommended as a primary source; Agmarknet is the practical one.

**Entry 2.4 - DES "Agricultural Prices in India" / Farm Harvest Prices (FHP)** - UNVERIFIED (search summary only)
- District-wise farm harvest prices for Manipur exist at least for 1997-98 to 2000-01 as scanned PDFs, poorly legible ([DES FHP Manipur](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_MANIPUR_98-2001-.pdf)). A 2026 release calendar for "Agricultural Prices in India" is posted ([DES calendar](https://desagri.gov.in/wp-content/uploads/2026/06/Annual-Release-Calendar-for-the-Dataset-AGRICULTURAL-PRICES-IN-INDIA.pdf)). Modern district-level FHP availability for Manipur: not found. Good for farm-gate (not mandi) price, which matters for net return.

**Entry 2.5 - DES Cost of Cultivation / Comprehensive Scheme (CCPC) and CACP price policy reports** - UNVERIFIED (search summary only)
- The Comprehensive Scheme has run since 1970-71 to estimate cost of cultivation/production of principal crops ([DES document via NABARD copy](https://www.nabard.org/auth/writereaddata/tender/pub_2810250540531866.pdf)); DES lists crops covered for 2017-20 and 2020-23 block periods ([Crops covered PDF](https://desagri.gov.in/wp-content/uploads/2022/07/Crops-Covered-under-the-Comprehensive-Scheme-in-India.pdf)). Cost concepts and state-wise figures are normally in CACP price policy reports and CCPC state tables.
- **Manipur coverage: not found.** I did not find a Manipur cost series for paddy, and the search could not tell whether Manipur is a sampled state. The only Manipur cost numbers seen are from an academic comparison of black rice vs normal rice (about Rs 11,611 vs Rs 28,721 per ha), purposive sample, not CACP ([ISAE paper](https://isaeindia.com/view-pdf/401)).
- Licence: not found; access: PDF reports download (desagri/cacp); CEIC sells state series (not Manipur seen).
- Effort: high if you must go to primary survey; Risk: this is the main blocker for a net-return label.

**Entry 2.6 - MSP announcements** - UNVERIFIED (search summary only; figures from news secondary)
- Kharif 2026-27 MSPs approved 13 May 2026; paddy (common) raised Rs 72 to Rs 2,441/qtl — [AIR News](https://www.newsonair.gov.in/cabinet-approves-msp-for-kharif-crops-for-2026-27-season/); [Daily Pioneer](https://dailypioneer.com/business/govt-hikes-paddy-msp-by-rs-72-to-rs-2441-qtl-sunflower-seed-sees-steepest-rise-at-rs-622). Primary PIB release not opened. MSP is a floor price by crop, nationally uniform; low effort (small table); of limited value as an actual Manipur farm-gate price because procurement reach in Manipur is not established here.

### Inferences
- A net-return regret label needs yield x farm-gate price - cost. Yield and price are obtainable for Manipur; cost is not, so the realistic design is crop-level cost from CACP/CCPC national or NE-state figures (documented assumption) with sensitivity analysis.

### Gaps
- No Manipur-specific cost-of-cultivation series found; no confirmation Manipur is in the Comprehensive Scheme.
- Official Manipur market list and Agmarknet history length for Manipur not found.

---

## 3. Manipur / NE institutional sources (state DES, ICAR-NEH, KVK, CAU)

### Takeaway
No structured, downloadable research dataset from Manipur DES, ICAR-NEH, KVKs or CAU Imphal was found; these are PDF-and-request sources. They are best used to get official district yield tables, agro-climatic and recommendation knowledge, and to email for data.

### Cited Findings

**Entry 3.1 - Directorate of Economics & Statistics, Manipur (des.mn.gov.in)** - UNVERIFIED (search summary only)
- DES Manipur is the state nodal statistical agency, with a District Statistical Officer in each district; annual administrative report 2025-26 exists ([DES annual admin report](https://des.mn.gov.in/wp-content/uploads/2025/05/Annual-Admin-Report-2025-march.pdf)). The "Statistical Handbook of Manipur" is referenced as a source in a Manipur University rice-yield/climate paper (1991-2024) ([search summary; NEHU DSpace](https://dspace.nehu.ac.in/server/api/core/bitstreams/ea6898d7-8ab2-4c2e-9287-e95a54da42b5/content)), but the handbook's download location and licence: not found. Access: likely email/in-person request for crop-cutting-experiment (CCE) data; CCE-level data availability: not found.

**Entry 3.2 - ICAR-RC for NEH Region (Umiam) and Manipur Centre (Lamphelpat), KVKs** - UNVERIFIED (search summary only)
- ICAR-RC NEH founded 1975, six regional centres including Lamphelpat, Manipur; KVKs in Manipur include Lamphelpat (Imphal West), Ukhrul, Chandel; ICAR-ATARI Zone-VII (Umiam) coordinates KVKs and publishes action plans/review reports — [Indian Farming NEH@50](https://epubs.icar.org.in/index.php/IndFarm/article/view/174000); [ATARI Action Plan of KVKs](https://www.icarzcu3.gov.in/book_publications/Action%20Plan%20of%20KVKs-min.pdf). No dataset portal for KVK data found. KVK Front Line Demonstration (FLD) yield and income data are reported in annual reports and may be obtainable by email to ATARI; **not found online**.

**Entry 3.3 - Central Agricultural University, Imphal (CAU)** - UNVERIFIED (search summary only)
- No CAU-published dataset found; a CAU Farmer FIRST study of 600 farm families in two Imphal East villages is cited by AGRIS ([AGRIS record](https://agris.fao.org/search/en/records/647480c02d3f560f80b17b22)); CAU Farm Magazine is a PDF newsletter ([CAU Farm Magazine](https://cau.ac.in/wp-content/uploads/2026/05/Farm-Magazine-Vol-13-No-3.pdf)). Access: email departments/principal investigators; household data sharing terms not found.

**Entry 3.4 - Soil Health Card (SHC) data** - UNVERIFIED (search summary only)
- SHC dataset on AIKosh claims soil data from 5 crore samples (file about 490 KB listed, so likely a sample) ([AIKosh SHC](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html)); data.gov.in has state/UT-wise counts of cards issued 2019-20 to 2023-24 (counts only) ([community.data.gov.in](https://community.data.gov.in/?p=118527)); Dataful lists district/village-wise Manipur soil health data (paid, secondary) ([Dataful](https://dataful.in/datasets/24077/)). Official portal soilhealth.dac.gov.in is the likely source of nutrient values but bulk/district Manipur download is **not found**.
- Use: covariates (N, P, K, pH, OC) for suitability; not yield labels.

### Gaps
- No Manipur CCE data, no block/village yields, no KVK FLD tables located online.

---

## 4. Crop-type / labelled-field benchmarks and other published datasets

### Takeaway
Crop-type benchmarks (CropHarvest, AgriFieldNet India, SICKLE) label what is grown, not what would perform best, and none found is in Manipur. They are suitable for crop-type mapping, not for yield-based recommendation evaluation; the only Manipur-specific "suitability" dataset found is synthetic.

### Cited Findings

**Entry 4.1 - CropHarvest** - VERIFIED (README opened) for size/licence/structure; India content UNVERIFIED
- 95,186 datapoints, 33,205 (35%) multiclass labels, rest binary crop/non-crop; 70,213 (74%) paired with Sentinel-2, Sentinel-1, SRTM DEM and ERA5; labels in labels.geojson (fields include harvest_date, planting_date, is_test, geometry); CC-BY-SA-4.0; features/labels hosted on Zenodo (record 7257688 cited in the search summary) — [GitHub README](https://github.com/nasaharvest/cropharvest); [NeurIPS paper](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/54229abfcfa5649e7003b83dd4755294-Paper-round2.pdf). It harmonises 20 (README: 21 in datasets.md) source datasets; India and Manipur presence: **not found** (datasets.md fetch returned 404; check labels.geojson by bounding box). Effort: low download, medium to filter. Realistic use: auxiliary crop-type pretraining only.

**Entry 4.2 - AgriFieldNet India Challenge** - UNVERIFIED (search summary only)
- 7,081 fields with Sentinel-2 cloud-free composites and ground-survey crop labels (classes include wheat, mustard, rice); hosted on Source Cooperative; torchgeo loader — [torchgeo docs](https://torchgeo.readthedocs.io/en/latest/_modules/torchgeo/datasets/agrifieldnet.html). States covered and licence: **not found**; Manipur very unlikely. Crop-type only, no yield.

**Entry 4.3 - SICKLE** - UNVERIFIED (search summary only)
- 388 plots in a delta region, 4 districts, 21 crop types, Landsat-8/Sentinel-1/Sentinel-2 time series ([arXiv 2312.00069](https://arxiv.org/pdf/2312.00069.pdf)); includes yield-related annotations per its title/abstract not verified here. Location is not NE India. Relevance: the one India dataset that pairs plot labels with remote sensing; licence not found.

**Entry 4.4 - Other India crop maps / datasets** - UNVERIFIED (search summary only)
- Karnal wheat Sentinel-2 + village-level yield estimates 2010-2022 (IEEE DataPort) ([IEEE DataPort](https://ieee-dataport.org/documents/remote-sensing-data-and-agriculture-ground-truths)); a 2025 pan-India farm-level crop identification paper (12 major crops, about 90% of cultivated area) used licensed ground truth that is not openly released ([arXiv 2507.02972](https://arxiv.org/abs/2507.02972v1)); Plantix crowd-sourced labels for AP/Telangana ([see arXiv 2507.02972 context]); a study noted there is no public national field-level crop-type map. None cover Manipur and none give recommendation labels.

**Entry 4.5 - AgriField-Manipur (IEEE DataPort) - SYNTHETIC** - UNVERIFIED (search summary only)
- Hybrid smart-farming dataset for Manipur valley agriculture, DOI 10.21227/kbpa-7d35, author Elangbam Bony Kumar Singh (Manipur Institute of Technology); daily temperature, humidity, soil moisture, soil pH, rainfall and district-level crop suitability; field values are **generated** to align with IMD, NASA POWER, ICAR-NEH, FAO and regional advisories; includes a synthetic data generator and rule-based advisory code — [IEEE DataPort listing](https://ieee-dataport.org/documents/agrifield-manipur-hybrid-smart-farming-dataset-valley-agriculture-v20251). Licence/download terms not checked (IEEE DataPort may require login). Because its suitability label is rule-generated, any model trained on it learns the rules (saturation); use only for pipeline testing/context, never as evidence of real performance.

**Entry 4.6 - Zenodo / Mendeley / Dataverse / Figshare searches for NE yield/suitability data** - UNVERIFIED (search summary only)
- Search found **no** Manipur- or NE-specific real yield/suitability dataset on Mendeley, Zenodo, Figshare or Dataverse; the closest are the national Mendeley crop-yield dataset (1.8) and the Mendeley ICRISAT-derived dataset (1.1). This is a negative result from one search, not proof of absence.

### Inferences
- Crop-type labels (cropped vs not) would reward predicting current practice; they cannot define a non-saturated "what should have been grown" label.
- For Manipur, remote-sensing labels are of low value because of cloud cover, small fragmented plots and jhum (shifting cultivation) areas; this is an agronomic judgement, not from a cited source.

### Gaps
- Whether CropHarvest or AgriFieldNet contains any NE India points; licence of AgriFieldNet, SICKLE.

---

## 5. Minimum real dataset for a non-saturated label and leave-district / leave-year splits

This section is the researcher's design inference built on the sources above (not cited facts).

### Takeaway
A defensible minimum is a district x year x crop panel of area, production and farm-gate/market price for Manipur, plus crop costs, weather and soil covariates. Roughly 9 to 16 districts, 15 to 25 years and 5 to 8 crops give a few thousand rows but very few independent districts, so splits and confidence intervals must be honest about small N.

### Inferences
**Table (minimum viable panel)**

| Block | Variables | Granularity | Rows/years | Candidate source |
|---|---|---|---|---|
| Outcome | area (ha), production (t), yield derived | district x crop x season x year | >= 9 districts (ideally 16), >= 15 years, 5-8 crops (rice kharif/rabi, maize, potato, pulses, rapeseed/mustard, pineapple/orange if available) | DES APY (1.3/1.4), Manipur Agri Dept PDFs (1.6) |
| Price | modal price Rs/qtl or farm harvest price | market/district x crop x month, aggregated to year-harvest window | same years | Agmarknet/CEDA (2.1/2.2), DES FHP (2.4) |
| Cost | cost A2/C2 or paid-out per ha by crop | crop x year (state or NE-level) | same years | CCPC/CACP (2.5) - Manipur gap |
| Weather covariates | rainfall, temperature | district x year (season) | same years | not covered by this note (IMD/NASA POWER/ERA5 from other researchers) |
| Soil/land covariates | N, P, K, pH, OC; irrigated share | district | static | SHC (3.4), irrigation tables |

**Label options and what they need**
- *District-year attainable-yield suitability*: for each district x crop, define attainable yield as a high quantile (e.g., 90th/95th percentile) of observed yield across districts/years under similar agro-climate (frontier approach), then label suitability by ratio of expected yield to attainable. Needs: yield only (1.3/1.4/1.6) plus covariates. Non-saturated because it depends on realised variation, not rules. Leave-district splits need >= 9 districts (use grouped CV; with 9 to 16 groups, report wide intervals).
- *Net-return regret*: regret = max over feasible crops of net return minus net return of the recommended crop, in a given district-year. Needs: yield x price - cost for each candidate crop, including crops not grown in that district-year (counterfactual yields must be imputed, which is a modelling assumption) - [inference]. Needs 2.1/2.2 prices and 2.5 costs; costs are the blocker.
- *Splits*: leave-district-out (spatial generalisation) and leave-year-out (e.g., hold out 2019-20 or most recent 3 years; blocked by year to avoid temporal leakage). Both feasible with >= 15 years x >= 9 districts; combine with leave-district-and-year-out for the strictest test.
- **Rough minimum**: 9 districts x 15 years x 5 crops about 675 district-crop-years; credible but only just. Preferred: 16 districts x 20+ years x 8 crops.

### Gaps
- Cost series for Manipur; counterfactual yield for crops not grown; district-boundary harmonisation across 2016 reorganisation; temporal availability of Manipur APY beyond 2019-20 was not verified.

---

## Practical request / download checklist (for the project owner)
1. data.gov.in: register, get API key, locate "District-wise, season-wise crop production statistics" resource id, filter state = Manipur, save CSV (1.3). Check the licence tag on the resource page.
2. India Data Portal APY and DES data portal (data.desagri.gov.in): download district APY 1997-2023 (1.4); check Manipur rows and licence.
3. ICRISAT DLD (data.icrisat.org/dld): download unapportioned file and check state list for Manipur (1.1). Do not pursue VDSA for Manipur (1.2).
4. Manipur Agriculture Dept and DES Manipur: download APY PDFs (1.6); email DES Manipur / Directorate of Agriculture for all-year, 16-district tables and Statistical Handbook; ask about CCE data (3.1).
5. CEDA Agmarknet mirror for Manipur markets 2000+ (2.2); start daily snapshots of the data.gov.in mandi feed now (2.1).
6. DES: Cost of Cultivation / CCPC state tables and CACP price policy reports; ask directly whether Manipur is sampled; plan a small primary cost survey with KVKs/CAU if not (2.5, 3.2, 3.3).
7. MSP table from PIB releases (2.6).
8. Use CropHarvest/AgriFieldNet only as optional auxiliary; use AgriField-Manipur only as labelled synthetic test data (4.1, 4.2, 4.5).

## Stale / discontinued / caution flags
- ICRISAT DLD ends 2017 or 2020 depending on source; VDSA portal described by a raw IP address and login; Mendeley ICRISAT derivative ends 2015.
- DES farm harvest price Manipur file covers 1997-2001 only in what was found.
- ckandev.indiadataportal.com looks like a development CKAN instance; confirm the production URL.
- Third-party aggregators (IndiaStat, Dataful, NEDFi login pages, NaPanta) are secondary and have restrictive terms.
