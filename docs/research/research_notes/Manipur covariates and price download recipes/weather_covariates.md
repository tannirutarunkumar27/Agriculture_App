# District-level weather covariates for Manipur (1997-2024): NASA POWER, CHIRPS v3, ERA5-Land, IMD gridded, TerraClimate

Research date: 2026-12-03. Provenance legend used throughout:
- **[CONFIRMED]** = stated in a search result returned in this session (URL given). Note: only WebSearch snippets were available. Almost every WebFetch failed (hosts power.larc.nasa.gov, chc.ucsb.edu, imdlib.readthedocs.io, developers.google.com, cds.climate.copernicus.eu, tds-proxy.nkn.uidaho.edu, pmc.ncbi.nlm.nih.gov, bennyistanto.github.io did not resolve; the pypi.org page for imdlib returned an error shell). So no official page was read in full; "confirmed" means "stated in a search-result snippet that cites that URL".
- **[RECALLED/UNVERIFIED]** = from model memory, not seen in any returned result. Every code snippet below is recalled/unverified unless stated, and has NOT been executed against the live services. The end user must test each call on their own machine.
- If the user wants these pages re-read in a later session, the hosts listed above need to be added to the session's allowed network domains.

---

## Q1. Which source is the most practical first choice, and what exact API call returns a daily CSV for a lat/lon?

### Takeaway
NASA POWER is the most practical first source: a keyless HTTPS GET to the daily point endpoint returns CSV for one lat/lon, with daily rain, Tmax/Tmin, RH and solar radiation in one call (max 20 parameters per request). Its drawback is coarse resolution (reanalysis, not station-based), so it should be a first-pass, with IMD 0.25 deg / CHIRPS v3 used to cross-check or replace rainfall.

