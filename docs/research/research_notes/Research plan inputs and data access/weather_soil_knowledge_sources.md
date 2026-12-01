# Weather, soil, remote-sensing and crop-envelope knowledge sources: access, licence, reuse (as of 2026-12-01)

Method note. In this session WebFetch resolved only github.com and raw.githubusercontent.com. Every other host (imdpune.gov.in, fao.org, power.larc.nasa.gov, cds.climate.copernicus.eu, docs.isric.org, cran.r-project.org, rdrr.io, developers.google.com) failed DNS ("not in allowed domains"). Therefore:
- **VERIFIED** = I opened the primary file or page myself (only the Recocrop GitHub files and the ecocrop.rds data file).
- **UNVERIFIED (search summary only)** = I only saw WebSearch result text for that claim. Re-check on the provider page before it goes into a paper.
- Anything marked "not found" was not in any result I saw. No crop-envelope values are written in this note; the EcoCrop section shows how to extract them.

## 1. Weather and climate sources (IMD, NASA POWER, ERA5-Land, CHIRPS, seasonal forecasts)

### Takeaway
For district-month covariates in Manipur, use IMD 0.25 deg rainfall and 1 deg temperature (best station basis, but restrictive, unclear redistribution terms) as the primary observational layer. Use ERA5-Land (CC-BY-style Copernicus licence, 0.1 deg, needs a free CDS account) or NASA POWER (no auth, coarse ~0.5 deg) as redistributable fallbacks, and CHIRPS (public domain per the Earth Engine catalog) as an independent rainfall cross-check. All of them are weak over steep NE India terrain. Raw IMD files should not be committed to a public repo unless IMD confirms terms; commit only derived district aggregates after checking.

### Cited Findings

