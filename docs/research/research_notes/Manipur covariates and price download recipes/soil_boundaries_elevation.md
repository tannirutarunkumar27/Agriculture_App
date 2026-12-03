# Soil, district boundaries/centroids and elevation data for Manipur (district x year x crop yield panel)

Evidence legend (research date 2026-12-03):
- **[C]** = confirmed from a returned WebSearch result. WebFetch was blocked for every host tried (docs.isric.org, en.wikipedia.org, ckandev.indiadataportal.com, dataful.in all returned ENOTFOUND), so "confirmed" means "stated in a search-result summary with a URL", NOT "I read the page". Never seen: raw column names, current version numbers, live URLs' contents.
- **[R]** = recalled from training knowledge / my own inference; unverified. Test before relying on it.
- No URL below was invented; every URL appears in a search result. Hosts the user should run from their own machine: files.isric.org, maps.isric.org, lgdirectory.gov.in, github.com/datameet/maps, geoboundaries.org, gadm.org, copernicus-dem-30m.s3.amazonaws.com, earthdata.nasa.gov, cau.ac.in.

---

## Q1. Which soil source has real measured N/P/K for Manipur districts, and which only gives modelled estimates?

### Takeaway
Only the Soil Health Card (SHC) data (lab-tested samples, dashboard soilhealth.dac.gov.in, mirrored by India Data Portal / AIKosh / Dataful) are measured and include N, P, K, pH, organic carbon for Manipur. SoilGrids 2.0 is a machine-learning model: it gives pH, total nitrogen, SOC, sand and clay (no P, no K) with no Manipur-specific measurement guarantee, and is the only source that is gap-free and has a uniform join to any polygon. Whether Manipur rows are complete and at what granularity in the open SHC releases is NOT verified.

### Cited Findings

