# Cost-of-cultivation and market-price data sources for Manipur / North-East India (for mean–CVaR crop ranking)

**Provenance and reliability caveat (read first).** This note was compiled on 2026-12-01. In this research environment WebFetch could NOT reach any of the primary hosts (desagri.gov.in, data.gov.in, agmarknet.ceda.ashoka.edu.in, mospi.gov.in, indiastat.com, epubs.icar.org.in, assembly.mn.gov.in, aercnei.aau.ac.in all failed DNS resolution). Every finding below therefore comes from WebSearch result summaries (snippets and a search-engine-model digest), not from reading the pages. Treat all of them as **UNVERIFIED (search summary only)** until opened in a browser. Items marked "(background, unverified)" are from my general prior knowledge and have no citation at all; verify before use. Page contents may also have changed since the snippets were indexed.

---

## Q1. What do the Comprehensive Scheme for Cost of Cultivation (CCPC / CS scheme, DES) and CACP publish, and does it include Manipur crops?

### Takeaway
The DES cost-of-cultivation scheme covers about 25 principal crops in 19–20 states via university "implementing agencies", with Assam (AAU Jorhat) the only confirmed North-East state. I found no evidence that Manipur has an implementing agency, so a Manipur-specific official cost series for rice, maize or the horticultural/spice crops (pineapple, ginger, turmeric, king chilli, black rice) almost certainly does not exist. Verdict: official series CANNOT give a Manipur net-return series; treat as proxy only (Assam / NE-region figures).

