# Real, publicly accessible multi-region crop datasets for India / Manipur crop-recommendation and yield research

**Verification status (read first).** Every WebFetch to a primary host failed from this session (DNS "not in allowed network domains"): data.icrisat.org, vdsa.icrisat.org, data.mendeley.com, www.nature.com, pmc.ncbi.nlm.nih.gov, link.springer.com, essd.copernicus.org, power.larc.nasa.gov, ckandev.indiadataportal.com, krishi.icar.gov.in. No dataset page, file listing, licence field or download was opened by me. **Every cited finding below comes from WebSearch result summaries (search-engine snippets), not from reading the primary page; treat all as "reported by search summary, unverified against primary source".** Before any dataset is committed to the project, someone with open internet must (1) open the primary URL, (2) confirm the state list/years/licence, (3) download one file and check Manipur rows. Items marked [MEMORY] are from my own background knowledge, are not sourced, and are kept in Inferences/Gaps only.

Hosts that need to be allowed in the session network settings for follow-up verification: data.icrisat.org, vdsa.icrisat.org, data.mendeley.com, www.nature.com, pmc.ncbi.nlm.nih.gov, essd.copernicus.org, power.larc.nasa.gov, ckandev.indiadataportal.com / indiadataportal.com, data.desagri.gov.in, upag.gov.in, soilhealth.dac.gov.in, figshare.com, doi.pangaea.de, chc.ucsb.edu.

## Ranked shortlist (top notch first)

| Rank | Dataset | Role for the project | Manipur/NE |
|---|---|---|---|
| 1 | DES/Agriculture Ministry APY (district x crop x season x year), via India Data Portal mirror / data.desagri.gov.in / UPAg | Primary real-data anchor for yield/area/production labels | Listed as national, 34-35 states/UTs, 700+ districts; Manipur presence plausible but not confirmed by me |
| 2 | Manipur Agriculture Dept. district area-production-yield PDFs (2018-19, 2019-20) + NEDFi databank / IndiaStat Districts (restricted) | Manipur-specific ground truth and sanity check of #1 | Manipur by construction; PDF-only, short span |
| 3 | ICRISAT District Level Database (DLD, 1966-2017, 20 states) | Best-documented long panel for temporal splits; weather/soil-style covariates in some derivatives | Probably excludes NE states (unconfirmed) |
| 4 | Soil Health Card nutrient data (India Data Portal / soilhealth.dac.gov.in) | Real soil covariates incl. real missingness; only direct India field-measured soil source | National scheme; Manipur rows unconfirmed |
| 5 | Gridded covariates: SoilGrids 2.0, ERA5-Land, CHIRPS (v3), NASA POWER, IMD gridded | Free covariates joinable to any district polygon | Global/India grids cover Manipur (resolution caveat) |
| 6 | GPPCY-IN / NGPPCY-IN (Sci Data 2022) | District yield downscaled to 500 m; 557 districts, 2001-2019 | Coverage of NE unconfirmed |
| 7 | CROPGRIDS, MapSPAM 2020, GDHY | Global gridded crop area/yield; context and cross-checks, not recommendation labels | Gridded, so Manipur pixels exist; coarse and model-derived |
| 8 | FAO GAEZ v5 / EcoCrop | Expert-model suitability priors (not observed labels) | Global grid; EcoCrop folded into GAEZ |
| 9 | CIMMYT farmer-survey datasets (2018 rice, 2017 monsoon rice, wheat) | Only found field/farmer-level surveys with management variables | Eastern/Indo-Gangetic states only; no NE |
| 10 | Kaggle-derived / Mendeley "crop recommendation" sets | Not recommended as anchors; useful only as the contrast case | n/a |

---

## 1. Which India district-level panels exist, and do they cover Manipur?

### Takeaway
The most promising official source is the DES/Agriculture Ministry APY panel (district x crop x season, roughly 1997-2021+), mirrored on the India Data Portal and surfaced via UPAg/data.desagri.gov.in; the ICRISAT DLD is the best-documented long panel but its 20 states most probably omit Manipur. Manipur-specific district numbers are reliably available only as Manipur Agriculture Department PDFs and in paywalled aggregators.

