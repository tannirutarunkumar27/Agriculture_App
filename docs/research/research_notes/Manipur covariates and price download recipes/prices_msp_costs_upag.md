# Manipur crop price, MSP and cost data: UPAg and complementary sources (download recipes, as of 2026-12-03)

Method and honesty note. Only WebSearch worked in this environment. WebFetch failed (DNS/proxy block) for agmarknet.ceda.ashoka.edu.in, desagri.gov.in, data.gov.in, rdrr.io, dev.to. No official page was opened, so everything marked CONFIRMED rests on a search-result snippet, not on a full page read. Items marked RECALLED are from model memory and are unverified; the user must check them on the live site. No resource id, column name or number below has been invented; where a figure comes from a third-party example it is labelled as such. The user needs to allow the blocked hosts (or run the steps locally) to verify the recipes.

Tag legend: [C] = confirmed from a returned search result (snippet level); [R] = recalled/unverified; [X] = third-party/secondary source, treat as unverified.

## Q1. Shortest path to a Manipur crop price series for 2010-2024, and which crops will be missing

### Takeaway
The shortest path is: (1) the CEDA Ashoka cleaned Agmarknet file for state = Manipur (history from about 2000/2001 to 2023, monthly updates), to get daily market-level prices where a Manipur market reported; (2) DES Farm Harvest Prices PDFs for state-wise (and some district-wise) harvest prices of principal crops by year; (3) MSP tables as a price floor for paddy, maize, pulses, rapeseed-mustard. Manipur has few Agmarknet-reporting markets, so expect gaps, and no source I could confirm gives a complete 2010-2024 Manipur series for all crops in the user's crop-wise file.

### Cited Findings