**IMD gridded rainfall (0.25 deg) - UNVERIFIED (search summary only)**
- Provides daily gridded rainfall, 0.25 x 0.25 deg, 1901 to 2024 (124 years), yearly NetCDF files, mm. IMD asks users to cite Pai et al. (2014, MAUSAM) — [IMD Pune product page](https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_NetCDF.html)
- IMD disclaims correctness and liability; I did not see a licence or redistribution clause on that page (licence: not found) — [IMD Pune product page](https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_NetCDF.html)
- The IRI Data Library hosts a copy but says it has not been granted permission by IMD to distribute to third parties and refers users to IMD. This is evidence that redistribution is not clearly permitted — [IRI IMD source overview](https://iridl.ldeo.columbia.edu/SOURCES/.IMD/overview.html)
- Built from more than 6,000 stations; captures Western Ghats and Himalayan-foothill orographic rain, but a review notes high uncertainty over high Himalayan terrain because of low station density — [Springer review (search result)](https://link.springer.com/doi/10.1007/s12040-019-1079-8); [Whiterose NW Himalaya study](https://eprints.whiterose.ac.uk/id/eprint/218090)
- A multi-dataset comparison found most rainfall products struggle with orographic rainfall incl. Northeast India, and inter-dataset disagreement is largest in NE India — [Whiterose / JAMC accepted manuscript (Reading)](https://centaur.reading.ac.uk/106218/1/JAMC_Manuscript_AcceptedVersion.pdf) (attribution of the specific quote to this paper is from search text; verify)

**IMD gridded temperature (1 deg and 0.5 deg) - UNVERIFIED (search summary only)**
- Gridded daily Tmax/Tmin built from >350 stations; bias in the Himalayan region attributed to sparse stations — [Whiterose NW Himalaya study](https://eprints.whiterose.ac.uk/id/eprint/218090)
- imdlib docs: rainfall on 0.25 deg grid; temperature on 0.5 deg grid (newer data) while the archive is 1.0 deg — [imdlib on PyPI / docs via search](https://imdlib.readthedocs.io/en/latest/Description.html). Which temperature grid is current needs checking on IMD's page.

**IMD access routes - UNVERIFIED (search summary only)**
- Data Supply Portal (DSP), Pune: one-time registration needing ID card, undertaking and institution letter (where applicable) — [DSP procedure](https://dsp.imdpune.gov.in:443/data_supply_service.php); registration form [dsp.imdpune.gov.in/registration_form.php](https://dsp.imdpune.gov.in/registration_form.php)
- Charges for research users are unclear (page mentions 100% data charges with possible concessions; a Patna note adds 18% GST; an older Hyderabad notice says free to government bodies and students) — [DSP procedure](https://dsp.imdpune.gov.in:443/data_supply_service.php); [IMD Patna procedure](https://mausam.imd.gov.in/patna/mcdata/Data_Supply_Procedure(ENGLISH).pdf); [IMD Hyderabad notice](https://www.imdhyderabad.gov.in/datareqrad.pdf)
- A "Climate Data Services Portal" is reported to offer free download of gridded temperature and rainfall of India (no registration status confirmed) — search summary, same DSP result set
- Python: imdlib (`pip install imdlib` or conda-forge) downloads binary .grd for `rain`, `tmin`, `tmax`; older API `imd.get_data(...)`, newer `imd.load('rain', 2010, 2018)` with district/basin clipping — [imdlib docs](https://imdlib.readthedocs.io/en/latest/Usage.html); [PyPI](https://pypi.org/project/imdlib/). imdlib licence: not found. R: imdR and CLimd (GPL, NetCDF to raster) — [CLimd CRAN](https://cran.r-project.org/web/packages/CLimd/refman/CLimd.html). CLI imddata exports NetCDF — [PyPI imddata](https://pypi.org/project/imddata/)
- Effort: low for download (hours), moderate for DSP paperwork (days to weeks, not documented); district-month aggregation about 1 day of code.

**NASA POWER - UNVERIFIED (search summary only; power.larc.nasa.gov not reachable)**
- Daily point endpoint `/api/temporal/daily`, public, no authentication — [POWER API docs (search result)](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)
- Meteorology from MERRA-2 on a 1/2 x 5/8 deg grid; solar from CERES SYN1deg (1 deg); recent days from GEOS-IT — [POWER data sources](https://power.larc.nasa.gov/docs/methodology/data/sources/)
- Rate limit: no fixed published number; POWER team says usage is monitored; a 2021 reply cited 30 requests/min for the climatology endpoint (may be outdated) — [Earthdata forum](https://forum.earthdata.nasa.gov/viewtopic.php?p=15146); [ropensci/nasapower issue 57](https://github.com/ropensci/nasapower/issues/57)
- Citation: publications must include POWER reference and data reference (service name, version, access date); POWER asks to be notified of publications — [POWER referencing](https://power.larc.nasa.gov/docs/referencing/). No explicit licence text found; one aggregator labels it "Open Data (NASA)" — [GeoDataAccess.jl page](https://rallypointone.github.io/GeoDataAccess.jl/dev/sources/nasa_power.html) (secondary)
- Python/R: `nasapower` R package (rOpenSci) wraps the API; in Python plain `requests` JSON/CSV works. Variables not verified by me (typical: T2M, PRECTOTCORR, RH2M - names not confirmed this session).
- Quality: ~50 km cells; Manipur is smaller than a handful of cells, so valleys and ridges in one cell get the same value (inference).

**ERA5-Land - UNVERIFIED (search summary only)**
- Hourly, 1950 to ~3 months before real time, 0.1 x 0.1 deg download grid (native ~9 km), dataset id `reanalysis-era5-land` — [CDS ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land); [ECMWF note](https://confluence.ecmwf.int/x/mcQTJg)
- Access: free CDS account, API token, accept dataset licence, `cdsapi` Python client; also in Google Earth Engine (`ECMWF/ERA5_LAND_HOURLY`) — [GEE catalog](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_HOURLY). CDS licence wording, queue/rate limits: not found (I saw nothing on the post-2024 CDS key format).
- Known issue: three components of total evapotranspiration swapped; accumulations follow ERA-Interim/Land convention — [ECMWF known issues](https://confluence.ecmwf.int/x/mcQTJg)
- Mountain quality: Everest-region evaluation found ERA5-Land fails local processes, temperature fine only with a lapse-rate adjustment, cold bias, and large monsoon precipitation overestimation — [Frontiers / Everest study via search](https://www.frontiersin.org/articles/10.3389/feart.2022.907730) (the page found was a Qilian Mountains paper; the Everest result is from a separate result in the same search, URL not captured: treat as unverified). Qilian: ERA5-Land underestimates temperature, overestimates precipitation, RMSE 2.2 C — [Frontiers Qilian](https://www.frontiersin.org/articles/10.3389/feart.2022.907730)
- Licence for redistribution of derived district means: not verified. Copernicus products generally carry a CC-BY-style licence but I did not read the CDS licence text. Do not commit raw ERA5-Land files; commit derived aggregates with the attribution Copernicus requires (exact string: not found).

**CHIRPS - UNVERIFIED (search summary only)**
- Quasi-global (50S to 50N), 0.05 deg, 1981 to near-present, daily and pentad rainfall; Google Earth Engine catalog lists it as public domain, copyright waived; Funk et al. 2015 Sci Data is the reference (doi 10.1038/sdata.2015.66) — [GEE CHIRPS daily](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY); [Funk et al. PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4672685)
- A source says CHIRPS v2 was superseded by v3 in June 2025; Earth Engine still hosts v2.0 Final — [UCAR Climate Data Guide](https://climatedataguide.ucar.edu/climate-data/chirps-climate-hazards-infrared-precipitation-station-data-version-2); the v3 download route/licence: not found
- Access: files at data.chc.ucsb.edu (no account known; exact path not verified) or Earth Engine. Rainfall only (no temperature). NE India accuracy for CHIRPS: not found in my searches.

**Seasonal forecasts (high level) - UNVERIFIED (search summary only)**
- ECMWF SEAS5 via C3S CDS (`seasonal-original-single-levels`, `seasonal-monthly-single-levels`): 1 deg grid; real-time 51 members, hindcast mostly 25 members; hindcast period reported as 1981-2016 in one source and 1993-2016 in another (conflict) — [CDS seasonal original single levels](https://cds.climate.copernicus.eu/datasets/seasonal-original-single-levels); [EQC doc](https://eqc.climate.copernicus.eu/node/1822)
- Licence described as Copernicus licence, CC-BY-like (attribution) — [EQC doc](https://eqc.climate.copernicus.eu/node/1822) (not read in full).
- IMD monsoon onset/seasonal forecast products: no usable machine-readable archive found in my searches (not found). Use only as narrative context, not as covariates.
- Resolution 1 deg is a single or no cell per Manipur district, so it is of little use for district-month covariates without downscaling (inference).

### Inferences
- A defensible low-effort stack: IMD rainfall + temperature if DSP approval comes through, otherwise ERA5-Land (T2m, total precipitation, dewpoint for humidity) plus CHIRPS for rainfall; cross-check ERA5-Land vs CHIRPS vs IMD at district level and report disagreement as a quality flag.
- Because redistribution of IMD files is unclear, the public repo should ship a download script and checksums plus derived district-month tables only after IMD terms are checked.
- Humidity is not an IMD grid variable in the notes found; ERA5-Land dewpoint-derived RH or POWER RH are the likely humidity sources (inference; variable names unverified).

### Gaps
- IMD licence/redistribution terms, current DSP charges for academics: not found (portal not reachable).
- NASA POWER explicit licence text and current rate limit: not found.
- CDS licence text and rate limits after the 2024 platform change: not found.
- Any Manipur-specific validation of IMD, ERA5-Land, CHIRPS or POWER: not found; evidence is from Himalaya-wide or NE-India-wide studies.
- IMD monsoon onset forecast archive: not found.

## 2. Soil sources (SoilGrids 2.0, India Soil Health Card, HWSD)

### Takeaway
SoilGrids 2.0 is the practical, openly licensed (CC BY 4.0, per ISRIC FAQ via search) source for pH, organic carbon, texture and CEC with 90% prediction-interval layers; it is a 250 m model prediction and is weakest where field profiles are sparse. SHC data is the only source of real farm-level N/P/K/pH for Manipur, but I could not confirm an open licence on the official portal. HWSD v2 is non-commercial share-alike (CC BY-NC-SA 3.0 IGO), which constrains reuse.

### Cited Findings

**SoilGrids 2.0 (ISRIC) - UNVERIFIED (search summary only; docs.isric.org not reachable)**
- Licence: since 2019 SoilGrids products are CC BY 4.0 — [ISRIC SoilGrids FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html); also stated by [JRC aquaknow record](https://aquaknow.jrc.ec.europa.eu/node/18976)
- Properties/depths: six standard depths (0-5 cm to 100-200 cm); statistics: mean, Q0.05, Q0.5, Q0.95, uncertainty — [UNSW CES data guide](https://ces-unsw-edu-au.github.io/cesdata/docs/soil/global/isric-soil-grids). Uncertainty is the 90% prediction interval; the website uncertainty layer is the inter-quantile range divided by the median — [aquaknow record](https://aquaknow.jrc.ec.europa.eu/node/18976); [Poggio et al. 2021 SOIL](https://soil.copernicus.org/articles/7/217/2021/)
- Access: WebDAV for whole-globe VRT files (recommended for anything beyond one-off queries); REST web services also exist; ISRIC publishes notebooks for R, Python, bash; no account needed per the FAQ text I saw. Exact WebDAV URL, layer file names, REST rate limit: not found.
- File format: Cloud-optimised VRT/GeoTIFF tiles read with GDAL/rasterio (format detail from FAQ text, not opened).
- Resolution 250 m (SoilGrids250m paper). Cross-validation explained 56% (coarse fragments) to 83% (pH) of variance, average 61%; undersampled areas include glaciers, deserts — [Hengl et al. 2017 PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5313206/)
- India: Thar desert validation of SoilGrids 2.0 found pH RMSE about 1 unit; Andhra Pradesh study found local models cut pH RMSE from 0.837 (global) to 0.467 — [Bohrium abstract of the Thar validation](https://www.bohrium.com/paper-details/validation-of-soilgrids-2-0-in-an-arid-region-of-india-using-in-situ-measurements/864956177677549860-73925). Himalaya/NE India validation: not found.
- Effort: low (a day) for district-mean extraction with zonal statistics.

**India Soil Health Card (SHC) - UNVERIFIED (search summary only)**
- Official portal soilhealth.dac.gov.in (NIC-built workflow that registers samples and stores reports) — [PIB document](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/aug/doc2025816613501.pdf)
- A mirror on the India Data Portal lists a "Soil Nutrient Analysis" CSV resource under the Open Data Commons Attribution License, village-level, yearly (metadata inconsistent, e.g. years covered) — [India Data Portal SHC](https://ckandev.indiadataportal.com/dataset/soil-health-card). Whether data.gov.in / the official portal use the same licence: not found.
- AIKosh lists an SHC dataset described as 5 crore samples with GIS mapping; file size small so possibly a sample; licence not visible — [AIKosh SHC](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html)
- Manipur: Dataful lists "district and village wise soil health information for Manipur" (a third-party aggregator, terms not checked) — [Dataful Manipur](https://dataful.in/datasets/24077/); indiastat has Manipur sample counts for cycles 2017-18 and 2018-19 (paywalled aggregator) — [indiastat](https://www.indiastat.com/table/template/Manipur-state/agriculture/state-wise-number-soil-sample-collected-tested-pri/1164077)
- NRSC mentions district-level nutrient maps for 12 parameters — [NRSC](https://www.nrsc.gov.in/readmore_soil_health_card)
- SHC measures nutrients and pH by sampling cycle; mapping to crop-level labels is not provided (inference from scheme description).

**Harmonized World Soil Database (HWSD) - UNVERIFIED (search summary only)**
- v2.0 (v2.01 released Sept 2023; GAEZ news mentions v2.2) with .mdb database and raster downloads from FAO Soils Portal — [FAO Soils Portal HWSD v2.0](https://www.fao.org/soils-portal/data-hub/soil-maps-and-databases/harmonized-world-soil-database-v20/en/)
- Licence of the technical report: CC BY-NC-SA 3.0 IGO (non-commercial, share-alike), rights queries to copyright@fao.org — [IIASA repository record](https://pure.iiasa.ac.at/18595). Whether the data files carry the same licence: not confirmed.
- Resolution (reported by HWSD documentation as ~1 km): not confirmed in my results.

### Inferences
- For Manipur covariates, SoilGrids pH/SOC/texture at 0-30 cm (depth-weighted mean of the first layers) with the Q0.05/Q0.95 band as an uncertainty feature is the cheapest option. Using the band as a feature or conformal-score input fits the project's uncertainty theme.
- SHC should be treated as potential label-side/validation data for N/P/K/pH, not as a freely redistributable table, until the licence is confirmed with the portal or via a data.gov.in listing. NC-SA licensed HWSD should not be bundled in a repo intended to be freely reusable.

### Gaps
- ISRIC WebDAV URL and REST rate limit: not found.
- SHC open licence on the official portal, bulk download route and any Manipur table: not found.
- SoilGrids accuracy in Manipur/NE India or Himalaya: not found.
- HWSD data (not report) licence and resolution: not found.

## 3. Remote sensing (Sentinel-1, Sentinel-2) and free-tier limits

### Takeaway
Sentinel data are free, full and open with a prescribed attribution notice, so derived NDVI-type district summaries can be shared with attribution. Cloud cover in the monsoon makes Sentinel-2 weak for Manipur Kharif; Sentinel-1 SAR is the usual fallback. Free-tier numbers are volatile; the figures I found are conflicting and partly dated.

### Cited Findings
**Licence - UNVERIFIED (search summary only)**
- Free, full and open access, no warranty; reproduction, distribution and adaptation allowed; modified data requires the notice "Contains modified Copernicus Sentinel data [Year]"; recipients must be told the source — [Copernicus Sentinel data licence](https://ads.atmosphere.copernicus.eu/licences/ec-sentinel); [Sentinel Data Legal Notice](https://sentinel.esa.int/documents/247904/690755/Sentinel_Data_Legal_Notice); CDSE terms — [CDSE T&C](https://dataspace.copernicus.eu/node/10). A USGS page labels the notice "Public Domain", which conflicts with the attribution wording; the licence text controls — [USGS Sentinel-2 terms](https://www.usgs.gov/media/files/sentinel-2-terms-and-conditions)

**Copernicus Data Space Ecosystem (CDSE) - UNVERIFIED (search summary only)**
- Free account; APIs: OData/STAC catalogue download, Sentinel Hub, openEO. Free openEO credits: one page says 10,000 per month for general users, another dated item says a temporary boost to 10,000 (earlier 4,000), so the standing figure is unclear — [openEO credit usage](https://documentation.dataspace.copernicus.eu/APIs/openEO/credit_usage.html); [boost announcement](https://dataspace.copernicus.eu/node/1681)
- An undated forum post says Sentinel Hub via CDSE limits users to 10,000 requests and 10,000 processing units per month — [CDSE forum](https://forum.dataspace.copernicus.eu/t/band-data-offering-disparities-from-sentinel-hub/323). Per-product download caps: not found. Quota page: [CDSE Quotas](https://documentation.dataspace.copernicus.eu/Quotas.html) (not read).

**Google Earth Engine - UNVERIFIED (search summary only)**
- Noncommercial quota tiers start 27 April 2026: Community 150 EECU-hours/month (all verified noncommercial projects), Contributor 1,000 EECU-hours (billing account required, not charged), Partner 100,000 EECU-hours (application; climate adaptation/mitigation/nature focus). Over-quota projects go to restricted mode; yearly noncommercial re-verification; using multiple projects to dodge limits is prohibited — [GEE noncommercial tiers](https://developers.google.com/earth-engine/guides/noncommercial_tiers)
- Sentinel-2 / Sentinel-1 asset IDs and any dataset-specific terms: not found in my results (`COPERNICUS/S2_SR_HARMONIZED` was my query, not a confirmed ID).

**Microsoft Planetary Computer - UNVERIFIED (search summary only)**
- STAC root https://planetarycomputer.microsoft.com/api/stac/v1, collection `sentinel-2-l2a`; `pystac-client` with `planetary_computer.sign_inplace` auto-signs asset URLs — [PC quickstart](https://planetarycomputer.microsoft.com/docs/quickstarts/reading-stac). Free-tier limits, account requirement and terms: not found. A newer "Planetary Computer Pro" product uses different auth — [Microsoft Learn](https://learn.microsoft.com/en-us/azure/planetary-computer/api-tutorial). The public Hub's current status in late 2026 was not verified.

### Inferences
- Cheapest reproducible route: STAC query on Planetary Computer or CDSE with a script that pulls monthly median NDVI per district; record the route's date and version. GEE is convenient but quota/terms change (new tiers in 2026), and GEE code is not fully reproducible outside GEE.
- District-month NDVI is optional for the first real-label study; it adds effort (days) and cloud-gap handling.

### Gaps
- Current CDSE free quotas and per-download limits; Planetary Computer free-tier terms; Sentinel-1 access specifics; cloud-cover statistics for Manipur: not found.

## 4. Crop-requirement envelopes (EcoCrop, Recocrop, GAEZ v5, Crop Ontology, AGROVOC)

### Takeaway
The only machine-readable envelope table I could actually open is the EcoCrop-derived `ecocrop.rds` shipped in the Recocrop GitHub repo (1,710 taxa, 35 columns, includes [min, opt_lo, opt_hi, max] for temperature, annual rainfall and pH, plus growing-season days). It covers all 22 Kaggle crops. It has no N, P, K or humidity, and its rainfall is annual, not monthly. The licence for the data rows is unresolved (package code is GPL-3; the data come from FAO's former EcoCrop site whose terms I could not find). GAEZ v5 offers modelled suitability and yield maps, not a clean per-crop requirement table I could confirm.

### Cited Findings

**Recocrop package and `ecocrop.rds` - VERIFIED (opened the files)**
- Repo: cropmodels/Recocrop; code licence GPL (>= 3) — [DESCRIPTION](https://raw.githubusercontent.com/cropmodels/Recocrop/master/DESCRIPTION); [LICENSE](https://raw.githubusercontent.com/cropmodels/Recocrop/master/LICENSE). The master DESCRIPTION I read shows version 0.4-0 dated 2021-05-04, while search results say CRAN's latest release is 2025-07-21; I did not compare data files across versions.
- The help page (parameters.Rd) says: default ecocrop parameters for 1710 taxa; "derived from values that used to be available on the website of the Food and Agricultural Organization (FAO)"; "User beware: These parameters are expert opinion and not necessarily optimal" — [man/parameters.Rd](https://raw.githubusercontent.com/cropmodels/Recocrop/master/man/parameters.Rd)
- `ecocropPars(name)` returns a four-row matrix per crop for `prec` (monthly, derived by dividing FAO annual precipitation by growth duration in months plus one), `tavg`, `ktmp` (killing temp: KTMP-1 and KTMP+1, upper values Inf), `ph`, with `duration` = GMIN plus one month unless GMAX equals GMIN — [man/parameters.Rd](https://raw.githubusercontent.com/cropmodels/Recocrop/master/man/parameters.Rd)
- Full raw table is at `inst/parameters/ecocrop.rds` (help page example: `system.file("parameters/ecocrop.rds", package="Recocrop")` then `readRDS`) — [man/parameters.Rd](https://raw.githubusercontent.com/cropmodels/Recocrop/master/man/parameters.Rd); file: [ecocrop.rds](https://raw.githubusercontent.com/cropmodels/Recocrop/master/inst/parameters/ecocrop.rds) (77 KB gzip). I downloaded and read it with Python `pyreadr` (pip, no R needed): 1,710 rows x 35 columns.
- Columns (read from the file): NAME, FAMNAME, SCIENTNAME, CODE, GMIN, GMAX, KTMP, TMIN, TOPMN, TOPMX, TMAX, RMIN, ROPMN, ROPMX, RMAX, LIG, LIGR, PP, PPMIN, PPMAX, TEXT, TEXTR, DEP, DEPR, DRA, DRAR, PHMIN, PHOPMN, PHOPMX, PHMAX, SAL, SALR, FER, FERR, LIMITS. Numeric envelope fields: temperature TMIN/TOPMN/TOPMX/TMAX; annual rainfall RMIN/ROPMN/ROPMX/RMAX; pH PHMIN/PHOPMN/PHOPMX/PHMAX; season length GMIN/GMAX; killing temp KTMP. Qualitative codes: LIG/LIGR (light), PP (photoperiod class with PPMIN/PPMAX), TEXT/TEXTR (texture), DEP/DEPR (depth), DRA/DRAR (drainage), SAL/SALR (salinity), FER/FERR (fertility). Units and the letter-code legend were not documented in anything I opened (not found); in the Recocrop help, temperature is average temperature and rainfall is annual.
- Name coverage for the 22 Kaggle crops (matched by name/scientific name in the rds): present for all 22. Examples of row names: rice - "Rice paddy (Japonica)" and "Rice upland (Japonica)" (more rice-like rows exist; the list was truncated by my filter); maize - "Maize" (Zea mays s. mays) plus variety rows; chickpea - "Chick pea"; kidneybeans - "Bean, Common" (Phaseolus vulgaris; no separate kidney-bean row found); pigeonpeas - "Pigeon Pea"; mothbeans - "Moth bean"; mungbean - "Mung bean"; blackgram - "Urd bean" (Vigna mungo); lentil - "Lentil"; pomegranate - "Pomegranate *"; banana - "Banana" (two Musa rows); mango - "Mango"; grapes - "European wine grape"; watermelon - "Watermelon"; muskmelon - "Musk melon"; apple - "Apple" (two rows, Malus sylvestris and Malus domestica); orange - "Sweet orange"; papaya - "Papaya"; coconut - "Coconut"; cotton - "Cotton, American upland" plus tree/Levant/Pima cotton; jute - "White Jute" and "Long-fruited Jute"; coffee - "Coffee arabica" and "Coffee robusta". These matches are by my string search; the choice among multiple rows needs agronomic judgement.
- Missing-value check on those rows: the numeric temperature, rainfall, pH, GMIN fields are populated, but KTMP is blank/zero for most rows (loaded as text type), so killing-temperature should not be used as a required field. 1,265 of 1,710 names carry a trailing "*"; I found no explanation of the asterisk (not found).
- Not in the table: nitrogen, phosphorus, potassium (only a qualitative fertility class FER), and humidity. Both are features of the common Kaggle crop dataset (as I understand it from the task; not sourced here).

**FAO EcoCrop (original) - UNVERIFIED (search summary only)**
- Developed by FAO in 1999, over 2,568 species, limited environmental parameters; discontinued around 2015 and now accessible through the GAEZ platform because demand remained high — [FAO EcoCrop page](https://www.fao.org/geospatial/data-and-tools/data-portals/ecocrop/en). Fields incl. min/max temperature, annual precipitation, soil pH, light, Köppen zone, photoperiod, latitude, altitude and other soil traits — [FAO land-water EcoCrop](https://www.fao.org/land-water/resources/tools/databases/ecocrop/en). Licence/terms of the EcoCrop data: not found. The current download route (CSV or query only) on the GAEZ platform: not found.
- Rows in Recocrop (1,710) are fewer than the FAO count (2,568), so the package is a subset or older snapshot (inference from the two numbers).

**FAO GAEZ v5 - UNVERIFIED (search summary only)**
- 30 arc-second (~1 km) outputs for attainable yield and crop suitability, four future periods (2021-2040, 2041-2060, 2061-2080, 2081-2100), new crops incl. traditional/adapted crops; GAEZ v5 Data Portal gives free access, visualisation and download; separate GAEZ v5 Geospatial Platform (open access) — [FAO GAEZ](https://www.fao.org/gaez/en/); [FAO land-water GAEZ](https://www.fao.org/land-water/resources/tools/databases/gaez/en)
- Licence: not found on FAO pages. A third-party project lists it as CC BY 4.0 plus FAO database terms, with bulk downloads via data.apps.fao.org — [GLADE data sources](https://sustainable-solutions-lab.github.io/GLADE/_sources/data_sources.rst.txt) (secondary). General FAO statistical databases moved to CC BY 4.0 on 1 July 2024, but that may not apply to GAEZ and third-party inputs may be excluded — [FAO DB terms](https://www.fao.org/contact-us/terms/db-terms-of-use). The v3.0 user agreement is personal and non-transferable with source referencing required; not applicable to v5 without checking — [GAEZ User Agreement](https://www.fao.org/fileadmin/user_upload/gaez/docs/User_Agreement_and_Disclaimer_EN.pdf)
- A "GAEZ v5 Model Documentation (2025)" exists on the FAO site and probably holds the crop parameter definitions; I did not open it (content: not found).
- Use here: modelled suitability index/attainable yield maps per crop can validate envelope-based suitability at Manipur locations; they are model outputs, not literature envelopes.

**Vocabularies (not envelopes) - UNVERIFIED (search summary only)**
- Crop Ontology: ontologies released under CC BY 4.0, DOIs on Zenodo — [Alliance Bioversity-CIAT](https://alliancebioversityciat.org/tools-innovations/crop-ontology); trait/variable definitions, not climatic requirement ranges (inference). AGROVOC licence: not found in results (not verified).

### Inferences
- A 22-crop `crop x feature -> [min, opt_lo, opt_hi, max]` table can be generated mechanically from `ecocrop.rds` for temperature, annual rainfall and pH, with row-level provenance (rds row CODE, SCIENTNAME, FAO EcoCrop as upstream, Recocrop commit hash). N, P, K and humidity envelopes cannot come from this source and need other literature or Soil Health/agronomy sources, each cited per row.
- Unit mismatch to resolve before use: EcoCrop rainfall is annual mm (growing-season totals in the crop sense), Kaggle-style rainfall is of unstated period, and temperature is mean temperature; monthly conversion must follow the Recocrop rule or be stated explicitly.
- Redistribution of the numbers is the legal risk: GPL-3 covers the package, not clearly the FAO-derived data. Safer to ship the extraction script plus row IDs and cite FAO EcoCrop, rather than committing the rds/CSV, until FAO terms are confirmed (ask FAO / GAEZ contact).
- The 52 AgriField crops: I did not have the crop list, so coverage is untested. Many local NE India crops (e.g. Manipur black rice, Naga/King chilli) may be absent; expect partial coverage.
- Suggested extraction (reproducible, run in an isolated directory; not executed beyond reading):
  `python3 -I -c "import pyreadr; df=pyreadr.read_r('ecocrop.rds')[None]; df.to_csv('ecocrop_full.csv', index=False)"`

### Gaps
- EcoCrop data licence; current official download route; legend for qualitative codes and the "*" suffix; units of each field: not found.
- GAEZ v5 official licence and file format (GeoTIFF vs other) and the bulk download URL: not found.
- AgriField 52-crop coverage in EcoCrop: not tested (list not provided).
- Peer-reviewed sources for N/P/K/humidity envelopes: not researched in this note.

## 5. Practical question: minimal set for (a) Paper 2 sourced envelope priors and (b) Manipur district-month covariates

### Takeaway
Minimum for (a): EcoCrop-derived `ecocrop.rds` (verified, 22/22 crops) for temperature, rainfall and pH envelopes, cited to FAO EcoCrop with Recocrop's caveat "expert opinion", plus GAEZ v5 suitability maps as an independent cross-check once its licence is confirmed. Minimum for (b): ERA5-Land (or IMD if approved) for temperature and humidity-proxy, CHIRPS for rainfall, SoilGrids 2.0 for pH/organic carbon/texture with its 90% interval; SHC only if a licence-cleared district table can be obtained.

### Cited Findings
- Verified envelope source: [ecocrop.rds](https://raw.githubusercontent.com/cropmodels/Recocrop/master/inst/parameters/ecocrop.rds) with documentation [parameters.Rd](https://raw.githubusercontent.com/cropmodels/Recocrop/master/man/parameters.Rd) (see section 4).
- Candidate weather sources and their licence/quality notes: sections 1 and 2 above (all search-summary only).

### Inferences
- (a) Minimal envelope stack: ecocrop.rds (T, rainfall, pH, season length) + a literature step for N/P/K/humidity with a citation per row + GAEZ v5 as validation. Each row's provenance = {source name, upstream FAO EcoCrop, row CODE, Recocrop version/commit, retrieval date, licence status 'unresolved'}. Do not publish numeric tables as CC-licensed until FAO terms are confirmed.
- (b) Minimal covariate stack for Manipur: SoilGrids (CC BY 4.0) + ERA5-Land via CDS (free account) + CHIRPS rainfall; add IMD later as a comparison layer if the DSP route is worth the paperwork. NASA POWER is the fastest no-account sanity check but is too coarse for Manipur's relief. State the terrain-related limitations (sparse stations, reanalysis wet bias in monsoon, SoilGrids sparse sampling) in the paper.
- Rough effort: envelope table from rds, 0.5 to 1 day; ERA5-Land + CHIRPS + SoilGrids district-month assembly, 2 to 4 days; SHC licence clearance and extraction, unknown (blocked on licence).

### Gaps
- Real-label source for Manipur crops (district crop statistics) is outside this note's scope.
- Licence clearance for EcoCrop rows, GAEZ v5, IMD files, and SHC remains the main open item.