### Cited Findings
- The scheme "presently covers major 25 crops, including paddy, maize, pulses, oilseeds, cotton, sugarcane, onion and potato"; estimates are an input used by CACP in recommending MSP; it is implemented in 19 states through 19 universities (State Implementing Agencies) — [DES scheme page, via search summary](https://desagri.gov.in/programs-schemes/comprehensive-scheme-for-studying-cost-of-cultivation-of-principal-crops-in-india/) (unverified, not fetched).
- Scheme has run since 1971; field data collected by the Cost Accounting Method from 8,100 sample operational holdings in 19 states — [DES scheme page](https://desagri.gov.in/?p=344) (unverified).
- A parliamentary answer describes it as running through grants to 16 agricultural universities/institutions in 20 states (the 19 vs 20 states discrepancy is between sources and dates; Manipur not named in the excerpt) — [Lok Sabha question PDF via search](https://cms.neva.gov.in/NeVA/LS/FileStructure/AssemblyFiles/16/17/20190212/Starred/135.pdf) (unverified).
- Assam: scheme sanctioned to Assam Agricultural University in 1971-72; Jorhat unit collects data from 45 clusters / 450 households across five size classes — [AAU AERC-NEI page](https://aercnei.aau.ac.in/about_ccs.php) (unverified).
- DES publishes an "Updated list of Implementing Agencies" PDF; the search snippet showed only Andhra Pradesh and Assam, and I could not confirm whether Manipur, Meghalaya or Tripura appear — [DES IA list](https://desagri.gov.in/wp-content/uploads/2022/08/Updated-list-of-Implementing-Agencies-1.pdf) (unverified; must be opened to settle the Manipur question).
- DES "Manual on Cost of Cultivation Surveys" documents the methodology and cost concepts — [Manual PDF](https://desagri.gov.in/wp-content/uploads/2022/02/Manual-on-Cost-of-Cultivation-Surveys.pdf) (unverified).
- CACP cost concepts: A2 (paid-out inputs), A2+FL (adds imputed family labour), C2 (adds rental value of owned land and interest on fixed capital); CACP's MSP is uniform nationally though costs vary by state — [PRS blog on MSP](https://prsindia.org/theprsblog/explained-recent-changes-in-msps?page=253&per-page=1) (unverified); also [MoSPI COCSSO slides](https://mospi.gov.in/sites/default/files/cocsso/Break Out Session 1_28th_COCSSO.pdf) (unverified).
- State-wise cost of paddy tables are reproduced in DES "Agricultural Statistics at a Glance" (table 2.73(a), state-wise projected A2+FL cost of paddy and wheat) — [Ag Stats at a Glance 2024](https://desagri.gov.in/wp-content/uploads/2025/11/Agricultural-Statistics-at-a-Glance-2024_कृषि-सांख्यिकी-एक-झलक-2024.pdf) (unverified); Indiastat holds state-wise paddy cost tables incl. a "North East States" cost-per-hectare table for 2019-20 (paywalled, values not seen) — [Indiastat NE table](https://www.indiastat.com/table/template/north-east-region/agriculture/selected-state-wise-estimates-cost-cultivation-per/1426644).
- CACP Price Policy report (2018) found NE farmers "hardly" receive MSP because FCI procurement is absent in major NE rice states; recommended raising permissible paddy moisture for NE from 14% to 16% — [Hindustan Times via PressReader](https://www.pressreader.com/india/hindustan-times-lucknow/20180708/281977493379688) (secondary, unverified).

### Inferences
- Because the scheme is university-based and Manipur has no confirmed IA, the most probable situation is: Manipur crops absent; ginger, turmeric, king chilli, pineapple, black rice absent from the 25-crop list in any state (the principal-crop list is cereals/pulses/oilseeds/fibre/sugarcane/onion/potato in the snippet).
- Assam (AAU) is the nearest official proxy for paddy; Assam/NE-region costs reflect valley rainfed rice with different labour/wage structure from Manipur's Imphal valley, so a transfer factor and sensitivity analysis are required (see Q6).
- CACP only reports state costs for crops in the scheme; no CACP MSP exists for ginger/turmeric/chilli/pineapple (turmeric/ginger are not MSP crops; (background, unverified)).

### Gaps
- Whether Manipur appears in the DES implementing-agency list, and whether any historical (pre-2000s) Manipur cost data exists — host unreachable; open the IA list and the CACP Kharif price-policy tables directly. Alternatively file an RTI/email to DES (see Q6).
- Actual A2+FL/C2 values for Assam and other NE states — only available in the PDFs/Indiastat, not seen.

---

## Q2. Agmarknet / data.gov.in / e-NAM / NHB prices: is historic daily/monthly data available for Manipur markets, and how do you get the history?

### Takeaway
Agmarknet daily mandi prices are the only open, daily, market-level price source, and CEDA (Ashoka) provides the best cleaned bulk historical download (2000–2023). But Manipur coverage looks thin (few markets, few commodities, gaps), and e-NAM adds essentially nothing for Manipur. Expect usable Manipur series for a handful of commodities only (e.g. potato, onion, some vegetables, possibly paddy/maize/ginger with many gaps). Must be tested empirically.

### Cited Findings
- CEDA "Agri Market Data" portal: cleaned Agmarknet daily price and arrival data at market level for 344 commodities across 650+ districts; unique by date-market-commodity-variety-grade; districts matched to Census 2011; users may download/display for non-commercial use at no cost, and should cite "CEDA Agri Market Data (CEDA-AMD), 2000-2023"; no warranties — [CEDA README](https://agmarknet.ceda.ashoka.edu.in/README.html) and [CEDA download page](https://agmarknet.ceda.ashoka.edu.in/home/download) (unverified; date range 2000–2023 from the citation string only; Manipur coverage not confirmed).
- data.gov.in resource "Current Daily Price of Various Commodities from Various Markets (Mandi)": daily wholesale max/min/modal price generated via the Agmarknet portal, Open Government Licence – India; the resource page states no API currently exists and offers a "Request API" button — [data.gov.in resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) (unverified). (Background, unverified: the same resource is exposed through the data.gov.in "resource" JSON API with a free API key, returning only recent data and capped records per call; confirm.)
- Related data.gov.in resource: "Variety-wise daily market prices data of commodity" — [data.gov.in](https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity); older daily wholesale/retail series "upto April 2015" exist, e.g. [Urad dal](https://www.data.gov.in/resource/daily-wholesale-price-urad-dal-upto-april-2015), [Potato retail](https://data.gov.in/resource/daily-retail-price-potato-upto-april-2015) (unverified).
- Ministry guidance now points users to the Agmarknet 2.0 dashboard / UPAg portal for current mandi prices — [india.gov.in](https://www.india.gov.in/category/agriculture-rural-environment/subcategory/agricultural-produce/details/prices-arrival-reports-agmarknet) (unverified).
- Mirrors/alternatives: a Mendeley Data set combining Agmarknet with IMD weather covering 2014–2024 ([Mendeley](https://data.mendeley.com/datasets/ds9jmxp9zy)); a GitHub scraper by iancovert whose author noted (as of 2017) only one day could be downloaded per request ([GitHub](https://github.com/iancovert/Agmarknet)). I found no Kaggle or Zenodo mirror covering 2000–2023 (search found none, not proof of absence).
- Manipur thinness signals (aggregator snapshots, not Agmarknet itself): one aggregator showed Imphal mandi with only potato available, last update 5 Nov 2025 — [Bharat Kheti](https://www.bharatkheti.com/mandi/manipur/imphal-west/imphal); another shows Imphal rows (potato, onion, cabbage, 17 Apr 2024) — [Commodity Online](https://www.commodityonline.com/mandiprices/state/manipur); NaPanta lists Lamlong Bazaar, Moreh, Imphal, Thoubal, Bishenpur — [NaPanta Imphal paddy page](https://www.napanta.com/commodity-agri-market/manipur/paddy-common/imphal). These are third-party listings, unreliable for research and with ToS limits; use only as hints for which markets/commodities exist.
- e-NAM: 1,656 mandis integrated in 23 states + 4 UTs by March 2026; Manipur is listed among states that amended APMC rules to enable e-trading, but I could not confirm any live Manipur mandi — [Lokmat/DD News report](https://www.lokmattimes.com/business/digital-agri-push-e-nam-integrates-1656-mandis-facilitates-rs-484-lakh-crore-trade) and [Rajya Sabha reply](https://rsdebate.nic.in/bitstream/123456789/747257/1/PQ_263_02022024_S14_p93_p95.pdf) (unverified); IMPRI commentary says only ~35–40% of integrated mandis do active e-trade — [IMPRI](https://www.impriindia.com/centres/center-for-the-study-for-finance-and-economics/e-nam-vs-mandis-why-asymmetric-quality-testing-limits-price-arbitrage-for-farmers/) (secondary).
- DES publishes annual "Agricultural Prices in India" (annual series since 1975; release calendar published) — [DES release calendar 2026](https://desagri.gov.in/wp-content/uploads/2026/06/Annual-Release-Calendar-for-the-Dataset-AGRICULTURAL-PRICES-IN-INDIA.pdf) (unverified).
- DES "Farm Harvest Prices of Principal Crops in India" has state-wise tables: 2022-23 edition gives state-wise averages 2019-20 to 2022-23 plus district-wise 2022-23; 2023-24 edition gives 2020-21 to 2023-24; older Manipur-specific FHP tables exist (e.g. 2004-05 ginger Rs 650/q, chilli Rs 9,000/q; 2006-07 maize Rs 533/q) — [FHP 2023-24](https://desagri.gov.in/wp-content/uploads/2025/06/Farm-Harvest-Prices-of-Principal-Crops-in-India-2023-24-PDF.pdf), [FHP 2022-23](https://desagri.gov.in/wp-content/uploads/2024/04/FHP-Publication-for-the-Year-2022-23.pdf), [FHP Manipur 98-2001](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_MANIPUR_98-2001-.pdf), [Manipur-3](https://desagri.gov.in/wp-content/uploads/2021/04/Manipur-3.pdf) (all unverified). FHP is the best candidate for a Manipur FARM-GATE price series (annual, state-level, crops incl. ginger, chilli, maize, paddy).
- Indiastat lists Manipur series for farm harvest prices, wholesale, retail, MSP, fertiliser prices (navigation pages only, paywalled) — [Indiastat Manipur agricultural prices](https://www.indiastat.com/Manipur-state/data/agriculture/agricultural-prices).

### Inferences
- Recommended access routes, in order: (1) CEDA bulk download, filter state == Manipur, then count market-months per commodity before committing; (2) DES FHP PDFs for farm-gate state-level annual prices (hand-extract or table-parse); (3) data.gov.in API for 2024–26 top-up if a key works; (4) scrape Agmarknet only if terms allow (check portal terms; NIC/Agmarknet terms not verified).
- Monthly aggregation (median of modal prices per market-month, deflated by CPI-AL/CPI) is likely needed for a CVaR on price risk, since daily Manipur data will be sparse. Hortic spices (king chilli, turmeric, ginger) probably appear rarely or only as "Ginger(Green)" etc. (unverified; test).
- CEDA's non-commercial licence suits an academic paper; redistribution of raw data in the app's repo should be avoided (store scripts + checksums, not data).

### Gaps
- Number of Manipur markets, commodities and years in CEDA/Agmarknet — cannot be known without downloading (hosts blocked here).
- NHB market-information / horticulture price data for Manipur: search returned nothing; NHB (nhb.gov.in) not reached. (Background, unverified: NHB publishes horticultural statistics at a Glance and MIS price feeds for selected metro markets, not NE.)
- Dept. of Consumer Affairs retail price monitoring (price reporting centres; Imphal believed to be one) — not researched/verified.
- Agmarknet bulk/scraping terms of use not checked.

---

## Q3. Yields, MSP and input prices

### Takeaway
Manipur area-production-yield is available from the state Agriculture Department and DES-linked portals (including recent 2025-26 administrative report figures), so yields are the easiest component. MSP exists only for notified crops (paddy, maize, pulses, etc.), is nationally uniform, and is largely not realised in NE. Input prices (fertiliser, wages) must be taken from national/state series or surveys.

### Cited Findings
- Manipur Agriculture Department publishes area-production-yield PDFs (2018-19, 2019-20): gross cropped area 351.88 thousand ha (2018-19) and 292.52 (2019-20); cropping intensity 151.3% and 153.3% — [2018-19 PDF](https://agrimanipur.mn.gov.in/wp-content/uploads/2021/08/agrimanipur.gov.in_area-production-yield-for-the-year-2018-2019.pdf), [2019-20 PDF](https://agrimanipur.mn.gov.in/wp-content/uploads/2021/08/agrimanipur.gov.in_area-production-yield-for-the-year-2019-2020.pdf) (search summary; unverified).
- Agriculture Department Annual Administrative Report 2025-26: Kharif 2025 paddy area est. 1,64,660 ha, production 3,30,570 MT clean rice; maize 16,690 ha, 38,090 MT — [Manipur Assembly report](https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%202025-26_Agriculture%20Department.pdf) (unverified; figures are "estimated").
- Horticulture department reports/budget docs also exist — [Horticulture AA Report 2025-26](https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%20Horticulture%20&%20Soil%20Conservation%202025%2026.pdf), [DMD-43 2026-27](https://manipur.gov.in/wp-content/uploads/2026/03/DMD-43_2026-27.pdf), and a CAG performance audit of D&PH Manipur 2019-20 — [CAG report](https://cag.gov.in/uploads/download_audit_report/2022/Report-No.-3-of-2022-PA-on-D&PH-2019-20-Manipur-(27-01-2023)-066baf275a5d607.41541654.pdf) (all unverified; contents not read).
- NEDFI databank mirrors UPAg foodgrains data for Manipur (2019-20 to 2023-24) but units appear inconsistent with the state's own tables (flagged by the search digest) — [NEDFI databank](https://databank.nedfi.com/node/438).
- MSP by state is listed on Indiastat for Manipur — [Indiastat MSP](https://www.indiastat.com/Manipur-state/data/agriculture/minimum-support-prices); MSPs are single national figures per crop, so Manipur MSP = national MSP for notified crops (background, unverified; confirm on CACP/DoA&FW). NE farmers rarely realise MSP due to no FCI procurement (see Q1 source).
- Indiastat also carries Manipur fertiliser prices and the state-wise "Cost of Cultivation/Production" category (paywalled, empty in snippet) — [Indiastat](https://www.indiastat.com/Manipur-state/data/agriculture).
- NABARD State Focus Paper Manipur 2024-25 (district credit potential, unit costs/ financing norms, cropping data) — [NEDFI-hosted PDF](https://databank.nedfi.com/sites/default/files/2025-09/State%20Focus%20Paper%20Manipur%2C%202024-25.pdf) (unverified; likely contains indicative unit costs per crop from NABARD scale-of-finance, a useful cross-check but not survey cost data).

### Inferences
- Net return per hectare = FHP (farm-gate) × yield − cost; the yield and FHP components can be Manipur-specific, only cost is missing, which localises the proxy problem to the cost term.
- Because of the 2023–24 conflict in Manipur (background, unverified), 2023-26 area/production figures are "estimates" and may be affected; consider excluding or flagging post-2023 years in the CVaR sample.
- Scale-of-finance (district-level technical sanctions by SLTC, via NABARD) gives Manipur-specific indicative cost per hectare including for horticulture crops — worth requesting (background, unverified).

### Gaps
- Crop-wise yields for pineapple, ginger, turmeric, king chilli, black rice (not in snippets; open the agrimanipur PDFs / horticulture department sheets).
- Annual series length: only 2018-19/2019-20 PDFs located; longer yield history (e.g., 2000–2024) requires DES Ag Stats at a Glance / Land Use Statistics or the state Statistical Handbook, not located.
- Input price series for Manipur (fertiliser retail price, agricultural wage) — not found beyond Indiastat listings.

---

## Q4. NSSO SAS, NABARD NAFIS, state economic surveys / handbook, Manipur Directorate of Agriculture, ICAR-NEH, CAU Imphal

### Takeaway
NSS SAS (77th round, 2018-19) and NAFIS 2016-17 give state-level agricultural household income and cost data (not crop-wise cost series, though SAS unit-level data include crop-wise receipts/expenses and are the best route to a Manipur-derived cost proxy). Manipur-specific figures were not retrievable here.

### Cited Findings
- NSS 77th round SAS of agricultural households (Jul 2018–Jun 2019): national average monthly income per agricultural household Rs 8,337; unit-level data are in the MoSPI microdata catalogue — [MoSPI microdata catalog 157](https://microdata.gov.in/NADA/index.php/catalog/157/variable/V789) and [statistical note](https://ras.org.in/articles/266/pdf/Situation_Assessment_Survey_of_Agricultural_Households_2019_A_Statistical_Note.pdf) (unverified). Agricultural household defined as ≥1 self-employed member in agriculture and >Rs 4,000 agricultural output in last 365 days.
- States such as Nagaland published their own state report from the 77th round via their DES — [Morung Express](https://morungexpress.com/6625-of-rural-households-in-nagaland-classified-as-agricultural-nss-survey); I did not find an equivalent Manipur report (may exist).
- NAFIS 2016-17 (NABARD Research Study 32): >40,000 households, 55% agricultural; crop-year 2015-16; national monthly agricultural household income Rs 8,931; cultivation 35% of income; critics say its agricultural-household threshold is higher than NSSO's — [NABARD NAFIS study record](https://krishi.icar.gov.in/ohs-2.3.1/index.php/record/view/790954), [Down to Earth](https://www.downtoearth.org.in/agriculture/in-4-years-farmers-income-has-increased-by-just-rs-2-505-per-month-nabard-report-61410) (unverified). Manipur-specific NAFIS values not found.
- NSS 70th round (2013) SAS: (background, unverified) also provides state-wise crop-wise receipts, paid-out expenses; relevant to Manipur paddy; confirm availability on microdata.gov.in.
- Manipur Directorate of Economics & Statistics Statistical Handbook: not located by search (see Gaps). Indiastat holds state agriculture tables from it (paywalled).
- ICAR-NEH Region (Umiam) and CAU Imphal: no direct dataset located; CAU Imphal theses via KrishiKosh contain farm-survey cost data (see Q5).

### Inferences
- The most defensible "Manipur-derived" cost proxy: microdata of NSS 77th (or 70th) round for Manipur paddy cultivators (few sample households: sample size per crop for Manipur likely small; check) combined with Assam CCS cost structure.
- NAFIS and SAS are household-income aggregates, so they validate the level of net returns rather than supply crop-wise costs.

### Gaps
- Manipur-specific SAS 77th report/microdata sample sizes; Statistical Handbook of Manipur (latest edition and whether it has cost/price tables); ICAR-NEH Umiam publications with cost data; CAU Imphal datasets — hosts not reachable or searches returned nothing.

---

## Q5. Academic papers with Manipur cost/returns usable as proxies

### Takeaway
There is a modest literature: rice (incl. black rice/chakhao) and pineapple have multiple Manipur farm-survey studies; ginger, turmeric and king chilli have none surfaced. Studies differ in year, cost concept and districts, so they work as cross-checks and prior ranges for sensitivity analysis, not as time series.

### Cited Findings
- Black rice (chakhao), Imphal West/East, 140 farmers (published 2023): average total cost Rs 143,883.82/ha, net returns Rs 100,174.06/ha, input–output ratio 1.70 — [ResearchGate: Profitability of Black Rice, Manipur](https://researchgate.net/profile/Manish-Sharma-197/publication/376147217_Profitability_of_Black_Rice_Evidence_from_Manipur_India/links/656dace7ce88b8703131c1f1/Profitability-of-Black-Rice-Evidence-from-Manipur-India.pdf); a related 180-grower study (2022-23) found black rice benefit–cost ratio higher than normal rice, normal rice's higher cost driven by machinery and labour — [Economic Affairs](https://indianjournals.com/article/eaj-68-1-021) (search summaries; unverified).
- Improved rice varieties adoption, six Manipur districts (2018 data): adopters' cost Rs 46,975/ha vs 43,242/ha for non-adopters; human labour >50% of cost — [IJHF article](https://epubs.icar.org.in/index.php/IJHF/article/view/84063) and [FAO AGRIS record](https://agris.fao.org/search/fr/records/64747360a4e07c0bc4c0245b) (unverified).
- Himachal vs Manipur rice (2011-12 data): small Manipur farms received Rs 1,200/q vs cost Rs 1,202/q — not viable — [IJHF](https://epubs.icar.org.in/index.php/IJHF/article/view/77108) (unverified).
- Sustainability of rice farming in Manipur (CAU Imphal thesis, 2016): Thoubal vs Senapati cost comparison; concludes rice farming profitable — [KrishiKosh](https://krishikosh.egranth.ac.in/handle/1/5810192607) (unverified).
- Imphal West KVK-type estimate: traditional paddy cost Rs 62,630/ha (older; source in search results was unattributed in snippet; treat cautiously) — see search result list [IJHF Vol 29(2)](https://www.kiran.nic.in/pdf/IJHF/Vol29_2/4.pdf) (unverified attribution).
- Pineapple Manipur: 2016 IJHF study B:C about 1.23 (summer) and 1.24 (winter), C2 about Rs 54,507/ha (summer) (digest flagged winter-cost inconsistency between abstract and full text) — [IJHF Pineapple](https://epubs.icar.org.in/index.php/IJHF/article/view/58586) and [full PDF](https://kiran.nic.in/pdf/IJHF/Vol29_1/9.Analysis of Cost and Returns of the Pineapple Cultivation in Manipur.pdf); 2022 Economic Affairs study (Senapati, Churachandpur) B:C 1.71 with marketing problems — [Economic Affairs](https://indianjournals.com/article/eaj-67-5-018) (unverified).
- Ginger/turmeric/king chilli: no Manipur cost/B:C figure found; CAU Imphal agribusiness MBA thesis reportedly covers cost and B:C of four crops including turmeric (figures not seen) — [KrishiKosh bitstream](https://krishikosh.egranth.ac.in/server/api/core/bitstreams/ec32b4b4-a0f7-41d7-a774-3342c752ba73/content); SFAC NE value-chain analysis has ginger/turmeric/Naga chilli chapters — [SlideShare](https://fr.slideshare.net/afreenrahman/sfac-value-chainanalysis); Plant Archives 2020 paper compares horticultural crops in Manipur and Nagaland — [Plant Archives](https://www.plantarchives.org/20-2/9095-9103%20(6625).pdf) (all unverified).

### Inferences
- These papers give point estimates (single year, cross-section). They cannot give time variation of cost, so cost in the mean–CVaR model should be treated as a (scenario/interval) parameter, with price and yield providing the stochastic variation.
- Rice cost range across Manipur studies spans about Rs 43k to 144k/ha (different years, cost concepts, varieties); inflate to a common base year using a CPI/WPI-based input index before comparing.

### Gaps
- Studies for maize, ginger, turmeric, king chilli, large cardamom, passion fruit, kiwi, etc. in Manipur: not found (limited search budget; search "Indian Journal of Hill Farming ginger Manipur", "Naga chilli economics", IJAE).
- None of the studies were opened, so sample years, cost concepts (A1/A2/B/C) and exact figures need verification from full texts.

---

## Q6. Ranked source list, verdicts, and fallback plan

### Takeaway
A defensible Manipur net-return series can be built only as a hybrid: Manipur-specific yield and price (FHP/Agmarknet) with proxy-based cost (Assam CCS + Manipur micro-studies + NSS/NABARD scale-of-finance) and an explicit sensitivity design. Official Manipur cost-of-cultivation series does not appear to exist.

### Cited Findings
(see Q1–Q5 for citations; this section collates)

**Ranked sources ("top notch first")**

| Rank | Source | Gives | Manipur-specific? | Access | Verdict |
|---|---|---|---|---|---|
| 1 | DES Farm Harvest Prices of Principal Crops (desagri.gov.in) | Annual state/district farm-gate prices | Yes (state tables; crops incl. paddy, maize, ginger, chilli) | PDF download, free; likely Govt open data terms | Best farm-gate price source; annual only, series must be assembled from editions |
| 2 | CEDA Agri Market Data (Ashoka) | Cleaned Agmarknet daily mandi prices/arrivals 2000–2023 | Yes, filterable, but coverage thin (to be measured) | Free web download, non-commercial, cite CEDA-AMD | Best mandi price history; test Manipur density |
| 3 | Agmarknet / data.gov.in mandi resources / UPAg | Daily min/max/modal prices, recent | Yes but sparse | data.gov.in (API request button; Open Govt Licence India); Agmarknet 2.0 | Top-up for 2024–26; no deep history |
| 4 | Manipur Agriculture / Horticulture Dept (agrimanipur.mn.gov.in; Assembly admin reports) | Area, production, yield | Yes | PDFs; RTI for older/crop-wise | Yields: good |
| 5 | DES CCS cost-of-cultivation (CACP price policy reports, Ag Stats at a Glance) | A2+FL/C2 per ha | Assam only in NE (Manipur unconfirmed) | PDF, free | Proxy only |
| 6 | NSS 77th round SAS (microdata.gov.in) | HH-level crop-wise receipts/costs | Yes (state sample; small n) | Microdata registration, free | Best Manipur-derived cost check; effortful |
| 7 | Academic Manipur studies (IJHF, Economic Affairs, CAU theses) | Point cost/return estimates | Yes | Journal/open repositories | Calibration and sensitivity range |
| 8 | NABARD State Focus Paper / SLTC scale of finance | Indicative unit cost/ha by crop | Yes | PDF; request to NABARD Manipur RO | Cheap Manipur-specific anchor, not survey based |
| 9 | NAFIS 2016-17 | HH income | Possibly state-level | Report | Validation only |
| 10 | e-NAM / NHB MIS | Prices | No evidence for Manipur | — | Not useful |
| 11 | Aggregators (NaPanta, Bharat Kheti, Commodity Online) | Scraped Agmarknet | Yes | Terms restrictive | Do not use for research data; only to discover markets |

**Fallback plan if no Manipur cost series exists (design)**
1. Cost anchor C_base(crop): from Manipur micro-studies (inflated to base year) where available (rice, black rice, pineapple); otherwise Assam CCS C2/A2+FL (paddy, maize) and NABARD scale-of-finance for horticulture; for ginger/turmeric/king chilli use Assam/Meghalaya/Mizoram/Nagaland studies or national NHB/ICAR benchmarks.
2. Cost indexing over time: scale C_base by an input-cost index (fertiliser, wage CPI-AL, diesel) so that cost varies deterministically with years; do not treat cost as random unless sample evidence exists.
3. Sensitivity grid: multiplicative cost multiplier m in {0.7, 0.85, 1.0, 1.15, 1.3, 1.5}; family-labour treated three ways (A2, A2+FL, C2); report rank stability (Kendall tau, top-k overlap) of mean-CVaR ranking across the grid; report break-even multiplier at which each crop's rank changes.
4. Proxy-source swap: re-run ranking using (a) Manipur micro-study costs, (b) Assam CCS costs, (c) NABARD scale-of-finance; compare.
5. Price/yield uncertainty: CVaR at alpha in {0.05, 0.10}; bootstrap over years; separate price-only and yield-only risk; flag short Manipur series (annual FHP gives few observations: use block bootstrap, and/or monthly Agmarknet).
6. Primary-data options: file RTIs (to DES, Manipur Directorate of Agriculture/Horticulture, Manipur DES) for any state-level cost of cultivation, FHP series and crop-cutting yields; request SLTC scale-of-finance sheets; consider a small farmer survey (n≈100–150) in Imphal valley for black rice/ginger/king chilli.

### Inferences
- The paper should state plainly that costs are proxy-based, and present the ranking as conditional on a cost scenario set; the robustness figure (rank stability across cost multiplier) is the key honesty device.
- Crops without any price series (e.g., black rice, king chilli) will need price proxies (Agmarknet commodity analogues, or farm survey / Manipur FCS price notes) and should be flagged "data-poor"; they may need to be excluded from CVaR ranking or ranked with wide intervals.

### Gaps
- RTI route details (portal rtionline.gov.in for central bodies; Manipur state RTI process) are from background knowledge only (unverified); no source fetched.
- Licence/terms for DES publications, Agmarknet scraping and NSS microdata not verified.
- All figures here need verification once the target hosts (desagri.gov.in, data.gov.in, CEDA, mospi/microdata, indiastat, epubs.icar.org.in, assembly.mn.gov.in) are accessible; they were blocked by the session network allowlist.