**SoilGrids 2.0 (modelled)**
- Access routes: REST API, WCS, and WebDAV VRT. ISRIC docs say all SoilGrids maps are available via WCS, "the most convenient way of obtaining spatial subsets" [C] — [SoilGrids WCS](https://docs.isric.org/globaldata/soilgrids/wcs.html), [SoilGrids access FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html)
- REST API status: ISRIC documentation says the REST API had issues and the service was temporarily paused; fair-use policy 5 calls/minute [C]; the SoilInfo page says the *older* REST API is no longer operational (it served SoilGrids 2017) [C]. I found no confirmation the v2.0 endpoint has resumed — do not build the pipeline on it. — [SoilGrids access FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html), [SoilInfo](https://www.isric.org/explore/soilinfo), [REST entry page](https://rest.isric.org/)
- REST v2.0 shape (if it is up): endpoint `properties/query` with `lon`, `lat`, `property`, `depth`, `value` (mean, Q0.05, Q0.50, Q0.95, uncertainty); docs at rest.isric.org/soilgrids/v2.0/docs; beta status "occasional issues and downtimes" [C] — [soilDB fetchSoilGrids](https://search.r-project.org/CRAN/refmans/soilDB/html/fetchSoilGrids.html), [REST entry page](https://rest.isric.org/)
- WCS: one service per property; a GetCapabilities returns 24 coverages = 6 depth intervals x 4 quantiles; coverage id example `nitrogen_5-15cm_Q0.5`; example request (confirmed for nitrogen): `https://maps.isric.org/mapserv?map=/map/nitrogen.map&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=nitrogen_5-15cm_Q0.5&FORMAT=GEOTIFF_INT16&SUBSET=X(-1784000,-1140000)&SUBSET=Y(1356000,1863000)&` — note the SUBSET coordinates are in the maps' native Interrupted Goode Homolosine metres, not lon/lat [C] — [SoilGrids WCS](https://docs.isric.org/globaldata/soilgrids/wcs.html)
- Homolosine is not mandatory; WMS/WCS also publish other CRSs (list not captured) [C] — [SoilGrids access FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html)
- IGH proj string used by ISRIC examples: `+proj=igh +lat_0=0 +lon_0=0 +datum=WGS84 +units=m +no_defs`; GDAL examples use `gdal_translate ... -tr 250 250 -projwin <bb> -projwin_srs <igh> -co COMPRESS=DEFLATE` on the VRT; if SSL errors, `--config GDAL_HTTP_UNSAFESSL YES` [C] — [Access WCS with R](https://docs.isric.org/globaldata/soilgrids/wcs_from_R.html), [WebDAV: R](https://docs.isric.org/globaldata/soilgrids/webdav_from_R.html)
- Bulk/direct: WebDAV base `files.isric.org/soilgrids/latest/data/`, anonymous login, VRT files per property/depth/statistic, e.g. `phh2o/phh2o_0-5cm_mean.vrt`; tiled GeoTIFFs in sub-folders like `phh2o/phh2o_0-5cm_mean/tileSG-009-073/`; GDAL prefix `/vsicurl/https://files.isric.org/soilgrids/latest/data/` works (geodata R package) [C] — [WebDAV docs](https://docs.isric.org/globaldata/soilgrids/WebDav.html), [soil_grids_vsi (geodata)](https://rspatial.github.io/geodata/reference/soil_grids_vsi.html), [files index](https://files.isric.org/soilgrids/latest/data). One search summary said each global map is ~5 GB and the service gives VRT, not COG, in the docs; soilDB can fetch "COG subsets" [C, from summary]. Do NOT download whole maps; read windows via /vsicurl. The index page timestamps seen were 2020-2023, so "latest" may not be newer than that [C].
- Licence: CC BY 4.0 since 2019 (an older 2016 mailing-list post said ODbL, pre-2.0) [C, via search summary, licence page not opened] — [R-sig-Geo 2016 post](https://stat.ethz.ch/pipermail/r-sig-geo/2016-July/024732.html), [SoilGrids home](https://docs.isric.org/globaldata/soilgrids/)
- Variables and stored units (integer rasters; divide by factor): phh2o pH x10 -> /10; nitrogen cg/kg -> /100 = g/kg; soc dg/kg -> /10 = g/kg; sand and clay g/kg -> /10 = % (g/100g). ocd differs (FAQ says hg/m3 factor 10 vs GEE says hg/dm3) — avoid ocd [C] — [SoilGrids layers FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html), [GEE community catalog](https://gee-community-catalog.org/projects/isric/)
- Standard depth intervals: 0-5, 5-15, 15-30, 30-60, 60-100, 100-200 cm; statistics: mean, Q0.05, Q0.5, Q0.95, uncertainty [C] — [soilDB fetchSoilGrids](https://search.r-project.org/CRAN/refmans/soilDB/html/fetchSoilGrids.html), [SoilGrids WCS](https://docs.isric.org/globaldata/soilgrids/wcs.html)
- SoilGrids has no available-P or available-K layer: the layer list returned (nitrogen, phh2o, soc, ocd, ocs, clay, sand, etc.) contains none [C, absence in returned lists only]. Nitrogen there is total N, not the KMnO4 "available N" used by SHC [R].

**Soil Health Card (measured)**
- SHC scheme analyses pH, EC, organic carbon, available N, P, K, S and micronutrients [C] — [PIB document](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/aug/doc2025816613501.pdf)
- Parliament answer: Manipur had 251,334 SHCs issued; district-wise counts for 2023-24 and 2024-25 are in an annexure (counts only, no nutrient values) [C] — [Lok Sabha document](https://eparlib.sansad.in/bitstream/123456789/2989191/1/AS34_TvCLSp.pdf)
- India Data Portal mirror "Soil Nutrient Analysis" (dataset `soil-health-card`): national, includes district and development block fields and a village-granularity data dictionary (village code, nutrient type, nutrient name, nutrient level, value); says source is the ministry's soilhealth.dac.gov.in nutrient dashboard; last updated 26-08-2025; yearly frequency. Search summary says Manipur completeness NOT verified [C] — [Soil Health Card dataset](https://ckandev.indiadataportal.com/dataset/soil-health-card), [Soil Nutrient Analysis resource](https://ckandev.indiadataportal.com/dataset/soil-health-card/resource/024cf507-4281-4c89-a40e-37b5add3a4df)
- AIKosh SHC dataset: nationwide, file `SHCDataset.csv`, described as 5 crore samples with nutrient levels and fertilizer recommendations; one summary calls it plot-level, another village-level (conflict; check the file) [C] — [AIKosh SHC dataset](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html)
- Dataful (third-party aggregator) lists "Soil Health Data: District and Village wise Soil Health Information for Manipur" with year, district, village, location; N, P, K, S, OC, pH, EC, B, Fe, Zn, Cu, Mn [C]. Licence/pricing and years covered NOT seen (aggregators often paywall; [R]) — [Dataful 24077](https://dataful.in/datasets/24077/)
- data.gov.in: no Manipur-tagged SHC resource found in the search [C, absence] — search results only.

**ICAR / state / CAU sources**
- Manipur Horticulture & Soil Conservation Dept page "Soil of Manipur": 4 orders, 8 suborders, 13 great groups, 23 subgroups; acidity and high P fixation are main constraints [C] — [Soil of Manipur](https://horticulture.mn.gov.in/soil-of-manipur/)
- ICAR page: red and yellow soils moderately deep, acidic, P-deficient [C] — [ICAR](https://icar.org.in/en/node/17274)
- 2026 CAU atlas ("Northeast.atlas FULL", AICRP on Micro- and Secondary Nutrients, Imphal Centre, with ICAR-IISS Bhopal; 896 pages; ISBN 978-81-964286-7-9; uploaded path suggests June 2026): district-level Manipur maps of available S, Zn, Fe, Cu, Mn, B on pp. 416-511. It is a PDF of maps, not a data table, and it covers S + micronutrients, NOT N/P/K [C] — [Northeast.atlas FULL](https://cau.ac.in/wp-content/uploads/2026/06/Northeast.atlas_FULL.pdf), [Atlas pp 1-9](https://cau.ac.in/wp-content/uploads/2026/06/Northeast.atlas-1-to-9.pdf)
- Manipur MARSAC GeoRISIM portal has soil fertility map details (appears rice-focused) [C] — [GeoRISIM](https://marsac.mn.gov.in/GeoRISIM/index.html)
- Manipur Agriculture Dept annual report 2025-26 PDF exists (may hold SHC district figures) [C, existence only] — [AA Report 2025-26](https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%202025-26_Agriculture%20Department.pdf)
- A 2014 study found NPK need on almost all acidic Manipur soils [C] — [serialsjournals](https://serialsjournals.com/abstract/70017_75.pdf)
- ICAR-NBSS&LUP: no district NPK dataset found [C, absence]. NBSS&LUP produced Manipur soil resource maps (1:250k) [R]; ICAR-NEH Complex (Lamphelpat, Imphal) has acidic-soil/lime research [R].

### Inferences
- Use SoilGrids for pH, SOC, N (total), sand, clay as time-invariant static covariates (single vintage, no year dimension) — fine for district cross-sectional differences, cannot explain year-to-year yield variation.
- Use SHC for available N/P/K only if the filtered Manipur rows have enough district coverage; SHC cycles (2015-17, 2017-19, 2023+) are the only time variation. Treat as district-level means with caution (samples not random; counts vary by district).
- Validate SoilGrids pH against SHC pH by district as a sanity check; expect SoilGrids to smooth hill/valley contrasts (250 m model, trained on few Manipur profiles — number of training profiles in NE India [R] small, unverified).
- CAU atlas can only support S/micronutrient covariates and would need manual table digitisation.

### Gaps
- Not verified: whether the India Data Portal / AIKosh / data.gov.in SHC files contain Manipur rows, in what years, at what granularity (village vs block vs plot), exact column names, file size, licence (likely NDSAP/GODL [R]).
- Dataful pricing and licence unknown.
- Whether SoilGrids REST v2.0 works today; current SoilGrids version number; exact WCS map file names for phh2o/soc/sand/clay (pattern `/map/<property>.map` inferred from nitrogen, [R]).
- ICAR-NBSS&LUP Manipur district NPK tables not located online.

---

## Q2. Which file/API gives Manipur district boundaries with LGD codes, and how do the 2016 reorganisation and the 9 legacy districts relate?

### Takeaway
No single open polygon file confirmed to carry LGD district codes. Best route: get polygons (DataMeet Census-2011 file = 9 legacy districts [R re. count]; or geoBoundaries/GADM filtered to Manipur) and LGD codes from the India Data Portal "District LGD Codes" CSV or the LGD portal, and join by normalised district name. The 2016 crosswalk (7 new districts -> parent) is confirmed by news summaries.

### Cited Findings

**2016 reorganisation** (gazette of 9 Dec 2016, 9 -> 16 districts) [C]:
- Tengnoupal <- Chandel
- Kakching <- Thoubal
- Kamjong <- Ukhrul
- Pherzawl <- Churachandpur
- Jiribam <- Imphal East
- Kangpokpi (Sadar Hills) <- Senapati
- Noney <- Tamenglong
Sources: [Business Standard (IANS)](https://www.business-standard.com/article/news-ians/manipur-creates-seven-new-districts-116120900523_1.html), [Business Standard (PTI)](https://www.business-standard.com/article/pti-stories/manipur-cabinet-decides-formation-of-7-new-districts-116120900339_1.html), [Morung Express](https://morungexpress.com/manipur-government-creates-7-new-districts-0), [List of districts of Manipur (Wikipedia)](https://en.wikipedia.org/wiki/List_of_districts_of_Manipur). Second search separately confirmed Tamenglong -> Noney and Chandel -> Tengnoupal; the Jiribam <- Imphal East pairing came from the first search's summary of these same pages and was not independently restated in the second (I also recall it as correct [R]). Disputed by United Naga Council (blockade) over Kangpokpi/Jiribam [C] — [IDSA](https://idsa.in/publisher/comments/the-creation-of-new-districts-in-manipur-administrative-necessity-versus-naga-territorial-aspirations). A mapsofindia table gives Kamjong HQ as Pherzawl (likely typo) [C] — [mapsofindia new districts 2016](https://mapsofindia.com/my-india/government/new-districts-formed-in-2016-in-india-a-snapshot).
- The 9 legacy districts (Census 2011): Bishnupur, Chandel, Churachandpur, Imphal East, Imphal West, Senapati, Tamenglong, Thoubal, Ukhrul [R; consistent with the 7 parents above plus Bishnupur and Imphal West; search confirmed 9 districts in Census 2011 and Census state code 14 and Chandel district code 09] — [Census India catalog](https://censusindia.gov.in/nada/index.php/catalog/43013), [Manipur Village Directory](https://www.mapsofindia.com/villages/manipur/)
- Bishnupur and Imphal West were not parents of any new district [inference from the above list].
- Census note: one Wikipedia snapshot says 2027 census boundaries frozen until 31 March 2027; a Jan 2025 report says no consensus on the 7 new districts [C, low-quality aggregator summary] — [Wikipedia list](https://en.wikipedia.org/wiki/List_of_districts_of_Manipur).

**LGD (Local Government Directory)**
- lgdirectory.gov.in/downloadDirectory.do offers "All Districts of a State" (select Manipur), plus all states / districts / sub-districts; formats Pdf, Html, Xls, ODT; captcha; CSV not confirmed on that page [C] — [LGD download](https://lgdirectory.gov.in/downloadDirectory.do)
- Open mirrors: India Data Portal "District LGD Codes" CSV (national; district and state LGD codes) [C] — [District LGD Codes](https://ckandev.indiadataportal.com/dataset/lgd-codes/resource/19df978a-675e-4ff5-8015-d0e1de447319); State and Block LGD codes also there ([State](https://ckandev.indiadataportal.com/dataset/lgd-codes/resource/9ac39fa8-29b4-41e4-acdb-c81190a8c56f), [Block](https://ckandev.indiadataportal.com/dataset/lgd-codes/resource/bdf22015-a213-4e23-b693-ca40bec4346e)); AIKosh mirrors LGD districts/states ([districts](https://aikosh.indiaai.gov.in/home/datasets/details/local_government_directory_lgd_districts.html)); data.gov.in "LGD - States" updated monthly, no API [C] — [data.gov.in LGD states](https://www.data.gov.in/resource/local-government-directory-lgd-states)
- Community dump of LGD in CSV: planemad/india-local-government-directory, pointing to ramseraph.github.io/opendata/lgd/ (not opened; currency unknown) [C] — [planemad repo](https://github.com/planemad/india-local-government-directory)
- Manipur LGD district codes: NOT found in results. LGD keeps historical/changed entities (old and new codes) [R].

**Polygon sources**
- geoBoundaries: API template `https://www.geoboundaries.org/api/current/gbOpen/[ISO3]/[ADM-LEVEL]/` -> JSON with direct links (GeoJSON, simplified GeoJSON, TopoJSON, zip; fields like `gjDownloadURL`, `staticDownloadLink`); India = IND, district = ADM2; no Manipur-only file, filter national file; licence: attribution only per README; also on HDX [C] — [gbWeb API](https://wmgeolab.github.io/gbWeb/api.html), [geoBoundaries GitHub](https://github.com/wmgeolab/geoboundaries), [HDX India](https://data.humdata.org/m/dataset/geoboundaries-admin-boundaries-for-india). Properties `shapeName`, `shapeID` (shapeName named in summary [C]); no LGD code field [R]. Whether IND ADM2 has 9 or 16 Manipur districts is NOT verified — count features after download.
- DataMeet maps: repo github.com/datameet/maps, folder `Districts` with Census 2001 and 2011 subfolders; licence: README says CC BY 4.0 unless stated (a project page says CC BY 2.5 India for constituency maps — conflict); boundaries digitised from Census atlas PDFs, generalised; mailing-list user questioned whether 2011 file's code fields are 2001 or 2011 codes [C] — [DataMeet Districts](https://projects.datameet.org/maps/districts/), [DataMeet maps (GitHub)](https://github.com/datameet/maps/tree/master/Districts), [README raw](https://raw.githubusercontent.com/datameet/maps/master/README.md), [mailing list on codes](https://groups.google.com/g/datameet/c/6NzhKiHezQM). A Census-2011 layer predates 2016, so it should hold the 9 legacy districts [inference].
- GADM 4.1 (16 July 2022); GeoPackage, shapefile, KMZ, R; non-commercial, academic publication use allowed, redistribution not; shapefile mirror pattern `geodata.ucdavis.edu/gadm/gadm4.1/shp/gadm41_IND_shp.zip` (seen in code sample, not verified); level-2 attribute `NAME_2` assumed; district count for Manipur not verified (I recall 9 [R]) [C re. licence/version] — [GADM licence](https://gadm.org/license.html), [pygadm](https://pypi.org/project/pygadm/)
- Survey of India: official boundaries not found as an open download [C, absence]; SoI-based official digital boundaries are restricted [R].
- Other Manipur boundaries: Stanford EarthWorks village boundaries 2001, assembly constituencies; OSM wiki list of Manipur districts [C] — [Stanford Manipur villages](https://purl.stanford.edu/wk299pr7802), [OSM Districts in Manipur](https://wiki.openstreetmap.org/wiki/Districts_in_Manipur).

### Inferences
- Simplest legacy-district polygon: DataMeet Census-2011 districts filtered to Manipur (9 features). If using a 16-district layer, dissolve with the crosswalk above (new district -> parent).
- Join key: normalised district name (strip case, spaces, "District"). Do not rely on any numeric code in free polygons until checked against Census 2011 state=14 / LGD CSV.
- The panel's district labels may mix pre- and post-2016 names; aggregate everything to the 9 legacy units to keep a stable panel across years (note: new-district yields from 2017 onward must be summed/area-weighted into parent; yield averages need area weights).
- Parent-district polygons themselves may have shifted slightly in 2016 beyond the carve-outs [unverified], so dissolve approach is approximate.

### Gaps
- No confirmed LGD district codes for Manipur (old vs new); no single polygon file with LGD codes found.
- Not verified: geoBoundaries IND ADM2 and GADM Manipur district counts/attribute names/versions; DataMeet exact field names.
- Official SoI boundary source/licence not established.
- Jiribam <- Imphal East pairing: confirmed only via summarised news; recommend checking against the Wikipedia list or gazette.

---

## Q3. Minimal pipeline: CSV with one row per legacy district — centroid lat/lon, mean elevation, mean pH, SOC, sand/clay (+ valley indicator)

### Takeaway
Download 9-district polygons (DataMeet 2011, or geoBoundaries ADM2 dissolved to 9), read SoilGrids windows through GDAL /vsicurl, fetch 9 Copernicus GLO-30 tiles (anonymous S3), and compute zonal means with rasterstats. Valley indicator: tag the four Imphal-valley districts (Imphal East, Imphal West, Bishnupur, Thoubal) as valley [R], plus a data-driven share of area below ~1,000 m... threshold is a choice, not a source fact.

### Cited Findings

**Copernicus DEM GLO-30**
- AWS bucket `copernicus-dem-30m`, region eu-central-1, ARN arn:aws:s3:::copernicus-dem-30m; list without account via `aws s3 ls --no-sign-request s3://copernicus-dem-30m/` [C] — [AWS registry](https://registry.opendata.aws/copernicus-dem/), [open-data-registry yaml](https://github.com/awslabs/open-data-registry/blob/main/datasets/copernicus-dem.yaml)
- File layout: `https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/Copernicus_DSM_COG_10_N54_00_W004_00_DEM/Copernicus_DSM_COG_10_N54_00_W004_00_DEM.tif`; "10" = GLO-30 (30 m), "30" = GLO-90; 1x1 degree tiles; format Cloud-Optimized GeoTIFF [C] — [sarpyx dem_utils](https://esa-philab.github.io/sarpyx/api/sarpyx_utils_dem_utils.html), [Sentinel Hub forum](https://forum.sentinel-hub.com/t/copernicus-dem-data-available-on-aws/3027)
- Tile coordinate convention: tile name gives the centre of the bottom-most pixels (DEA doc), so N24 = lat 24 to 25 [C] — [Digital Earth Africa COP-DEM](https://docs.digitalearthafrica.org/en/latest/data_specs/COP_DEM_specs.html)
- Licence: Copernicus/ESA "free on a free basis" licence (not CC BY); modified-data notice required; the AWS readme link was reported outdated (Planet community, April 2024); current wording on the Copernicus data space site [C] — [COPDEM-30 licence PDF](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf), [Planet community](https://community.planet.com/analysis-apis-81/copernicus-dem-license-update-on-aws-4965), [Copernicus data space COP-DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM). Some country tiles not public (list separate); not checked whether any Manipur/India tile is withheld [C].
- Manipur bbox roughly lon 93.0-94.8 E, lat 23.8-25.7 N [R]. So tiles N23-N25 x E092-E094 (use only those that exist; try E093 and E094 first); name template `Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM` [C pattern, R for the specific tile numbers].
- Also on GEE: `COPERNICUS/DEM/GLO30` (2024_1 page returned) [C] — [GEE GLO30](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30_2024_1)

**SRTM**
- NASA SRTM Global 1 arc-second V003 (SRTMGL1), LP DAAC; ~30 m; 1x1 degree tiles; 60N-56S; .hgt (also NetCDF `SRTMGL1_NC`); void-filled with ASTER GDEM v2 / GMTED2010; DOI 10.5067/MEASURES/SRTM/SRTMGL1.003; openly shared under EOSDIS data use guidance; metadata licence "U.S. government works" [C] — [data.gov catalog](https://catalog.data.gov/dataset/nasa-shuttle-radar-topography-mission-global-1-arc-second-v003), [Earthdata SRTMGL1](https://www.earthdata.nasa.gov/es/data/catalog/lpcloud-srtmgl1-003?page=8%2C0)
- Earthdata Login required for download: NOT confirmed in results; I recall it is required (free registration) [R]. Prefer Copernicus (no login).

**Valley vs hill**
- No source retrieved states district valley/hill classification. From recall [R]: Manipur has 9 original districts, of which 4 valley (Imphal East, Imphal West, Bishnupur, Thoubal) and 5 hill (Senapati, Tamenglong, Churachandpur, Chandel, Ukhrul); Imphal valley floor around 780-800 m asl and hills rising above 2,000 m. Verify against a government/Census source before publishing.

### Inferences — recipe (all code untested here; network was blocked)

**0. Environment (user's machine)**
```bash
pip install geopandas rasterio rasterstats shapely pyproj requests pandas numpy
# GDAL CLI (apt/conda) needed for gdalwarp; rasterio wheels bundle GDAL but not the CLI
```

**1. Boundaries (legacy 9)** — Option A DataMeet:
```bash
git clone --depth 1 https://github.com/datameet/maps.git   # large; or download the Districts/Census_2011 folder via the GitHub UI
# inspect: ls maps/Districts/Census_2011   (exact file name unverified)
```
Option B geoBoundaries (API path confirmed, response keys partly confirmed):
```python
import requests, geopandas as gpd
meta = requests.get("https://www.geoboundaries.org/api/current/gbOpen/IND/ADM2/", timeout=60).json()
url = meta["gjDownloadURL"]            # key named in search summary; if missing, print(meta.keys())
g = gpd.read_file(url)                 # shapeName, shapeID
print(g.columns.tolist(), len(g))
# filter to Manipur: geoBoundaries ADM2 has no state column [R] -> spatial filter with ADM1 Manipur polygon
adm1 = gpd.read_file(requests.get("https://www.geoboundaries.org/api/current/gbOpen/IND/ADM1/").json()["gjDownloadURL"])
mn = adm1[adm1.shapeName.str.contains("Manipur", case=False)]
g = g[g.representative_point().within(mn.unary_union)].copy()
```
Crosswalk dissolve to legacy 9 (use if the layer has 16 features; names must be matched to your file's spelling):
```python
PARENT = {"Jiribam":"Imphal East","Kakching":"Thoubal","Kamjong":"Ukhrul","Pherzawl":"Churachandpur",
          "Kangpokpi":"Senapati","Noney":"Tamenglong","Tengnoupal":"Chandel"}   # sources: Business Standard / Wikipedia (Q2)
g["legacy"] = g["shapeName"].map(lambda n: PARENT.get(n.strip().title(), n.strip().title()))
leg = g.dissolve(by="legacy", as_index=False)
assert len(leg) == 9, leg.legacy.tolist()
```

**2. LGD codes (name join)**
```python
import pandas as pd
lgd = pd.read_csv("lgd_districts.csv")   # India Data Portal "District LGD Codes" or LGD portal export; column names unverified
print(lgd.columns)  # then filter state == Manipur and merge on lower-cased district name
```

**3. Centroids** (project, then back to lon/lat; do not use geographic centroid directly)
```python
leg = leg.to_crs(4326)
c = leg.to_crs(32646).geometry.centroid.to_crs(4326)      # UTM 46N covers Manipur (92E-96E)
leg["centroid_lon"], leg["centroid_lat"] = c.x, c.y
```

**4. Elevation (Copernicus GLO-30, anonymous)**
```python
import numpy as np, rasterio, requests, os
from rasterio.merge import merge
b = leg.total_bounds  # minx,miny,maxx,maxy
tiles=[]
for lat in range(int(np.floor(b[1])), int(np.floor(b[3]))+1):
  for lon in range(int(np.floor(b[0])), int(np.floor(b[2]))+1):
    n=f"Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM"
    u=f"https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/{n}/{n}.tif"
    r=requests.get(u,timeout=300)
    if r.ok: open(f"{n}.tif","wb").write(r.content); tiles.append(f"{n}.tif")
srcs=[rasterio.open(t) for t in tiles]; arr,tr=merge(srcs)
meta=srcs[0].meta.copy(); meta.update(height=arr.shape[1],width=arr.shape[2],transform=tr)
with rasterio.open("dem_manipur.tif","w",**meta) as d: d.write(arr)
# alternatively: aws s3 cp --no-sign-request s3://copernicus-dem-30m/<tile>/<tile>.tif .
```
```python
from rasterstats import zonal_stats
zs = zonal_stats(leg, "dem_manipur.tif", stats=["mean","min","max","std","median"], all_touched=False, nodata=-32768)
leg["elev_mean_m"]=[z["mean"] for z in zs]; leg["elev_std_m"]=[z["std"] for z in zs]
# valley share: fraction of pixels below a threshold (choice, not a sourced fact), e.g. 1000 m
import numpy as np, rasterio.mask
def share_below(geom, thr=1000):
    with rasterio.open("dem_manipur.tif") as d:
        a,_=rasterio.mask.mask(d,[geom],crop=True,nodata=np.nan,filled=True); a=a[0].astype(float); a=a[~np.isnan(a)]
        return float((a<thr).mean())
leg["share_below_1000m"]=[share_below(g_) for g_ in leg.geometry]
leg["valley_flag_name"]=leg.legacy.isin(["Imphal East","Imphal West","Bishnupur","Thoubal"]).astype(int)  # [R] classification
```
(Note: nodata value for GLO-30 COG unverified; mask nodata after inspecting `rasterio.open(...).nodata`.)

**5. SoilGrids windows (WebDAV VRT through /vsicurl; reproject to lon/lat)** — path and `/vsicurl/` prefix confirmed; `gdalwarp -te` on a VRT in IGH is a standard GDAL pattern [R, untested here].
```bash
BASE=/vsicurl/https://files.isric.org/soilgrids/latest/data
for v in phh2o soc sand clay nitrogen; do
 for d in 0-5cm 5-15cm 15-30cm; do
  gdalwarp -overwrite -t_srs EPSG:4326 -te 92.9 23.7 94.9 25.8 -tr 0.0025 0.0025 -r bilinear \
    -co COMPRESS=DEFLATE "$BASE/$v/${v}_${d}_mean.vrt" ${v}_${d}.tif
 done
done
```
Fall back: WCS GetCoverage per ISRIC example (SUBSET in IGH metres; convert bbox with pyproj using the IGH proj string above), or `gdal_translate -projwin <ulx uly lrx lry> -projwin_srs "<igh>" -tr 250 250 ...` as in ISRIC docs.
```python
import numpy as np, rasterio
from rasterstats import zonal_stats
W={"0-5cm":5,"5-15cm":10,"15-30cm":15}; SCALE={"phh2o":10,"soc":10,"sand":10,"clay":10,"nitrogen":100}
def zmean(var, geoms):
    out=np.zeros(len(geoms)); 
    for d,w in W.items():
        zs=zonal_stats(geoms, f"{var}_{d}.tif", stats=["mean"], nodata=-32768 )  # check nodata with rasterio first
        out+= w*np.array([z["mean"] for z in zs],float)
    return out/sum(W.values())/SCALE[var]
for v in SCALE: leg[f"{v}_0_30cm"]=zmean(v, list(leg.geometry))
```
(pH is a log scale; averaging pH arithmetically is a common simplification. Units after scaling: pH, soc g/kg, sand/clay %, nitrogen g/kg. SOC and N weighted by thickness are approximate; ISRIC `ocs` 0-30 cm stock is an alternative [C re. exists].)

**6. Output**
```python
cols=["legacy","centroid_lat","centroid_lon","elev_mean_m","elev_std_m","share_below_1000m","valley_flag_name",
      "phh2o_0_30cm","soc_0_30cm","sand_0_30cm","clay_0_30cm","nitrogen_0_30cm"]
leg[cols].to_csv("manipur_legacy_district_covariates.csv", index=False)
```
Optional SRTM instead of Copernicus: Earthdata Login (free) -> Earthdata Search `SRTMGL1` -> tiles N23-N25 / E092-E094 (`N24E093.hgt` style, [R]); same zonal code.

### Gaps
- Nothing run end-to-end (all data hosts blocked); snippets are untested. Verify: gbOpen JSON keys, DataMeet file names/fields, GLO-30 nodata value, whether the three-row tile grid exists for Manipur, SoilGrids VRT `gdalwarp` behaviour, SoilGrids nodata (-32768 is a common integer nodata, [R]).
- Valley/hill district classification is recalled only; no source retrieved. The 1,000 m threshold is arbitrary.
- No evidence retrieved on SoilGrids accuracy in Manipur (hill/valley) or on how many NE-India training points exist.
- Earthdata Login requirement for SRTM not confirmed from results.
- Crosswalk caveat: area-weighting to merge post-2016 new-district yields into parents needs district areas, not sourced here.