**CEDA Ashoka cleaned Agmarknet (CEDA-AMD)**
- [C] The CEDA Agri Market Data portal publishes daily prices and arrivals from government-regulated mandis; one source says data since 2001, another says 2000; "over 300 commodities from over 2700 mandis"; updated monthly. The sources disagree on the start year. — [CEDA data portal](https://ceda.ashoka.edu.in/data-portal/), [CEDA README](https://agmarknet.ceda.ashoka.edu.in/README.html), [Ashoka insights](https://www.ashoka.edu.in/insights-from-digital-data/)
- [C] Cleaning: the price dataset is made unique at date x market x commodity x variety x grade; some commodities were listed with two IDs which splits their data. — [CEDA README](https://agmarknet.ceda.ashoka.edu.in/README.html)
- [C] The README says market-level mapping, including Census 2011 district matches, can be seen in the raw data available for download; fields include state, district, market, commodity and Census 2011 codes. — [CEDA README](https://agmarknet.ceda.ashoka.edu.in/README.html)
- [C] The download page asks to cite "CEDA Agri Market Data (CEDA-AMD), 2000-2023", Centre for Economic Data & Analysis, Ashoka University; free download for non-commercial purposes subject to limitations. — [download page](https://agmarknet.ceda.ashoka.edu.in/home/download), [CEDA API terms](https://ceda.ashoka.edu.in/api-terms-conditions/)
- [C] A CEDA page describes one-click spreadsheet downloads for a state. — [CEDA data portal](https://ceda.ashoka.edu.in/data-portal/)

**Agmarknet raw / official**
- [C] India.gov.in points to the Agmarknet 2.0 Dashboard or the UPAg portal for daily mandi prices and arrivals. — [India.gov.in Agmarknet entry](https://www.india.gov.in/category/agriculture-rural-environment/subcategory/agricultural-produce/details/prices-arrival-reports-agmarknet)
- [C] The legacy commodity-wise daily report page is cited as agmarknet.gov.in/PriceAndArrivals/CommoditywiseDailyReport.aspx. — [India Data Portal listing](https://ckandev.indiadataportal.com/ca/dataset/agriculture-marketing/resource/5a884f82-a20d-4ea2-ba35-9b94a1cc3c67)

**Manipur market coverage evidence**
- [X] Aggregator sites list Manipur markets (Imphal, Lamlong Bazaar, Thoubal, Bishenpur, Moreh) with min/avg/max price tables; one aggregator's Imphal page shows the market as owned by Imphal Municipal Corporation, APMC fields mostly blank, and only potato tracked. This is not an official Agmarknet confirmation. — [Bharatkheti Imphal](https://www.bharatkheti.com/mandi/manipur/imphal-west/imphal), [NaPanta Manipur](https://www.napanta.com/agri-commodity-prices/manipur/millets/11-Apr-2026)

**DES Farm Harvest Prices (FHP)** (detail in Q5 below)
- [C] DES publishes FHP of principal crops, with state-wise weighted average prices and district-wise sections in several editions; prices in Rs per quintal; district prices compiled at district headquarters from state governments' data. — [FHP 2023-24](https://desagri.gov.in/wp-content/uploads/2025/06/Farm-Harvest-Prices-of-Principal-Crops-in-India-2023-24-PDF.pdf), [FHP 2016-17](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_2016-17.pdf)

### Inferences
- Likely Manipur-specific series: paddy (rice), some pulses and rapeseed-mustard could appear in FHP; Agmarknet in Manipur is probably dominated by vegetables, potato, fruit, ginger and dry fish rather than field-crop grain. [R, not verified]. Expect missing or sparse: maize, pulses (arhar, urad, moong, lentil), oilseeds (rapeseed-mustard, soybean, sesamum), sugarcane (prices not mandi-traded), jute/others, and most horticulture categories in the user's crop-wise file.
- Practical recipe: pull CEDA data filtered to Manipur, tabulate `commodity x year x month` counts of observations first (coverage audit), then decide which crops can carry a price-risk term. For crops with no mandi series, fall back to FHP state series, then to MSP (floor price) and flag the crop as "price from policy only".
- Use CEDA for 2010-2023 and the data.gov.in snapshot script (Q4) to extend to 2024-2026; CEDA's last year in the citation is 2023.
- RECALLED recipe for CEDA download [R]: open https://agmarknet.ceda.ashoka.edu.in/home/download, choose commodity (and state/market), download CSV/XLSX; the page may offer a per-state bundle. Exact controls were not verifiable.

### Gaps
- Exact CEDA download click-path, file format (CSV vs XLSX), column list, and whether Manipur markets exist and from which year: could not be confirmed (host unreachable).
- Official Agmarknet confirmation of which Manipur markets/commodities report: not found.
- Whether a Manipur FHP table exists in each edition: not confirmed.

## Q2. Is there a Manipur-specific cost-of-cultivation series? Best documented proxy

### Takeaway
I found no confirmed Manipur-specific cost-of-cultivation series. The national Comprehensive Scheme covers 25 crops across 19 states; whether Manipur is among them could not be confirmed, and CACP uses an all-India weighted average cost for MSP. The best documented proxy is national/major-state CoC from CACP reports scaled over time by WPI fertiliser/input indices, plus NABARD unit-cost and scale-of-finance figures for Manipur.

### Cited Findings
- [C] The DES Comprehensive Scheme covers 25 crops (paddy, wheat, jowar, bajra, maize, ragi, barley, moong, urad, arhar, gram, lentil, groundnut, rapeseed and mustard, nigerseed, safflower, soyabean, sunflower, sesamum, cotton, jute, sugarcane, onion, potato, coconut), crops chosen for three-year block periods; data collected by Implementing Agencies on cost accounting method from 8,100 operational holdings in 19 states. Manipur's participation not shown. — [DES scheme page](https://desagri.gov.in/programs-schemes/comprehensive-scheme-for-studying-cost-of-cultivation-of-principal-crops-in-india/), [DES scheme (older page)](https://desagri.gov.in/?p=344)
- [C] DES has a document "Crops Covered under the Comprehensive Scheme in India" (block periods 2017-20 and 2020-23) which should list state-by-crop coverage; the Manipur rows were not visible. — [DES PDF](https://desagri.gov.in/wp-content/uploads/2022/07/Crops-Covered-under-the-Comprehensive-Scheme-in-India.pdf)
- [C] DES RTI reply (2020): CACP uses all-India weighted average cost of production and recommends a uniform MSP for all states; CoC data are available with a two-year lag, requester directed to CACP. — [DES RTI reply](https://desagri.gov.in/wp-content/uploads/2021/05/RTI-Reply-29.10.2020.pdf) and related [RTI](https://desagri.gov.in/wp-content/uploads/2021/05/Upendra-Chaudhary-RTI-23rd-July-2020.pdf)
- [C] DES hosts cost-of-cultivation estimates and an archive by year, plus a manual on CoC surveys. — [CoC estimates](https://desagri.gov.in/document-report-category/cost-of-cultivation-production-estimates), [archive](https://desagri.gov.in/document-report-category/cost-of-cultivation-production-related-data-archive/), [manual](https://desagri.gov.in/wp-content/uploads/2022/02/Manual-on-Cost-of-Cultivation-Surveys.pdf)
- [C] MSP announcements: cost data are not separately compiled for Paddy (Grade A); A2+FL vs C2 distinction: the AIKS statement quoted 2024-25 paddy at Rs 2,300 (A2+FL+50%) vs Rs 3,012 (C2+50%) per quintal (farmers' group, secondary). — [Business Standard](https://www.business-standard.com/india-news/cabinet-hike-msp-paddy-kharif-season-125052801082_1.html), [LatestLY on AIKS](https://www.latestly.com/agency-news/india-news-at-cacp-meet-aiks-reiterates-demand-for-msp-as-recommended-by-swaminathan-commission-6653010.html)
- [C] NABARD Manipur documents exist: State Focus Paper Manipur 2024-25 (NEDFi copy), a NABARD "Manipur Unit Cost 2025-26" PDF, and the State Focus Paper 2026-27 (credit potential about INR 3,500 crore). Snippets did not show crop cost per hectare. — [SFP 2024-25](https://databank.nedfi.com/sites/default/files/2025-09/State%20Focus%20Paper%20Manipur%2C%202024-25.pdf), [NABARD unit cost PDF](https://www.nabard.org/auth/writereaddata/tender/pub_2810250540531866.pdf), [Sentinel on SFP 2026-27](https://www.sentinelassam.com/north-east-india-news/manipur/manipur-cm-launches-nabard-state-focus-paper-targets-rs-3500-crore-credit)
- [C] Manipur Agriculture Dept 2025-26 report: Kharif 2025 main paddy 1,64,660 ha, estimated 3,30,570 MT clean rice (area/production, not cost). — [AA Report 2025-26](https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%202025-26_Agriculture%20Department.pdf)

### Inferences
- If Manipur is not in the 19 scheme states, cost for Manipur must be proxied. Proxy ladder: (1) CACP/DES state CoC for nearby hill/NE states or all-India for the same crop (rice, maize, rapeseed-mustard); (2) NABARD Manipur unit-cost / scale-of-finance per hectare for the base year; (3) index forward/backward with WPI fertiliser and diesel/agri-input indices; (4) treat the proxy as an uncertainty interval, not a point, in the risk-aware ranking.
- Use A2+FL for cash-cost (risk of loss) and C2 for full economic cost; CACP reports give both.

### Gaps
- Whether Manipur is a Comprehensive Scheme state in any block period: unconfirmed; the DES crops-covered PDF must be read on the user's machine.
- CACP Price Policy Reports (cacp.dacnet.nic.in) were not reachable; state-wise CoC tables per crop not verified. Which states appear in the CACP state tables: [R] unknown.
- Numbers for NABARD Manipur paddy/maize/mustard cost per hectare: not seen.

## Q3. Which UPAg exports could supply prices/MSP in the same format as the crop-wise file

### Takeaway
UPAg is confirmed to include price, trade, procurement and stock integration besides area-production-yield, but I could not confirm any export buttons, file formats or a Manipur district-level price table in the same year/state/district/season/crop layout. Treat UPAg price exports as likely monthly/weekly state-level, not district x season.

### Cited Findings
- [C] UPAg (launched Sept 2023, www.upag.gov.in) is a DA&FW platform generating crop estimates and integrating Price, Trade, Procurement, Stock; primary data are area/production/yield, secondary data are prices and market arrivals; price data from sources like Agmarknet are vetted; components include commodity profiles, GVA, market intelligence, analytics. — [Vikaspedia UPAg](https://en.vikaspedia.in/agriculture/agri-directory/unified-portal-for-agricultural-statistics), [PIB PRID=1957771](https://pib.gov.in/PressReleasePage.aspx?PRID=1957771), [Krishi Jagran](https://krishijagran.com/news/otsi-develops-upag-unified-portal-for-agricultural-statistics-for-ministry-of-agriculture)
- [C] UPAg is referred to as the place for daily mandi prices/arrivals alongside Agmarknet 2.0. — [India.gov.in](https://www.india.gov.in/category/agriculture-rural-environment/subcategory/agricultural-produce/details/prices-arrival-reports-agmarknet), [UPAg dashboard service entry](https://services.india.gov.in/service/detail/dashboard-of-unified-portal-for-agricultural-statistics-upag)

### Inferences
- Recipe [R, unverified]: on upag.gov.in open the module menu (Crop production / Prices / Trade / Procurement), choose commodity, state = Manipur, period, then look for a download/export icon (Excel/CSV). Test once for rice and mustard and record the column header. If the price module offers only national or market-level views, the same-format join key will have to be (state, crop, year, month) rather than district.
- To join with the crop-wise file, normalise crop names (UPAg price commodity names differ from APY crop names, e.g. paddy vs rice, rapeseed and mustard).
- Check "Farm Harvest Price" and "MSP" views under commodity profile pages; I could not confirm such modules exist.

### Gaps
- No confirmation of UPAg export formats, module names (Farm Harvest Price module not confirmed), or Manipur price coverage. Needs a manual session on upag.gov.in.

## Q4. data.gov.in daily mandi resource: API call, filters, key, and snapshot script

### Takeaway
The data.gov.in resource "Current Daily Price of Various Commodities from Various Markets (Mandi)" exists; its page, as returned by search, says an API does not exist for that page and instructs the user to request one. Third-party examples show an OGD API pattern and two mandi resource ids that may be outdated. It gives a current-day snapshot only, so history must come from CEDA and a daily cron must build your own archive.

### Cited Findings
- [C] The resource page states the data are generated from AGMARKNET and that "API does not exist ... click 'Request API'". — [data.gov.in resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi)
- [C] A sister resource "Variety-wise Daily Market Prices Data of Commodity" describes wholesale min/max/modal price on a daily basis. — [data.gov.in variety-wise](https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity), [AIKosh copy](https://aikosh.indiaai.gov.in/home/datasets/details/variety_wise_daily_market_prices_of_commodity.html)
- [X] OGD API pattern: `https://api.data.gov.in/resource/<resource_id>?api-key=KEY&format=json&offset=0&limit=N&filters[field]=value`; key from the account dashboard; 403 can mean the key is not activated; records under the `records` key of the JSON; paginate by incrementing offset until an empty page. — [matrix-db directory](https://matrix-db-api-directory.pages.dev/api/open-government-india), [datagovindia package](https://pypi.org/project/datagovindia/0.4), [CRAN readme mirror](https://ftp.eenet.ee/pub/cran/web/packages/datagovindia/readme/README.html)
- [X] Community examples cite resource ids 35985678-0d79-46b4-9ed6-6f13308a1d24 (limit=1000, filters on State and Arrival_Date, capitalised field names) and 9ef84268-d588-465a-a308-a864a43d0070 (limit=5000); these may be outdated and must be checked against the dataset's API tab. — [dev.to mandi API post](https://dev.to/shariqmirza/i-built-a-real-time-indian-mandi-price-api-heres-how-50k9), [Medium](https://medium.com/hashworks/data-science-in-indian-agriculture-market-ce75fc4c34e7)
- [C] Query pattern from a community example (different resource): `.../resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69?api-key=...&format=json&offset=0&limit=10&filters[city]=Gurugram`. — [matrix-db directory](https://matrix-db-api-directory.pages.dev/api/open-government-india)

### Inferences
- Registration [R]: create a free account at data.gov.in, open My Account, generate the API key; some resources require a "Request API" step first. Public sample key limits (about 10 records per call) are [R] and unverified.
- Because the state filter name differs across references (`state.keyword` per the brief vs `State` in the community example), test both: `filters[state.keyword]=Manipur` and `filters[State]=Manipur`.
- Script outline (Python, run on the user's machine, run daily by cron/Task Scheduler/GitHub Actions):
  1. read key from env var `DATAGOV_KEY`; set `RES` to the resource id copied from the dataset's API tab.
  2. `params = {"api-key": KEY, "format": "json", "limit": 1000, "offset": 0, "filters[state.keyword]": "Manipur"}`.
  3. loop: `r = requests.get(f"https://api.data.gov.in/resource/{RES}", params=params, timeout=60)`; `rows = r.json().get("records", [])`; stop on empty; append; `offset += limit`.
  4. add column `snapshot_date`; write `manipur_mandi_YYYYMMDD.csv`; on 403/429 back off and retry; log `total` from the JSON for sanity.
  5. dedupe on (state, district, market, commodity, variety, grade, arrival_date) when concatenating.
- Expected fields [R]: state, district, market, commodity, variety, grade, arrival_date, min_price, max_price, modal_price; verify against first response.

### Gaps
- Official resource id, whether API access is enabled for this resource, true paging limit, field names and rate limits: not confirmed.

## Q5. MSP tables 2013-2026 (paddy, maize, pulses, mustard, sugarcane FRP) and DES Farm Harvest Prices

### Takeaway
Official MSP series are available from DES MSP statement PDFs, PIB cabinet releases and RBI tables; I could confirm paddy (common) from 2013-14 to 2025-26 except 2016-17 and 2017-18, and rapeseed-mustard for the latest two rabi seasons. The complete 2013-2026 table for maize, pulses, mustard and sugarcane FRP must be extracted from the listed PDFs.

### Cited Findings
- [C] Paddy (common) MSP, Rs per quintal: 2013-14 1310; 2014-15 1360; 2015-16 1410 (RBI tables); 2018-19 1750; 2019-20 1815; 2020-21 1868; 2021-22 1940; 2022-23 2040; 2023-24 2183 (DA&FW RTI reply); 2024-25 2300; 2025-26 2369 (grade A 2389). 2016-17 and 2017-18 were not verified in the results. — [RBI HBS table](https://website.rbi.org.in/documents/d/rbi/24t_hbs-2024-25_29082025), [RBI table 2](https://website.rbi.org.in/documents/87730/111191556/24T_130920245798BB09403A4D29ACBB15D01C631D93.pdf), [DES RTI reply](https://desagri.gov.in/wp-content/uploads/2026/05/RTI-reply-of-Sandeep-Rathore.pdf), [PIB doc](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/feb/doc2024229315101.pdf), [Business Standard 2025-26](https://www.business-standard.com/india-news/cabinet-hike-msp-paddy-kharif-season-125052801082_1.html)
- [C] Kharif 2025-26: 14 crops covered; nigerseed had the largest absolute increase (Rs 820); approved by CCEA on 28 May 2025. — [Statesman](https://www.thestatesman.com/business/ccea-hikes-msp-for-14-kharif-crops-for-marketing-season-2025-26-ups-paddy-msp-by-rs-69-per-quintal-1503438446.html)
- [C] Rabi 2026-27 (approved 1 Oct 2025): rapeseed-mustard +Rs 250 to Rs 6,200; gram +Rs 225 to Rs 5,875; safflower Rs 6,540; wheat Rs 2,585. — [Tribune wheat](https://www.tribuneindia.com/news/india/govt-raises-wheat-msp-by-6-59-to-rs-2585-per-quintal-for-2026-27), [Statesman](https://www.thestatesman.com/india/cabinet-approves-msp-for-rabi-crops-for-marketing-season-2026-27-1503493857.html), [narendramodi.in](https://www.narendramodi.in/man/cabinet-approves-minimum-support-prices-mspfor-rabi-crops-for-marketing-season-2026-27)
- [C, news-level, verify on PIB] Rabi 2027-28 (reports dated 30 Sep 2026): rapeseed-mustard MSP Rs 6,613 (+Rs 413) against projected cost Rs 3,367 (96% margin); safflower +Rs 675. A kharif 2026-27 release is also indexed but its values were not read. — [AIR news](https://newsonair.gov.in/cabinet-hikes-msp-for-all-rabi-crops-safflower-gets-%e2%82%b9675-increase/), [UNI](https://www.uniindia.com/national/cabinet-ccea-rabi-msp-hike/198014), [narendramodi.in kharif 2026-27](https://www.narendramodi.in/cabinet-approves-minimum-support-prices-msp-for-kharif-crops-for-marketing-season-2026-27)
- [C] Multi-year MSP statements: DES MSP Statement PDFs (latest "as on 12.12.2025" copy), PIB factsheet and PIB press release. — [MSP Statement 12.12.2025](https://desagri.gov.in/wp-content/uploads/2025/12/MSP-Statement_English_As-on-12.12.2025.pdf), [MSP Statement](https://desagri.gov.in/wp-content/uploads/2025/08/MSP-Statement_English.pdf), [MSP for website](https://desagri.gov.in/wp-content/uploads/2025/02/MSP_for-website_English-version.pdf), [PIB factsheet](https://www.pib.gov.in/FactsheetDetails.aspx?Id=149064), [PIB PRID=1909211](https://pib.gov.in/PressReleasePage.aspx?PRID=1909211), [data.gov.in kharif MSP resource](https://www.data.gov.in/resource/kharif-crop-wise-minimum-support-prices-msp-major-kharif-crops-according-crop-year-during)
- [X] Third-party MSP since 2012-13 PDF. — [spuvvn.edu](https://www.spuvvn.edu/academic_centres/c_c_s/MSP_SINCE_2012_13.pdf)
- [C] FHP publications: PDFs by year with state-wise weighted average prices and district-wise tables in several editions: 2010-11 to 2023-24 (editions listed above); the 2023-24 edition covers 2020-21 to 2023-24; DES notifications page lists them; DES also publishes "Agricultural Prices in India 2024" and an annual release calendar. — [FHP 2023-24](https://desagri.gov.in/wp-content/uploads/2025/06/Farm-Harvest-Prices-of-Principal-Crops-in-India-2023-24-PDF.pdf), [FHP 2022-23](https://desagri.gov.in/wp-content/uploads/2024/04/FHP-Publication-for-the-Year-2022-23.pdf), [FHP 2020-21](https://desagri.gov.in/wp-content/uploads/2023/05/FHP-Publication-2020-21-1.pdf), [FHP 2018-19](https://desagri.gov.in/wp-content/uploads/2021/10/FHP-Publication-2018-19.pdf), [FHP 2017-18](https://desagri.gov.in/wp-content/uploads/2021/06/FHP-Publication-2017-18.pdf), [FHP 2015-16](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_2015-16.pdf), [FHP 2014-15](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_2014-15.pdf), [FHP 2011-12](https://desagri.gov.in/wp-content/uploads/2021/04/FHP-2011-12.pdf), [notifications](https://desagri.gov.in/notifications/), [Agricultural Prices in India 2024](https://desagri.gov.in/wp-content/uploads/2025/06/Agricultural-Prices-in-India-2024.pdf), [release calendar](https://desagri.gov.in/wp-content/uploads/2026/06/Annual-Release-Calendar-for-the-Dataset-Farm-Harvest-Prices-of-Principal-Crops-in-India.pdf)

### Inferences
- Because MSP is uniform across states (confirmed by the DES RTI reply), one national MSP series per crop can be joined to Manipur by crop-year. Marketing season mapping: kharif MSP of year Y applies to crops harvested in Y-Y+1 crop year.
- Effective-MSP risk: paddy procurement in Manipur is thin [R]; use MSP as floor/ceiling reference, not as realised price. Compare with FHP to estimate the gap.
- Sugarcane FRP: announced by CCEA/PIB per sugar season [R]; no values or URL confirmed here; Manipur's sugarcane is minor [R]. Maize and pulses MSP rows are in the DES statements above.
- FHP extraction: PDFs are tables; use `pdfplumber`/`camelot` on the state-wise table, filter the Manipur block; district-wise section in editions with a district index.

### Gaps
- MSP for 2016-17 and 2017-18 paddy, and maize/pulses/mustard/FRP for all years: not extracted (PDF content not read).
- Whether FHP editions contain Manipur rows for each crop: not confirmed. Early editions (1998-2001 state PDFs) exist per the file list but Manipur's was not checked.

## Q6. Fertiliser and input price indices to index costs over time (OEA WPI)

### Takeaway
OEA (eaindustry.nic.in) provides downloadable WPI data in the 2011-12 base and a new 2022-23 base with a linking factor; fertilisers have a sub-index (weight 2.661 in the 2011-12 series per an RBI table). Use it to deflate/inflate a base-year Manipur cost proxy.

### Cited Findings
- [C] eaindustry.nic.in has "Download Data (2011-12 Series)" and "Download Data (2022-23 Series)" under WPI; a linking factor page exists at eaindustry.nic.in/linking_factor2223.asp. — [OEA home](https://eaindustry.nic.in/), [archive](https://eaindustry.nic.in/archive.asp)
- [C] 2011-12 series: "1.3.8.3.1 Fertilisers" appears with weight 2.661 in an RBI WPI table attributed to OEA. — [RBI Bulletin WPI](https://rbi.org.in/scripts/BS_ViewBulletin.aspx?Id=14011)
- [C] Monthly press releases (base 2011-12) are archived as .doc files with item-level tables, e.g. summary_aug_2025.doc; WPI metadata and FAQ PDFs exist. — [Aug 2025 release](https://www.eaindustry.nic.in/archive_data/wpi_press_release/summary_aug_2025.doc), [Metadata WPI](https://www.eaindustry.nic.in/pdf_files/Metadata_WPI.pdf), [FAQs on WPI](https://www.eaindustry.nic.in/uploaded_files/FAQs_on_WPI.pdf)

### Inferences
- Recipe [R]: open OEA home, WPI, Download Data (2011-12 Series), pick Excel for the commodity-level monthly index; keep rows for fertilisers (urea, DAP, complex), pesticides, diesel, and "paddy", "wheat"; splice to the 2022-23 series with the linking factor.
- WPI is national, not Manipur-specific; state transport margins in hills are larger [R].

### Gaps
- Exact file names/columns of the download, and the WPI series for individual fertilisers: not confirmed.

## Q7. RTI route (rtionline.gov.in) for Manipur cost series

### Takeaway
rtionline.gov.in is the central portal for RTI to Central Government public authorities [R]. The right PIOs are DES (Ministry of Agriculture and Farmers Welfare) for Comprehensive Scheme data and CACP for cost estimates; the Manipur Directorate of Economics and Statistics for state data would need the state RTI route [R]. The DES replies found show "NIL" answers when data are not held, so wording must be specific.

### Cited Findings
- [C] DES RTI replies show a pattern of "NIL" when data are not maintained, and redirections to CACP for CoC data (two-year lag). — [DES RTI reply 2020](https://desagri.gov.in/wp-content/uploads/2021/05/RTI-Reply-29.10.2020.pdf), [RTI ES](https://desagri.gov.in/wp-content/uploads/2021/05/RTI-ES.pdf)

### Inferences
- Draft wording [R, adapt as needed]: "Under the RTI Act 2005, please provide (1) the list of states and districts/villages in which the Comprehensive Scheme for Studying Cost of Cultivation of Principal Crops has collected data in each block period since 2004-05, indicating whether Manipur was covered and for which crops; (2) for Manipur, crop-wise year-wise cost of cultivation (A2, A2+FL, B2, C2) per hectare and per quintal, and value of output, in electronic Excel format, for 2010-11 to the latest year available; (3) if Manipur is not covered, the reason and any alternative estimates the Department holds; (4) the number of sample holdings for Manipur by year." Send a copy to CACP (Ministry of Agriculture) with item (2).
- Fee and mechanics [R]: Rs 10 application fee online; 30 days to reply; first appeal available.

### Gaps
- The rtionline.gov.in procedure and current PIO designations were not checked here (host not queried). Whether Manipur appears in any DES RTI reply: not found.

## Summary of Manipur-specific availability by source

| Source | Manipur-specific series? | From year | Main limitation |
|---|---|---|---|
| CEDA Agmarknet | Likely partial, unconfirmed [R] | 2000/2001 (sources disagree) to 2023 | Few Manipur markets; vegetable-heavy; non-commercial licence |
| Agmarknet/data.gov.in snapshot | Current day only | Start when you begin logging | No history; API may require request; resource id unverified |
| UPAg price module | Not confirmed | Not confirmed | Export format unknown |
| DES FHP | State-wise and some district-wise editions | 1998 onwards editions exist | PDFs; Manipur rows not confirmed |
| MSP | National only (uniform) | 2013-14 onward confirmed for paddy | Not realised price |
| DES Comprehensive Scheme CoC | Not confirmed | n/a | Manipur coverage unknown; 25 crops, 19 states |
| NABARD Manipur SFP / unit cost | Yes (state document) | 2024-25, 2025-26, 2026-27 seen | Credit-planning unit costs, not survey CoC; values not seen |
| OEA WPI | National only | 2011-12 series; 2022-23 new series | Not state-specific |

## Verification still needed on the user's machine
1. Open desagri Crops-Covered PDF and look for Manipur.
2. Open the data.gov.in dataset's API tab and copy the true resource id.
3. Test the CEDA download for Manipur and run a coverage audit.
4. Check UPAg export controls.
5. Extract MSP rows from the DES MSP Statement PDFs and confirm 2016-17 and 2017-18 paddy.
6. Check the 2027-28 rabi MSP against the PIB release.