### Cited Findings
**DES / Ministry of Agriculture APY (India Data Portal mirror)**
- India Data Portal lists "Area, Production, Yield (APY)": district-level, yearly, "Years covered 1997 - 2021", 35 states/UTs, 712 districts in one version; a later "Crop Wise Area Production Yield" resource lists 740 districts and 34 states/UTs in another version. Records are organised by state, district and cropping season, with area, production and yield per crop. — [India Data Portal APY listing (search summary)](https://ckandev.indiadataportal.com/dataset/area-production-yield-apy) ; [resource page](https://ckandev.indiadataportal.com/dataset/area-production-yield-apy/resource/f980409d-49a2-42ae-9eb0-182365005c04)
- Source is the Ministry of Agriculture & Farmers Welfare; the listed extraction page is data.desagri.gov.in/website/crops-apy-report-web, with a retrieval date of 26 Feb 2026 on the listing. — [resource page](https://ckandev.indiadataportal.com/dataset/area-production-yield-apy/resource/f980409d-49a2-42ae-9eb0-182365005c04)
- No licence statement for this APY listing was found in the search summary. A separate AIKosh "crop_profile_statewise_apy" page lists MIT, but that is a different (state-wise) dataset. — [AIKosh](https://aikosh.indiaai.gov.in/home/datasets/details/crop_profile_statewise_apy.html)
- The host is "ckandev." (looks like a development mirror); canonical URL needs checking. — [India Data Portal](https://ckandev.indiadataportal.com/dataset/area-production-yield-apy)
- FEWS NET says district data for India runs 1997-2022 across two sources and that a newer official portal is replacing the older crop production statistics system; district names in these sources are mostly current names applied retroactively despite later splits/merges. — [FEWS NET Data Explorer KB](https://devhelp.fews.net/fde/v1/india-data-book)
- The DES "Agricultural Statistics at a Glance 2020" archive points to www.upag.gov.in (Unified Portal for Agricultural Statistics) for the publication; that confirms UPAg hosts the publication, not district tables. — [DES archive](https://desagri.gov.in/document-report-category/agriculture-statistics-at-a-glance-archive/)
- NEDFi's Manipur page says its foodgrain data draw on UPAg and include a district-wise 2022-23 area/production/yield table; season-wise foodgrain area 2019-20 to 2023-24; cereal pages up to 2024-25; full detail requires login. — [NEDFi databank](https://databank.nedfi.com/manipur-agriculture/cereal-crops) ; [NEDFi foodgrains](https://databank.nedfi.com/node/438)
- I did not find a data.gov.in dataset page for district-wise season-wise crop production in search results; only aggregator/portal pages appeared. — [search result set](https://databank.nedfi.com/manipur-agriculture/cereal-crops)

**Manipur Agriculture Department**
- District-level area (000 ha), production (000 MT), yield (MT/ha) PDFs for 2018-19 and 2019-20 are published by the Manipur Agriculture Dept. — [2019-20 PDF](https://agrimanipur.mn.gov.in/wp-content/uploads/2021/08/agrimanipur.gov.in_area-production-yield-for-the-year-2019-2020.pdf) ; [2018-19 PDF](https://agrimanipur.mn.gov.in/wp-content/uploads/2021/08/agrimanipur.gov.in_area-production-yield-for-the-year-2018-2019.pdf)
- IndiaStat Districts has district-wise rice area/production/yield by season for Manipur with entries from 1999-2000 to 2023-24 (subscription-restricted for full data). — [IndiaStat Districts](https://indiastatdistricts.com/manipur/all-districts/agriculture/rice)
- Illustrative values from search summaries: 2020-21 rice production Thoubal ~81.85 kt, Senapati ~77.54 kt, Ukhrul lowest ~17.62 kt; state rice yield ~2,200-2,800 kg/ha 2012-13 to 2019-20 (2,192 kg/ha in 2019-20). Around 2000-01 rice was reported in 9 districts, Imphal East ~3,197 kg/ha vs Senapati ~1,230 kg/ha. — [IndiaStat Districts](https://indiastatdistricts.com/manipur/all-districts/agriculture/rice) ; [DRD productivity table](https://drdpat.bih.nic.in/PA-Table-14-Manipur.htm) ; [ccmanipur](https://ccmanipur.mn.gov.in/en/blog/11/17/)
- A Manipur district-wise crop area survey report also exists on the PMKSY portal (different dataset, not assessed). — [wdcpmksy.dolr.gov.in](https://wdcpmksy.dolr.gov.in/getDistblsCrpareaSrvyDetail?id=14)

**ICRISAT DLD / VDSA**
- ICRISAT DLD (Dataverse/data.icrisat.org): district data 1966-2017, "592 districts from 20 states" (another source: 571 districts, 20 states, same years); yearly area, production and yield for 20 major crops (cereals, pulses, oilseeds, cotton, sugarcane, fruits and vegetables). — [data.icrisat.org DLD](https://data.icrisat.org/dld/src/gdp.html) ; [Cornell TCI](https://tci.cornell.edu/?p=796)
- Earlier VDSA "apportioned" version: 311 districts in 19 states, 1966-67 to 2011-12, on 1966 district boundaries, with districts formed later apportioned back to parents by area share. — [VDSA apportioned documentation](https://vdsa.icrisat.org/Include/document/all-apportioned-web-document.pdf)
- A third-party derived panel on Mendeley Data: 560 districts, 20 states, 1990-2015, categorised as weather data and agricultural statistics. — [Mendeley ywp3y5j9vv](https://data.mendeley.com/datasets/ywp3y5j9vv)
- The search tool could not confirm the 20-state list. One search summary stated the earlier database's predecessor states are non-north-eastern and that the NE "appears to be excluded"; that is the search tool's inference, not a quote of the documentation. — [VDSA docs via search](https://vdsa.icrisat.org/Include/document/all-apportioned-web-document.pdf)
- ICAR KRISHI lists a "District Level Data (DLD) and Dashboard for Agriculture and Allied-sectors in India" record. — [KRISHI record](https://krishi.icar.gov.in/ohs-2.3.1/index.php/record/view/662239)

**Other**
- GPPCY-IN (Scientific Data 2022, Gangopadhyay, Shirsath, Dadhwal, Aggarwal): 2001-2019, 557 districts, yield downscaled to 500 m using MODIS-based gross primary productivity; companion NGPPCY-IN downscales district crop production to pixel level. Repository/licence not surfaced. — [PMC9701803](https://pmc.ncbi.nlm.nih.gov/articles/PMC9701803) ; [PubMed](https://www.pubmed.gov/36437246/)
- Regional NE literature is mostly state-level (e.g., an NER cereals interstate study). — [AGRIS record](https://agris.fao.org/search/fr/records/64747360a4e07c0bc4c0242b)

### Inferences
- APY is the best anchor because it is official, annual, crop- and season-resolved, and extends to the 2020s, which ICRISAT DLD (ends 2017) does not. Manipur's 2016 district reorganisation (to 16 districts, [MEMORY], not confirmed in my searches) means district codes will break across years; plan for boundary harmonisation or state-level/agro-climatic-zone aggregation for older years.
- ICRISAT DLD is likely unusable for Manipur-specific claims (probably outside its 20 states), but useful for developing and debugging the pipeline on a clean long panel and for a "train elsewhere, test on Manipur" transfer experiment using APY/Manipur PDFs as the target.
- If APY has Manipur district rows for only a short span or with many missing crop-years, that is itself a natural source of real missingness for the conformal study.
- [MEMORY, unverified] The ICRISAT 20-state list is believed to be mainly peninsular, central, northern and eastern states plus Assam possibly; confirm before relying.

### Gaps
- Could not open any primary page; Manipur presence in APY, number of Manipur districts per year, and years available were not confirmed.
- Licence of APY on India Data Portal / data.gov.in not found (data.gov.in is typically under the National Data Sharing and Accessibility Policy / Government Open Data Licence - India [MEMORY, unverified]).
- ICRISAT DLD licence and exact state list not confirmed; Mendeley derivative licence not seen.
- Manipur Agriculture Dept PDFs are only two years; whether earlier/later PDFs exist was not checked.
- UPAg district-level download path unconfirmed.

---

## 2. Matching soil/weather covariate sources and free access

### Takeaway
Free, well-documented covariates exist for all of Manipur: SoilGrids (250 m soil), ERA5-Land (0.1 deg hourly, 1950-present), CHIRPS (0.05 deg rainfall; v2 production ends after Dec 2026 so use v3), NASA POWER (daily, 1981-present, no authentication), and IMD gridded rainfall (0.25 deg, from 1901) and temperature (1 deg, from 1951). Real measured soil data come only from the Soil Health Card scheme.

### Cited Findings
- **ERA5-Land**: hourly, 0.1 deg x 0.1 deg (native ~9 km), Jan 1950 to present on the Copernicus CDS; CC-BY with required citation of the CDS entry and attribution to Copernicus. One EQC citation string says "1981 to present", judged a typo by the search summary. — [CDS dataset](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land) ; [Bonn licence file](https://bonndata.uni-bonn.de/catalog/downloads/13844/license_era5_land_data.txt) ; [GEE catalogue](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_HOURLY)
- **CHIRPS**: v2.0 daily 0.05 deg from 1981; NOAA ERDDAP hosts it; CHC says v2 production ends after Dec 2026 and users should move to CHIRPS v3 (https://www.chc.ucsb.edu/data/chirps3); data are public domain (copyright waived for CHIRPS3). Quasi-global coverage 60N-60S. — [CHC CHIRPS](https://chc.ucsb.edu/data/chirps) ; [data.gov catalogue](https://catalog.data.gov/dataset/chirps-version-2-0-precipitation-global-0-05-daily-1981-present) ; [ERDDAP](https://coastwatch.pfeg.noaa.gov/erddap/griddap/chirps20GlobalDailyP05.html)
- **NASA POWER**: daily API from 1981-01-01 to near real time (meteorology; solar from 1984), no authentication, "ag" community available; grid described as 0.5 deg (MERRA-2 native 0.5 x 0.625 deg); R client `nasapower`. — [POWER daily API docs](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) ; [POWER llms.txt](https://power.larc.nasa.gov/llms.txt) ; [nasapower README](https://ftp.fau.de/cran/web/packages/nasapower/readme/README.html)
- **IMD gridded**: rainfall 0.25 deg daily from 1901; Tmax/Tmin 1 deg from 1951; Python `imdlib`, `imddata`, R `imdR` download helpers. IRI Data Library lists IMD RF0p25 v1901-2015, and newer versions (v1989-2022, v2p0) appear as restricted there. — [imdR CRAN](https://cran.r-project.org/web/packages/imdR/index.html) ; [IRI IMD](https://iridl.ldeo.columbia.edu/SOURCES/.IMD/.RF0p25/overview.html) ; [imdlib PyPI](https://pypi.org/project/imdlib/0.1.16)
- **SoilGrids 2.0**: 250 m global soil property maps with quantified spatial uncertainty (Poggio et al. 2021, SOIL 7:217). Licence statements conflict: JRC says CC-BY 4.0; older SoilGrids250m material says ODbL; WebDAV access not confirmed. — [SOIL paper](https://soil.copernicus.org/articles/7/217/2021/) ; [JRC AquaKnow](https://aquaknow.jrc.ec.europa.eu/node/18976) ; [Purdue v1 page](https://docs.rcac.purdue.edu/datasets/geospatial/SOIL_GRIDS_V1)
- **Soil Health Card (SHC)**: India Data Portal "Soil Nutrient Analysis" collected under the SHC scheme: macro and micronutrients, pH, EC; CSV; Open Data Commons Attribution licence; granularity "village level"; extraction page soilhealth.dac.gov.in. Scheme parameters: N, P, K, S, Zn, Fe, Cu, Mn, B, pH, EC, OC. — [India Data Portal SHC](https://ckandev.indiadataportal.com/dataset/soil-health-card) ; [resource](https://ckandev.indiadataportal.com/dataset/soil-health-card/resource/024cf507-4281-4c89-a40e-37b5add3a4df) ; [Operational guidelines](https://ies.gov.in/index.php/arthapedia/concept/soil-health-card-shc)
- AIKosh "SHC dataset" is described as nationwide (5 crore samples) but the listed file is ~490 KB, so likely a sample. data.gov.in's SHC resource is card counts per state, not nutrients. Mendeley SHC-derived sets are small local extracts (e.g., Pune). — [AIKosh SHC](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html) ; [Mendeley Pune](https://data.mendeley.com/datasets/tfvgnm8rxt/1)

### Inferences
- Recommended minimal covariate stack for a Manipur district panel: ERA5-Land or CHIRPS v3 (rain), ERA5-Land/POWER (temperature, radiation), SoilGrids (pH, SOC, texture, N) aggregated to district polygons. IMD rainfall is attractive for Indian policy credibility, but at 0.25 deg Manipur (~22,300 km2 [MEMORY]) is covered by only a few dozen cells; ERA5-Land at 0.1 deg is finer and CHIRPS at 0.05 deg finer still, but all three are interpolations/reanalyses over complex hill terrain and will be least reliable in the hills.
- Covariate resolution mismatch is a design issue: district polygons in Manipur are small relative to 0.25-1 deg grids; temperature at 1 deg (IMD) is too coarse to separate valley from hill districts.
- Rainfall-based CHIRPS v2 should not be the dependency if the project runs past 2026; pin to v3 and record the version.
- SHC is the only source of real measured soil values and, because collection is farmer-card based with variable lab coverage, it likely has real spatial/temporal missingness useful for the conformal study (to be verified).

### Gaps
- Primary pages for SoilGrids licence, IMD current access (restricted newer versions), SHC Manipur coverage, and SHC download format not opened.
- Did not verify soil data for Manipur from ICAR-NBSS or Manipur state soil testing labs.
- No verification of the SHC dataset size, refresh dates, or whether the portal gives district-level aggregates.
- Terrain/elevation (SRTM/Copernicus DEM) and Sentinel/MODIS vegetation indices were not researched; likely needed for hill districts.

---

## 3. Global / other crop-recommendation and crop-suitability datasets, and label suitability

### Takeaway
None of the global gridded products (CROPGRIDS, MapSPAM, GDHY) or expert-model suitability (GAEZ, EcoCrop) contain "which crop a farmer actually chose or should choose"; they give where crops are grown or what a model says is feasible. The Kaggle crop-recommendation set is balanced (about 100 per class) and widely reported as lacking real-world drivers; its derivatives are not independent data.

### Cited Findings
- **CROPGRIDS** (Tang et al., Sci Data 2024, doi 10.1038/s41597-024-03247-7): harvested and physical area for 173 crops circa 2020 on a 0.05 deg grid (~5.6 km); built from Monfreda MRF base data, 27 published gridded datasets, subnational statistics for 52 countries, and FAOSTAT 2020; each crop file has harvested area, crop area, quality layer and source layer; Figshare doi 10.6084/m9.figshare.22491997; CC BY 4.0; ignores mixed and sequential cropping. A preprint cited 26 and a Figshare record 28 gridded sources; published paper says 27. — [Springer](https://link.springer.com/10.1038/s41597-024-03247-7) ; [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11035692) ; [Figshare](https://figshare.com/articles/dataset/CROPGRIDS/22491997) ; [Distribution PDF](https://geodata.ucdavis.edu/geodata/crops/cropgrids/CROPGRIDS_Dataset_Distribution.pdf)
- **MapSPAM / SPAM 2020 v2.0**: harvested area, yield, production for ~46 crops/crop groups circa 2020 (2019-2021 averages), 5 arc-minute (~10 km) grids, CSV/DBF and GeoTIFF; licence text for 2020 not seen (SPAM2010 maps were "freely available"); IFPRI Dataverse and mapspam.info are the places to check. — [AGRIS 2020 v2.0 record](https://agris.fao.org/search/fr/records/6878f0120868163a2f7560ea) ; [Land & Carbon Lab](https://www.landcarbonlab.org/news-updates/crop-distribution-yields-spam-2020-model-map) ; [ESSD SPAM2010](https://essd.copernicus.org/articles/12/3545/2020/)
- **GDHY** (Iizumi & Sakai 2020, Sci Data): 0.5 deg yields for maize, rice, wheat, soybean, 1981-2016 (v1.2 + v1.3 aligned); hybrid of census statistics and satellite remote sensing; grid values are model estimates not observations; missing values in 1981 and 2016 for seasons spanning calendar years; PANGAEA doi 10.1594/PANGAEA.909132, CC-BY-4.0. — [PANGAEA](https://doi.pangaea.de/10.1594/PANGAEA.909132) ; [PMC7083933](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7083933/)
- **FAO GAEZ v5**: ~1 km (30 arc-second) outputs for key layers such as attainable yield and crop suitability, with future projections for four 20-year periods through 2100; free portal visualisation and raster download; licence for data not stated in search results. — [FAO GAEZ](https://www.fao.org/gaez/en/) ; [FAO Land & Water](https://www.fao.org/land-water/databases-and-software/gaez/en)
- **EcoCrop**: FAO database (c. 1999) of crop environmental ranges (min/max temperature, annual precipitation, pH, light, photoperiod, altitude, etc.); original application retired, data now inside GAEZ; open-source scoring code at openclim/ecocrop. — [FAO EcoCrop](https://www.fao.org/geospatial/data-and-tools/data-portals/ecocrop/) ; [Wikipedia](https://en.wikipedia.org/wiki/Ecocrop) ; [GitHub](https://www.github.com/openclim/ecocrop)
- **Kaggle Crop Recommendation**: 22 crops; N, P, K, temperature, humidity, pH, rainfall; ~100 samples per class so balanced; survey notes datasets are geographically limited and ignore market/policy drivers; some "alternatives" are Kaggle derivatives or CTGAN-expanded. — [arXiv 2603.15085 survey](https://arxiv.org/pdf/2603.15085) ; [IEEE DataPort derivative](https://ieee-dataport.org/documents/crop-recommendation) ; [Mendeley Tamil Nadu CTGAN set](https://data.mendeley.com/datasets/7j8cz7p7w9)
- A georeferenced Ethiopian dataset pairing soil properties and NASA-derived seasonal climate for cereals is cited as a more regionally grounded option. — [arXiv 2603.15085 survey](https://arxiv.org/pdf/2603.15085)

### Inferences
Label appropriateness for "which crop should a farmer grow" (honest ranking):
- District APY: realised area share and yield are revealed-outcome labels. Defensible targets: (a) yield regression per crop, (b) "best crop by yield or by value" at district-season level, (c) area-share classification ("dominant crop"). None is an agronomic optimum, and dominant crop reflects markets, MSP, credit, tradition, and tenure as much as suitability. Be explicit that the label is "observed practice", not "recommended practice".
- CROPGRIDS/MapSPAM: crop presence/area share per pixel can give a multi-class "dominant crop" label at 5-10 km, with many more samples than districts, but SPAM is a model product that disaggregates subnational statistics using suitability and land cover, so using GAEZ-style covariates against SPAM labels risks circularity. CROPGRIDS quality layer allows filtering to cells with subnational statistics.
- GDHY: yields only for four crops, 0.5 deg is ~1-2 cells across Manipur; weak for this project; suited to global-scale benchmarking at most.
- GAEZ/EcoCrop: expert-rule suitability = knowledge prior. Good as features or as a baseline comparator, not as ground truth; using them as labels makes the model learn the rules. Particularly relevant to a "knowledge layer" (Paper 2).
- Kaggle set: synthetic-looking, balanced, with weak spatial provenance (uncertain) so it supports only method-development, and results do not transfer.
- [MEMORY, unverified] Kaggle crop-recommendation data are widely believed to have been generated from tables in the Indian-farmer-data-based "Indian Chronicles" / augmentation, not field collections; the search results only support "balanced, widely used, provenance unclear".

### Gaps
- Did not verify any of these via primary pages; MapSPAM 2020 licence, GAEZ v5 licence, EcoCrop licence unconfirmed.
- Whether CROPGRIDS used Indian subnational statistics (India is not confirmed among the 52 countries) was not established.
- No audit-grade source on Kaggle dataset provenance found; Paper 1's own audit remains the primary evidence.
- Other benchmarks (e.g., CropHarvest, Agri-Net/BHOOMI-type Indian recommender sets, AgriBench-style) were not searched.

---

## 4. Field-level / farmer-reported data with real missingness

### Takeaway
The best field-level evidence found is the CIMMYT farmer surveys (8,355-farmer 2018 rice survey, ~225 variables, geotagged plots) - real, plot-level, with management variables - but they cover Indo-Gangetic/eastern states, not the North-East. SHC records are the likely real-missingness source for soil in India; no NE field-level recommendation dataset was found.

### Cited Findings
- CIMMYT 2018 rice survey (Data in Brief vol 45, 108625): 8,355 farmers in Andhra Pradesh, Bihar, Chhattisgarh, Haryana, Odisha, Punjab, Uttar Pradesh, West Bengal; district-stratified random sampling; ~225 variables from land preparation to yield; plot geo-points accurate to <10 m; hosted in CIMMYT repository (handle 11529/10548656). — [PMC9679526](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9679526/) ; [CIMMYT repository](https://repository.cimmyt.org/handle/10883/22313?show=full)
- CIMMYT 2017 monsoon survey: 6,857 farmers in Bihar, Uttar Pradesh, Odisha, collected via ODK on phones/tablets. — [MoA Ethiopia mirror listing](https://data.moa.gov.et/dataset/hdl-11529-10548605)
- A geocoded household/plot wheat survey for Rabi 2021/22 (early-sown wheat) is published in Scientific Data (doi 10.1038/s41597-023-02401-x). — [Sci Data PDF](https://www.nature.com/articles/s41597-023-02401-x.pdf)
- "Farm-Level, In-Season Crop Identification for India" (arXiv 2507.02972) appeared in search; content not read. — [arXiv](https://arxiv.org/pdf/2507.02972)
- Review-type evidence that Indian yield-prediction data suffer missing values, measurement errors and incomplete management/biophysical information. — [PMC11637069 / search summary](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11637069/)
- Conformal prediction for Indian crop yield exists (a 2026 transformer-based preprint using split CP and ACI); conformal prediction has seen limited adoption in agricultural AI; no paper combining conformal prediction with missing inputs in crop recommendation was surfaced. — [EGU26-19039](https://meetingorganizer.copernicus.org/EGU26/EGU26-19039.html) ; [HSE-GNN-CP mention via search](https://public-pages-files-2025.frontiersin.org/journals/agronomy/articles/10.3389/fagro.2026.1767878/pdf)

### Inferences
- Real missingness available: (1) APY crop-district-years that are absent or zero-filled (structural, not-at-random: crops not grown); (2) SHC district/village nutrient records with uneven sampling coverage; (3) CIMMYT survey item non-response (to be measured); (4) satellite/reanalysis gaps (cloud-gapped NDVI, hill terrain). Features missing in deployment (a farmer without a soil test) are best simulated by masking SHC-type variables using the observed missingness pattern from SHC or the survey rather than MCAR deletion.
- CIMMYT surveys provide the only realistic "farmer-reported with management variables" sandbox; they can test the pipeline and the conformal procedure but cannot support NE claims. An honest framing: Manipur evaluation uses APY/Manipur PDFs; field-level evidence is cross-region support.

### Gaps
- No NE (Manipur, Assam, Meghalaya, Nagaland etc.) farmer or plot-level survey found in this search; ICAR-NEH, ICAR-RC NEH Region, NEFIS, and state agricultural surveys were not checked.
- IoT sensor datasets with real dropout (e.g., soil-moisture networks) were not searched.
- Licences and data-access terms for CIMMYT datasets not read (CIMMYT datasets are usually CC BY-style on Dataverse [MEMORY, unverified]).

---

## 5. How each top dataset would be used (split design and conformal study)

### Takeaway
Use APY (plus Manipur PDFs) as the label source, with gridded covariates aggregated to district polygons; spatial leave-region-out by agro-climatic region or state group, temporal split by year blocks, and conformal prediction with masked covariates calibrated under the observed missingness patterns. This section is design inference from the cited facts above, not itself sourced.

### Cited Findings
- The facts underlying this design are in Sections 1-4 (district panels 1997-2021+; ICRISAT 1966-2017; grids 1950/1981-present). — see Sections 1-2 above (each claim carries its own source).
- Boundary changes: FEWS NET notes that current district names are attributed retroactively to many districts that later split or merged; ICRISAT apportions to 1966 boundaries. — [FEWS NET](https://devhelp.fews.net/fde/v1/india-data-book) ; [VDSA docs](https://vdsa.icrisat.org/Include/document/all-apportioned-web-document.pdf)

### Inferences
| Dataset | (a) Spatial leave-region-out | (b) Temporal split | (c) Conformal with missing inputs |
|---|---|---|---|
| APY (India Data Portal / DES) | Hold out the NE states (or Manipur alone) as target; train on remaining states; or hold out agro-climatic zones. Check that Manipur rows exist before promising this. District-level cross-validation should use blocks by state/zone, not random rows, to avoid neighbouring-district leakage | Train up to year T (e.g., 1997-2015), calibrate on T+1..T+k, test on last years (2016-2021+); account for 2016 district splits | Mask weather/soil columns using SHC-style patterns; compare split conformal on complete-case vs. mask-conditional (Mondrian by missingness pattern) calibration; evaluate coverage conditional on missingness pattern and region |
| Manipur Agri Dept PDFs | Target-region test set only | Only 2 years: not enough, at most last-year check | Small n: use as a coverage sanity check with pooled calibration |
| ICRISAT DLD | Hold out states (it has a long panel for stable groups of districts) | Strongest: 50 years, can test pre/post-green-revolution drift | Good for synthetic-mask experiments with real covariates because the panel is complete |
| SHC | Hold out states or districts | Years of card cycles (2015 onward) [MEMORY] | Source of realistic missingness mechanism and of measurement noise |
| Gridded covariates (ERA5-Land, CHIRPS v3, POWER, SoilGrids) | Join to any of the above; compute leave-region-out in covariate space too | ERA5-Land from 1950, CHIRPS/POWER 1981+, so temporal splits are covered | Use alternative covariate sources as "imputation from a second source" and to simulate sensor dropout (e.g., drop CHIRPS, fall back to ERA5-Land) |
| CROPGRIDS / MapSPAM | Hold out 5-10 km cells by block; Manipur cells as test | Single-year (~2020) snapshots: no temporal split | Cells with low quality-layer value act as noisy labels for coverage tests |
| GDHY | Only 0.5 deg: leave-country/region | 1981-2016 annual | Limited |
| CIMMYT surveys | Hold out states | Single season each | Real item non-response; best match for "farmer-reported missingness" |

Additional design notes:
- Exchangeability for conformal prediction is violated by spatial and temporal dependence; use block/leave-region calibration, weighted conformal or ACI for time (the 2026 India preprint above uses ACI) and report coverage conditional on region and missingness pattern, not only marginal.
- Treat "crop not grown in district" as structural zero rather than missing when building crop-choice labels.

### Gaps
- No verification that Manipur has enough district-years in APY for a Manipur-only test set; if not, fall back to NE-wide holdout using NE states in the same panel.
- Not tested: actual join quality between district names/codes (LGD codes) in APY and polygon boundaries.

---

## Items to verify first (priority list for someone with open internet)
1. Open https://data.desagri.gov.in/website/crops-apy-report-web or UPAg and download APY for Manipur: districts, crops, seasons, years, zero/blank handling; record licence statement.
2. Open https://data.icrisat.org/dld/src/gdp.html and list the 20 states and file formats; confirm Manipur absent/present.
3. India Data Portal SHC page: download one CSV, check Manipur rows, granularity, missing fraction.
4. Confirm SoilGrids 2.0 current licence on isric.org/soilgrids.org.
5. CHC CHIRPS v3 page: confirm version, resolution, years.
6. Mendeley ywp3y5j9vv: check variable list for soil/weather and licence.
7. Check Manipur Agriculture Dept site for additional years of district APY PDFs.