### Cited Findings
- The NASA POWER daily point endpoint is `/api/temporal/daily/point`; an AG-community CSV example uses `parameters=T2M,PS,WS10M&community=AG&longitude=0&latitude=0&start=20170101&end=20170201&format=CSV`. — [NASA POWER daily API docs (as returned in search)](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)
- A maximum of 20 parameters can currently be requested in one submission for a single point. — [NASA POWER daily API docs](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)
- Dates are given as YYYYMMDD in `start` and `end`. — [NASA POWER daily API docs](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)
- Parameter names `RH2M`, `T2M`, `PRECTOTCORR` are used with the AG community on the daily API in the R `nasapower` client examples; `T2M_MAX` appears in a daily example using community RE; `ALLSKY_SFC_SW_DWN` appears in an example with community=re. A source confirming ALLSKY_SFC_SW_DWN under AG was not found; the parameter dictionary at https://power.larc.nasa.gov/parameters/ lists community applicability. — [nasapower get_power reference](https://search.r-project.org/CRAN/refmans/nasapower/html/get_power.html), [nasapower README](https://ftp.fau.de/cran/web/packages/nasapower/readme/README.html)
- The R client maintainers ask that published work acknowledge the POWER project (wording in the nasapower README). — [nasapower README](https://ftp.fau.de/cran/web/packages/nasapower/readme/README.html)
- POWER also publishes hourly and monthly temporal APIs and a "service-data-request" tutorial. — [POWER hourly docs](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/), [POWER monthly docs](https://power.larc.nasa.gov/docs/services/api/temporal/monthly/), [POWER API tutorial](https://power.larc.nasa.gov/docs/tutorials/service-data-request/api/)

### Inferences
- The exact working call (assembled from the confirmed endpoint/parameter pattern; [RECALLED/UNVERIFIED] in the details):
  ```
  https://power.larc.nasa.gov/api/temporal/daily/point?parameters=PRECTOTCORR,T2M,T2M_MAX,T2M_MIN,RH2M,ALLSKY_SFC_SW_DWN&community=AG&longitude=93.94&latitude=24.81&start=19970101&end=20250331&format=CSV
  ```
  (lon/lat shown are an illustrative point near Imphal, not a sourced centroid.)
- [RECALLED/UNVERIFIED] Response layout: a free-text header block ending in a line `-END HEADER-`, then CSV columns `YEAR,MO,DY,<PARAMS...>`; missing values coded `-999`. Parse by locating the `-END HEADER-` line, and set -999 to NaN.
- [RECALLED/UNVERIFIED] Daily POWER data start 1981 (covers 1997-2024); meteorology from NASA MERRA-2 (about 0.5 deg lat x 0.625 deg lon), solar from CERES; PRECTOTCORR is MERRA-2 precipitation bias-corrected toward gauge/satellite (GPCP-type) products. Manipur spans only ~3-4 grid cells in each direction, so 9 districts will share cells and district variation will be largely artificial.
- [RECALLED/UNVERIFIED] AG-community solar unit MJ/m2/day vs RE kW-hr/m2/day; check the CSV header units line. If ALLSKY_SFC_SW_DWN errors under AG, retry with community=RE.
- [RECALLED/UNVERIFIED] No API key or registration; the public page asks for fair use but a numeric rate limit was not verified. Add `time.sleep(1-2)` between calls and retry with backoff on 429/5xx. Nine districts x one call each is trivial.
- Working Python (requests + pandas), [RECALLED/UNVERIFIED], one call per district:
  ```python
  import io, requests, pandas as pd
  BASE = "https://power.larc.nasa.gov/api/temporal/daily/point"
  PARAMS = "PRECTOTCORR,T2M,T2M_MAX,T2M_MIN,RH2M,ALLSKY_SFC_SW_DWN"
  def power_daily(lat, lon, start="19970101", end="20250331"):
      r = requests.get(BASE, params=dict(parameters=PARAMS, community="AG",
              latitude=lat, longitude=lon, start=start, end=end, format="CSV"), timeout=180)
      r.raise_for_status()
      lines = r.text.splitlines()
      k = next(i for i, l in enumerate(lines) if "-END HEADER-" in l)
      df = pd.read_csv(io.StringIO("\n".join(lines[k+1:])))
      df["date"] = pd.to_datetime(dict(year=df.YEAR, month=df.MO, day=df.DY))
      return df.replace(-999, float("nan")).set_index("date").drop(columns=["YEAR","MO","DY"])
  ```
  Note `end` goes to 31 March 2025 so that rabi 2024 (Nov 2024-Mar 2025) is complete.

### Gaps
- Official page text for POWER (data period start, spatial resolution statement, rate limits, current licence/citation wording, whether parameter availability changed in 2025-26) could not be read: power.larc.nasa.gov did not resolve from the research environment.
- CSV column names and header format were not seen in a returned result.

---

## Q2. Registration, rate limits, Python packages and per-source recipes

### Takeaway
Only ERA5-Land (free Copernicus CDS account + token + licence acceptance) and, if used, Google Earth Engine (for server-side CHIRPS clipping) need registration. NASA POWER, CHIRPS file downloads, IMD via imdlib and TerraClimate THREDDS/files need none. Packages: requests, pandas, numpy, xarray, netCDF4, scipy, geopandas, cdsapi (>=0.7.2, newer recommended), imdlib.

### Cited Findings
**NASA POWER** — see Q1 (no key mentioned in any returned result; 20-parameter cap confirmed).

**CHIRPS v3**
- CHIRPS v3 has two daily products: "rnl" (pentadal totals partitioned using ERA5 daily precipitation) and "sat" (uses NASA IMERG Late V07). — [UCSB CHC CHIRPS pages via search](https://chc.ucsb.edu/data/chirps), [GEE catalog CHIRPS V3 DAILY RNL](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHC_CHIRPS_V3_DAILY_RNL)
- Coverage 60N-60S, all longitudes, 1981 to near present, 0.05 deg. — [CHC CHIRPS page](https://chc.ucsb.edu/data/chirps), [UCAR Climate Data Guide CHIRPS v3](https://climatedataguide.ucar.edu/climate-data/chirps-climate-hazards-infrared-precipitation-station-data-version-3)
- The README is at `data.chc.ucsb.edu/products/CHIRPS/v3.0/README-CHIRPSv3.0.txt`; CHC says "Please see https://data.chc.ucsb.edu/ for data download methods". — [CHC CHIRPS page (search snippet)](https://chc.ucsb.edu/data/chirps)
- Earth Engine collection IDs: `UCSB-CHC/CHIRPS/V3/DAILY_RNL` and `UCSB-CHC/CHIRPS/V3/DAILY_SAT`; the SAT listing showed availability 1981-01-01 to 2026-07-31 in the snapshot seen. — [GEE CHIRPS V3 DAILY SAT](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHC_CHIRPS_V3_DAILY_SAT)
- Production of CHIRPS v2 ends after December 2026; the Early Warning Explorer (EWX) allows subsetting, time series and downloads. — [CHC CHIRPS3 announcement](https://chc.ucsb.edu/node/534), [USGS FEWS NET CHIRPS 3.0](https://earlywarning.usgs.gov/fews/product/175)
- CHC warns that using daily CHIRPS in place of daily gauge observations is a common mistake because station values are blended in. — [CHC CHIRPS page](https://chc.ucsb.edu/data/chirps)

**ERA5-Land (CDS)**
- Dataset id `reanalysis-era5-land-monthly-means`; a post-processed subset of ERA5-Land with monthly means pre-calculated; native ~9 km grid, CDS copy regridded to a regular 0.1 x 0.1 deg lat-lon grid. — [CDS dataset page](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means), [GEE ERA5-Land monthly](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY)
- Two monthly forms: "monthly averaged by hour of day" (stream=mnth) and "monthly averaged" (monthly means of daily means, stream=moda). — [GEE ERA5-Land monthly](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY)
- In the CDS monthly product flow (accumulated) variables are averaged, unlike Earth Engine's monthly bands which are `_sum`; check units before comparing. Monthly updates ~5 days after month end. Attribution: "Copernicus Climate Change Service Information". The older GEE `ECMWF/ERA5_LAND/MONTHLY` collection is marked deprecated; `..._MONTHLY_AGGR` exists. — [GEE ERA5-Land monthly (deprecated)](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY), [GEE MONTHLY_AGGR](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR)
- CDS API setup: `pip install cdsapi`; `~/.cdsapirc` contains `url: https://cds.climate.copernicus.eu/api` and `key: <PERSONAL_ACCESS_TOKEN>` (token-only, no deprecated `UID:` prefix); CDS how-to recommends `cdsapi>=0.7.2`, another ECMWF page recommends `>=0.7.7`; you must accept each dataset's Terms and Conditions; 404 errors usually mean a wrong URL. cdsapi 0.7.5 exists on PyPI. — [CDS how-to-api](https://cds.climate.copernicus.eu/how-to-api), [cdsapi on PyPI](https://pypi.org/project/cdsapi/), [cdsapi 0.7.5](https://pypi.org/project/cdsapi/0.7.5/)

**IMD gridded via imdlib**
- Install by `pip install imdlib` or `conda install conda-forge::imdlib`; the tool retrieves IMD gridded rainfall and temperature, plus climate/drought/extreme-temperature indices. — [imdlib on PyPI](https://pypi.org/project/imdlib/), [imdlib on conda-forge](https://anaconda.org/conda-forge/imdlib)
- Version evidence conflicts: the PyPI snapshot seen showed 0.1.20 while conda-forge showed 0.3.1; PyPI release pages for 0.1.15, 0.1.16, 0.1.18 also exist. The current version could not be established. — [imdlib on PyPI](https://pypi.org/project/imdlib/0.1.18), [conda-forge](https://anaconda.org/conda-forge/imdlib)
- Newer docs describe `imd.load()` as the main entry point that downloads, caches locally and returns an IMD object, with cache helpers `imd.cache.info()`, `imd.cache.clear()`, `imd.cache.set_dir()`; archive starts 1901 (rain) and 1951 (temperature); an error is raised if a requested year is not yet published. Older docs/examples use a `file_dir` argument, which may differ from the current API. Rainfall is 0.25 deg; the summary states temperature "on a 0.5 deg grid (archive: 1.0 deg)", which is ambiguous and should be checked in the docs. — [imdlib docs: Usage](https://imdlib.readthedocs.io/en/latest/Usage.html), [imdlib docs: Description](https://imdlib.readthedocs.io/en/latest/Description.html), [older docs](https://saswatanandi.github.io/softwares/imdlib)
- A separate lighter tool `imddata` downloads IMD rainfall/Tmin/Tmax as netCDF from the command line, e.g. `imddata --name tmax --syear 2020 --eyear 2022`. — [imddata on PyPI](https://pypi.org/project/imddata/)

**TerraClimate**
- Global monthly, 1/24 deg (~4 km); original paper covers 1958-2015 (Abatzoglou et al., Scientific Data 2018, DOI 10.1038/sdata.2017.191); an Earth Engine listing gave 1958-01-01 to 2024-12-01 in the snapshot seen. — [Scientific Data paper](https://link.springer.com/article/10.1038/sdata.2017.191), [GEE TerraClimate](https://developers.google.cn/earth-engine/datasets/catalog/IDAHO_EPSCOR_TERRACLIMATE?hl=en)
- Hosted by the Northwest Knowledge Network (University of Idaho), linked from `http://www.climatologylab.org/terraclimate.html`; aggregated THREDDS catalog at `tds-proxy.nkn.uidaho.edu/thredds/terraclimate_aggregated.html` lists per-variable aggregated monthly products 1958-current (precipitation, Tmax/Tmin, VPD, soil moisture, PDSI etc.); older guides point to `thredds.northwestknowledge.net:8080`, which may be outdated. A point-extraction tool exists in the Climate Toolbox. Also on GEE (`IDAHO_EPSCOR/TERRACLIMATE`) and an S3 mirror at the World Bank DEC bucket per one guide. — [UCAR Climate Data Guide TerraClimate](https://climatedataguide.ucar.edu/climate-data/terraclimate-global-high-resolution-gridded-temperature-precipitation-and-other-water), [NKN THREDDS aggregated](https://tds-proxy.nkn.uidaho.edu/thredds/terraclimate_aggregated.html), [GOST climate guide](https://bennyistanto.github.io/gost-climate/data/terraclimate.html)
- Microsoft FarmVibes.AI documents a TerraClimate download workflow. — [FarmVibes download_terraclimate](https://microsoft.github.io/farmvibes-ai/docfiles/markdown/workflow_yaml/data_ingestion/weather/download_terraclimate.html)

### Inferences (recipes; all [RECALLED/UNVERIFIED], not executed)
- **CHIRPS v3 without registration**: browse `https://data.chc.ucsb.edu/products/CHIRPS/v3.0/` (confirmed host/README location) and its subfolders for `daily` (rnl/sat) and `monthly` NetCDF/GeoTIFF; exact subfolder names and file-naming patterns were NOT confirmed. The long-standing v2 pattern, recalled: `https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/tifs/p05/<YYYY>/chirps-v2.0.<YYYY>.<MM>.<DD>.tif.gz` and `.../global_monthly/netcdf/chirps-v2.0.monthly.nc`. Daily global files are one per day (~10,000 files for 1997-2024), so a monthly NetCDF or Earth Engine is easier.
- **CHIRPS v3 via Earth Engine** (needs a Google account and a registered Cloud project; free for noncommercial use per recall): `pip install earthengine-api`; `ee.Authenticate(); ee.Initialize(project="<your-project>")`; `ee.ImageCollection("UCSB-CHC/CHIRPS/V3/DAILY_SAT").filterDate("1997-01-01","2025-04-01").select("precipitation")` (band name `precipitation` recalled from v2 - verify) then `reduceRegions` over a FeatureCollection of the 9 dissolved district polygons with `ee.Reducer.mean()`; export to Drive/CSV. This gives true district means rather than a centroid pixel.
- **ERA5-Land monthly** (Python, requires `.cdsapirc`; parameter names `data_format`/`download_format` are from the post-2024 CDS API as recalled):
  ```python
  import cdsapi
  c = cdsapi.Client()
  c.retrieve("reanalysis-era5-land-monthly-means", {
      "product_type": "monthly_averaged_reanalysis",
      "variable": ["2m_temperature", "total_precipitation", "volume_of_soil_water_layer_1"],
      "year": [str(y) for y in range(1997, 2026)],
      "month": [f"{m:02d}" for m in range(1, 13)],
      "time": "00:00",
      "area": [26.0, 92.8, 23.5, 95.0],   # N, W, S, E, generous bbox around Manipur - derive from boundary
      "data_format": "netcdf", "download_format": "unarchived"}, "era5land_monthly_manipur.nc")
  ```
  Other recalled variable names: `2m_dewpoint_temperature`, `skin_temperature`, `volume_of_soil_water_layer_2`. Monthly-mean `total_precipitation` is in metres (mean daily accumulation), so multiply by 1000 x days-in-month for mm. Monthly means do NOT give Tmax/Tmin or rainy days; for those use the hourly `reanalysis-era5-land` (large, queue-limited by CDS cost limits) or the ERA5-Land daily-statistics dataset (id recalled as `derived-era5-land-daily-statistics`, with `daily_maximum`/`daily_minimum`; unverified) or Earth Engine `ECMWF/ERA5_LAND/DAILY_AGGR` (bands `temperature_2m_max`, `temperature_2m_min`, `total_precipitation_sum`; recalled). A monthly file for a Manipur bbox is a few MB. CDS rate: requests are queued; no numeric limit verified.
- **IMD via imdlib** (API differs across versions; confirm with `help(imd)` after install). Older recalled API:
  ```python
  import imdlib as imd
  rain = imd.get_data("rain", 1997, 2024, fn_format="yearwise", file_dir="imd_data")
  tmax = imd.get_data("tmax", 1997, 2024, fn_format="yearwise", file_dir="imd_data")
  tmin = imd.get_data("tmin", 1997, 2024, fn_format="yearwise", file_dir="imd_data")
  ds = rain.get_xarray()            # dims time, lat, lon
  ```
  Per the newer docs the equivalent is `imd.load(...)` with a cache; verify names. Recalled raw-grid facts: rainfall 0.25 deg, 135 lat x 129 lon (6.5-38.5N, 66.5-100.0E), float32, no-data -999; so ~25 MB per year of daily rainfall (computed: 135x129x4x365), ~0.7 GB for 28 years. Tmax/Tmin legacy grid 1 deg (31x31, 7.5-37.5N, 67.5-97.5E). Recalled citations: Pai et al. 2014 (Mausam 65:1, rainfall) and Srivastava et al. 2009 (Mausam 60:... temperature, 1 deg); confirm before citing. Recalled IMD Pune portal: `https://www.imdpune.gov.in/` (gridded data page under Climate Research/ "Data Supply Portal" `dsp.imdpune.gov.in`); URL not verified. No registration for imdlib downloads as recalled.
- **TerraClimate**: variables (recalled): `ppt` (mm), `tmax`, `tmin` (deg C), `soil` (mm soil moisture), `pdsi`, `pet`, `aet`, `def`, `q`, `srad`, `swe`, `vap`, `vpd`, `ws`. No daily data, so no rainy days / dry spells. Recalled direct-file pattern `https://climate.northwestknowledge.net/TERRACLIMATE-DATA/TerraClimate_<var>_<YYYY>.nc` (global per year per variable; hundreds of MB; size unverified) - avoid; instead use OPeNDAP/NetcdfSubset from the aggregated THREDDS catalog confirmed above (open the catalog page in a browser, copy the OPeNDAP URL for `ppt`, then `xr.open_dataset(url).sel(lat=slice(26,23.5), lon=slice(92.8,95.0), time=slice("1997","2025"))` - note TerraClimate lat is descending, so slice order may need to be `slice(26,23.5)`; verify). Free, no registration. Licence: recalled as open/public-domain-style; verify on the Climatology Lab page. Cite Abatzoglou et al. 2018 (confirmed above).
- Package list (PyPI names; versions NOT verified except cdsapi): `requests`, `pandas`, `numpy`, `xarray`, `netCDF4`, `scipy`, `geopandas`, `rasterstats` or `regionmask`, `imdlib`, `cdsapi>=0.7.7`, optionally `earthengine-api`, `climate-indices` (SPI/SPEI; recalled name). Pin versions on the user's machine via `pip freeze` after a successful run.

### Gaps
- No returned source gave numeric rate limits for POWER, CDS, CHC or NKN.
- Exact CHIRPS v3 directory/file naming, file sizes, and the GEE band name for v3 not confirmed.
- imdlib current API (get_data vs load), latest version, and whether the temperature grid is 1 deg or 0.5 deg were not resolved.
- TerraClimate licence statement, current end date (post-2024) and current OPeNDAP URL not confirmed.
- File sizes: none confirmed except computed IMD rainfall estimate (derived from recalled grid dimensions).

---

## Q3. Documented accuracy problems for North-East India / mountainous Manipur

### Takeaway
No source evaluates these products specifically for Manipur. Regional evidence says IMD 0.25 deg rainfall is the recommended reference for trend/variability in the Eastern Himalaya but is biased at high elevation; ERA5-family products perform well for storm tracking; CHIRPS results are inconsistent across studies; all coarse products (POWER ~0.5 deg, IMD 1 deg temperature, ERA5-Land 0.1 deg, TerraClimate 4 km) smooth valley-vs-hill contrasts, and station density in the hills is low.

### Cited Findings
- Eastern Himalaya ground validation of eleven gridded precipitation products: ERA5, ERA5-Land, AgERA5, TRMM-3B42RT V7 and IMD-0.25 deg showed the lowest bias in tracking large storms; IMD-0.25 deg is recommended for trend and variability analysis but needs bias correction for negative biases at high elevations (and positive biases in trans-Himalayan regions). — [Univ. Birmingham record](https://research.birmingham.ac.uk/en/publications/measuring-precipitation-in-eastern-himalaya-ground-validation-of-/)
- A 2024 study building a 5 km daily gridded rainfall product for the northeastern states (using IMDAA) found CHIRPS and APHRODITE closer to IMDAA than IMD, Princeton were. — [Springer 10.1007/s00704-024-05191-3 (as listed in search)](https://link.springer.com/article/10.1007/s00704-024-05191-3); the exact paper-to-claim mapping was not individually confirmed.
- IMD gridded data has high uncertainty over Himalayan high mountain terrain because of low station density; in that study APHRODITE, MSWEP, CHIRPS (descending) were the most suitable products across India. A 2022 India-wide climate-zone study conversely found TerraClimate and ERA5 most accurate in humid subtropical and montane regions respectively and CHIRPS least suitable in all zones. These conflict. — search results page listing [repository.ias.ac.in/141231](https://repository.ias.ac.in/141231), [Springer s00703-024-01008-0](https://link.springer.com/10.1007/s00703-024-01008-0) (per-claim URL attribution within the search summary was not explicit)
- A Meghalaya Plateau study found GPM DPR V06A significantly underestimated rainfall at stations. — [search result list](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589684) (attribution not individually confirmed)
- CORDEX-CORE regional models over NE India vs IMD and ERA5 (1979-2005) gave mixed biases: roughly +7-13% vs IMD but -14-18% vs ERA5 for one suite; i.e. IMD and ERA5 themselves differ by tens of percent in NE India monsoon rainfall. — [repository.ias.ac.in/141231](https://repository.ias.ac.in/141231) (repository record; verify against journal version)
- CHC itself cautions that daily CHIRPS is not a substitute for gauge observations. — [CHC CHIRPS page](https://chc.ucsb.edu/data/chirps)
- Manipur context: a Thoubal watershed study (1981-2020, daily gridded data) reported rainfall decline of ~10.3 mm/yr with high variability and significant warming in Tmax/Tmin/mean (~0.01-0.035 C/yr). — [Springer 10.1007/s40808-023-01799-y](https://link.springer.com/article/10.1007/s40808-023-01799-y)
- The Manipur Climate Change portal gives a district-wise annual rainfall table for 2013-2022 (e.g. Imphal East about 766-1,426 mm; Imphal West about 697-1,570 mm) but does not state its data source; it could serve as a rough sanity check, not a validation. — [ccmanipur.mn.gov.in](https://ccmanipur.mn.gov.in/en/)
- IMD Imphal (station id 42623 in IMD's city weather pages) publishes local reports/forecasts, usable as a single-point sanity check for the valley. — [IMD city weather Imphal](https://city.imd.gov.in/citywx/citywxnew.php?id=42623)
- No published study doing a valley-vs-hill comparison of IMD gridded data for Manipur was found in the search. — [search for Manipur trends (no direct hit)](https://dspace.nehu.ac.in/server/api/core/bitstreams/ea6898d7-8ab2-4c2e-9287-e95a54da42b5/content)

### Inferences
- Because Manipur is only a few degrees wide, 1 deg IMD temperature grids and ~0.5 deg POWER cells will assign the same value to several districts; the temperature covariates will not discriminate valley (Imphal East/West, Thoubal, Bishnupur) from hill districts. Use ERA5-Land/TerraClimate temperature, ideally with an elevation (lapse-rate) correction using a DEM, and treat district temperature differences from coarse sources as unreliable.
- Recommend using at least two rainfall sources (IMD 0.25 deg + CHIRPS v3 or ERA5-Land) and reporting source-disagreement as a sensitivity check; pre-2000 homogeneity in satellite-assisted products (CHIRPS, POWER precipitation) is a potential break in a 1997-2024 panel (reasoning only; not confirmed by a returned source).
- Valley vs hills elevation contrast (valley ~800 m, hills higher) is [RECALLED/UNVERIFIED]; verify from a DEM (SRTM) when computing zonal means.
- Rainy-day thresholds: use >=1 mm (common) and also report >=2.5 mm (IMD rainy-day convention, recalled/unverified); daily reanalysis/satellite products over-produce light-drizzle days, so counts are product-dependent.

### Gaps
- No Manipur-specific validation of POWER, CHIRPS v3, ERA5-Land or TerraClimate found.
- CHIRPS v3 (as opposed to v2) validation over NE India not found; evidence above is mostly v2-era.
- Attribution of several search-summary claims to specific papers is imprecise (flagged above).

---

## Q4. Recommended minimal pipeline (laptop, few lines of Python) and district coordinates

### Takeaway
Run NASA POWER first (keyless, daily, one call per district, all variables) to get a working CSV of kharif/rabi features, then add IMD 0.25 deg (imdlib) rainfall as the regional benchmark and CHIRPS v3 as a second rainfall source, and TerraClimate (PDSI/soil/PET) for a drought index. District coordinates must be derived from boundary polygons; no returned source states centroids for the nine districts.

### Cited Findings
- No returned search result states centroid coordinates for Bishnupur, Chandel, Churachandpur, Imphal East, Imphal West, Senapati, Tamenglong, Thoubal or Ukhrul; none are given here. — (absence in searches; see [Manipur portal](https://ccmanipur.mn.gov.in/en/) which lists district rainfall but not coordinates in the snippet seen)

### Inferences
- **Deriving the nine-district geometry** [RECALLED/UNVERIFIED mapping]: Manipur was split into 16 districts in December 2016. To reproduce the nine older districts, take a current boundary file (e.g. from GADM, geoBoundaries, DataMeet/Survey of India based shapefiles, or LGD/Census 2011 boundaries - Census 2011 already has the nine) and dissolve new districts into their parents as recalled: Kakching -> Thoubal; Jiribam -> Imphal East; Kangpokpi -> Senapati; Kamjong -> Ukhrul; Noney -> Tamenglong; Pherzawl -> Churachandpur; Tengnoupal -> Chandel. Verify against the official notification before use. The simplest path is Census-2011 nine-district polygons.
- Centroids: `gdf = gdf.to_crs(32646)` (UTM 46N, recalled valid for Manipur), `gdf.geometry.centroid.to_crs(4326)` for lon/lat; use `representative_point()` if the centroid falls outside an irregular polygon. Better than a single point: area-weighted district means over gridded products (Earth Engine `reduceRegions`, or `rasterstats.zonal_stats`/`regionmask` on xarray), because one POWER cell per centroid ignores intra-district gradients.
- **Season definitions**: kharif = Jun-Oct of year Y; rabi "year Y" = Nov Y to Mar Y+1 (so download through 31 March 2025 for rabi 2024). Month->(season,year): months 6-10 kharif Y; 11-12 rabi Y; 1-3 rabi Y-1.
- **Order of sources and why**: (1) NASA POWER: no registration, daily T2M_MAX/T2M_MIN/RH/solar/rain in one call, covers 1997-2024; coarse. (2) IMD 0.25 deg rain via imdlib: regional reference (recommended for trend/variability in an Eastern-Himalaya validation, with high-elevation bias caveat). (3) CHIRPS v3 (0.05 deg) via data.chc.ucsb.edu or Earth Engine as an independent daily rainfall estimate. (4) TerraClimate (monthly PDSI, soil, PET; 4 km) for a drought index and finer temperature. (5) ERA5-Land only if soil moisture/temperature at 0.1 deg is needed (needs account and queueing).
- **Feature code** [RECALLED/UNVERIFIED; plain pandas/scipy, written but not executed]; `df` is the POWER output for one district with columns PRECTOTCORR, T2M_MAX, T2M_MIN:
  ```python
  import numpy as np, pandas as pd
  from scipy import stats
  def season_tag(d):
      m, y = d.month, d.year
      if 6 <= m <= 10: return "kharif", y
      if m >= 11:      return "rabi", y
      if m <= 3:       return "rabi", y - 1
      return None, None
  def longest_dry(x, thr=1.0):
      best = run = 0
      for v in x:
          run = run + 1 if v < thr else 0
          best = max(best, run)
      return best
  def seasonal_features(df, rain="PRECTOTCORR"):
      t = df.index.to_series().map(season_tag)
      df = df.assign(season=[a for a, _ in t], syear=[b for _, b in t]).dropna(subset=["season"])
      g = df.groupby(["syear", "season"])
      out = pd.DataFrame({
          "rain_total_mm": g[rain].sum(min_count=1),
          "rainy_days_ge1mm": g[rain].apply(lambda s: (s >= 1).sum()),
          "rainy_days_ge2_5mm": g[rain].apply(lambda s: (s >= 2.5).sum()),
          "max_dry_spell_days": g[rain].apply(longest_dry),
          "tmax_mean": g["T2M_MAX"].mean(), "tmin_mean": g["T2M_MIN"].mean(),
          "n_days": g[rain].count()})
      # seasonal SPI-like index: gamma fit of seasonal totals per season (28 values; treat as indicative only)
      def spi(s):
          s = s.dropna(); pos = s[s > 0]
          a, loc, sc = stats.gamma.fit(pos, floc=0)
          return pd.Series(stats.norm.ppf(stats.gamma.cdf(s.clip(lower=1e-6), a, loc=0, scale=sc)), index=s.index)
      out["spi_season"] = out.groupby(level="season")["rain_total_mm"].transform(spi)
      return out.reset_index()
  ```
  Then loop over the 9 districts, concatenate with a `district` column, and write `weather_district_season.csv`. Drop seasons with `n_days` below the expected count (kharif 153, rabi 151 or 152) before joining to yields. Join key: district name (older 9-district spelling) + crop year + season. Note POWER with 9 centroids may return identical values for adjacent districts (same MERRA-2 cell); check `df.duplicated`.
- Better drought indices: SPI-3/SPI-6 from monthly TerraClimate/CHIRPS (PyPI `climate-indices`, recalled), SPEI (needs PET, available as TerraClimate `pet`), or TerraClimate `pdsi`/`soil` seasonal means (monthly only).
- Citations to include in the paper: POWER project acknowledgement (nasapower README confirms the request); Funk et al./CHC for CHIRPS v3 (reference not confirmed here); Copernicus Climate Change Service Information for ERA5-Land (confirmed wording); Abatzoglou et al. 2018 (DOI 10.1038/sdata.2017.191) for TerraClimate; IMD papers for gridded rain/temperature (Pai et al. 2014; Srivastava et al. 2009 - recalled, verify).
- User-run steps: (1) `pip install requests pandas numpy scipy xarray netCDF4 geopandas imdlib "cdsapi>=0.7.7"`; (2) get/dissolve boundaries; (3) run POWER loop (about nine calls); (4) run imdlib download (about 0.7 GB for rain, estimate); (5) optional CHIRPS/ERA5-Land/TerraClimate subsets; (6) upload the resulting `weather_district_season.csv` plus raw per-source files.

### Gaps
- Centroid coordinates: no source stated them; must be computed from boundary polygons the user supplies (no boundary file was fetched).
- District-merging map (16 -> 9) is recalled and needs verification against an official notification.
- None of the code was run (network blocked); expect small adjustments (column names, imdlib API, CDS parameter names).
- CHIRPS v3 reference citation and licence wording not retrieved.
