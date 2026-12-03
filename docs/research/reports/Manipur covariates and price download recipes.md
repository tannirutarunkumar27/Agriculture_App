# Seven downloads turn Manipur yields into rankings

**Beyond the nine-district area-production-yield panel, the project needs seven additions: a boundary file with the 2016 crosswalk, a DEM, static soil layers, seasonal weather, a price series, MSP, and a cost proxy. All of them are free, and none requires a paid subscription.** The ones that decide whether the dataset supports a defensible *economic* ranking are the price and cost layers, because the notes could not confirm any Manipur-specific cost-of-cultivation series, and Manipur mandi coverage looks thin. The recommended order is boundaries and crosswalk first (everything joins to them), then NASA POWER (keyless, one call per district), then DEM and SoilGrids, then MSP, Farm Harvest Prices and the WPI input index, then a CEDA/Agmarknet coverage audit, then second weather sources (IMD, CHIRPS v3, TerraClimate, ERA5-Land), and last the Soil Health Card and UPAg exports. The RTI for cost data should go out on day one because it has a 30-day clock (recalled, unverified). Every recipe below is a download-and-aggregate script of 20-50 lines, and each writes one small CSV with fixed column names (see the file-format section). **Evidence caveat that governs everything:** all three source notes were produced when nearly every primary host (power.larc.nasa.gov, data.chc.ucsb.edu, cds.climate.copernicus.eu, desagri.gov.in, data.gov.in, agmarknet.ceda.ashoka.edu.in, files.isric.org) was unreachable, so "confirmed" means "stated in a search-result snippet", and **no script below has been executed**. My own attempt to open two of those hosts in this session also failed to resolve, so nothing was upgraded. Expect small fixes (column names, API argument names) on first run.

## What "confirmed" means here, and what the scripts rest on

The notes use three grades, and this report keeps them. **[C]** means a search-result snippet stated it and gave a URL; no page was read in full. **[R]** means recalled from model memory with no source seen. **[X]** means a third-party or secondary source. Code blocks are always [R] in the sense that they have not been run, even when the endpoint they call is [C]. The earlier report on open research inputs applied the same standard, and its rule carries over: where the new notes and the older ones disagree, the new notes win, and the disagreements are listed in the contradictions section.

The strongest confirmed facts are structural rather than numeric. The NASA POWER daily point endpoint is `/api/temporal/daily/point`, dates are `YYYYMMDD`, and one request may carry at most 20 parameters ([NASA POWER daily API docs](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)). CHIRPS v3 has two daily products, "rnl" and "sat", at 0.05 degrees from 1981 ([CHC CHIRPS](https://chc.ucsb.edu/data/chirps), [GEE CHIRPS V3 DAILY RNL](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHC_CHIRPS_V3_DAILY_RNL)). The Copernicus DEM sits in an anonymous S3 bucket with a fixed tile-name template ([AWS registry](https://registry.opendata.aws/copernicus-dem/)). SoilGrids is reachable by WCS and by WebDAV VRT files under `files.isric.org/soilgrids/latest/data/` ([SoilGrids WebDAV docs](https://docs.isric.org/globaldata/soilgrids/WebDav.html)). The 2016 reorganisation created seven districts from seven parents ([Business Standard](https://www.business-standard.com/article/news-ians/manipur-creates-seven-new-districts-116120900523_1.html)). The weakest area is everything operational: the CEDA click-path, the data.gov.in resource id, UPAg export controls, and every column header of every file were not seen. Those are the first things to record when running the downloads, which is why the file-format section specifies the *target* schema and tells you to map whatever headers arrive onto it.

## Recommended order, with time cost and what each step unblocks

| Step | Dataset | Account needed | Output file | Why in this position |
|---|---|---|---|---|
| 0 | Check the panel's district labels, year and season labels | none | notes only | Decides whether the crosswalk is needed at all and how years map to seasons |
| 1 | Boundaries (9 legacy districts), crosswalk, LGD codes | none | `manipur_districts_legacy9.gpkg` | Every zonal statistic joins to it |
| 2 | NASA POWER daily weather at 9 centroids | none | `weather_district_season.csv` (source=power) | One call per district; first usable covariate set in under an hour |
| 3 | Copernicus GLO-30 DEM and SoilGrids windows | none (anonymous S3 / WebDAV) | `district_static_covariates.csv` | Gives elevation, valley/hill structure, pH, SOC, texture |
| 4 | MSP table, DES Farm Harvest Prices, OEA WPI | none | `msp_national.csv`, `fhp_manipur.csv`, `wpi_input_index.csv` | Backbone of the price and cost-index terms; PDF extraction is the slow part |
| 5 | CEDA Agmarknet for Manipur | none for download (non-commercial terms) | `mandi_price_monthly.csv` | A coverage audit decides which crops can carry a price-risk term |
| 6 | IMD rainfall (imdlib), CHIRPS v3, TerraClimate, ERA5-Land | ERA5-Land needs a free CDS account | extra `source` rows in the weather file | Second and third rainfall sources for a sensitivity check |
| 7 | Soil Health Card nutrient data | none | `shc_manipur_district.csv` | Only measured N/P/K; Manipur completeness unknown, so test late |
| 8 | UPAg price exports, data.gov.in daily snapshot | free data.gov.in key | `upag_*.csv`, `manipur_mandi_YYYYMMDD.csv` | Top-up for 2024-26 and format check against the crop-wise file |
| 9 | Cost proxy and RTI | none | `cost_proxy.csv` | Send the RTI on day one; build the proxy table while waiting |

Step 0 is cheap and consequential. The user's panel is described as nine legacy districts for 1997-2023, but the public APY listings the notes found cover 1997-2021 across 712 or 740 districts ([India Data Portal APY listing](https://ckandev.indiadataportal.com/dataset/area-production-yield-apy)), and FEWS NET warns that current district names are applied retroactively to districts that later split ([FEWS NET](https://devhelp.fews.net/fde/v1/india-data-book)). So before building anything, list the distinct district names in the panel for 2017 onward. If you see only the nine legacy names, DES has already folded the new districts into their parents and no yield re-aggregation is needed. If you see sixteen, the crosswalk must be applied to the yield rows, using area-weighted yield, which means recomputing as total production divided by total area rather than averaging yields (an inference, not a sourced step). Also record how the panel labels a crop year (a start year such as 2019, or a string such as "2019-20") and how it names seasons, because the weather aggregation in step 2 must use the same keys. The notes do not say, and this is the likeliest silent join failure.

## Boundaries, the nine-to-sixteen crosswalk and elevation

### The crosswalk

The gazette of 9 December 2016 raised Manipur from nine to sixteen districts. The parent of each new district is Tengnoupal from Chandel, Kakching from Thoubal, Kamjong from Ukhrul, Pherzawl from Churachandpur, Jiribam from Imphal East, Kangpokpi (Sadar Hills) from Senapati, and Noney from Tamenglong ([Business Standard IANS](https://www.business-standard.com/article/news-ians/manipur-creates-seven-new-districts-116120900523_1.html), [Business Standard PTI](https://www.business-standard.com/article/pti-stories/manipur-cabinet-decides-formation-of-7-new-districts-116120900339_1.html), [Morung Express](https://morungexpress.com/manipur-government-creates-7-new-districts-0), [Wikipedia list](https://en.wikipedia.org/wiki/List_of_districts_of_Manipur)). Bishnupur and Imphal West parented no new district, which follows from the list. The Jiribam-from-Imphal-East pairing was confirmed only through summarised news and one search pass did not restate it, so check it against the gazette or the Wikipedia table before publishing. The United Naga Council disputed the creation of Kangpokpi and Jiribam ([IDSA](https://idsa.in/publisher/comments/the-creation-of-new-districts-in-manipur-administrative-necessity-versus-naga-territorial-aspirations)), which matters only for how boundary files draw them. The notes also warn that parent districts may have shifted slightly beyond the carve-outs, so dissolving the sixteen into nine is approximate. A pre-2016 layer such as Census 2011 avoids that approximation.

### Which polygon file

No open polygon file was confirmed to carry LGD district codes. The two best options are the DataMeet Census 2011 district layer (repository `datameet/maps`, folder `Districts`, which should hold nine Manipur features because it predates 2016) and geoBoundaries IND ADM2 filtered to Manipur ([DataMeet Districts](https://projects.datameet.org/maps/districts/), [geoBoundaries API docs](https://wmgeolab.github.io/gbWeb/api.html)). DataMeet's own users questioned whether its 2011 code fields hold 2001 or 2011 codes ([DataMeet mailing list](https://groups.google.com/g/datameet/c/6NzhKiHezQM)), so join on a normalised district name and treat any numeric code as unverified. GADM 4.1 allows non-commercial academic use but not redistribution ([GADM licence](https://gadm.org/license.html)), so it is a poor choice for a repository. LGD codes come from the LGD download page (captcha, "All Districts of a State", Xls/Pdf/Html/ODT, CSV not confirmed) or from the India Data Portal "District LGD Codes" CSV ([LGD download](https://lgdirectory.gov.in/downloadDirectory.do), [India Data Portal LGD](https://ckandev.indiadataportal.com/dataset/lgd-codes/resource/19df978a-675e-4ff5-8015-d0e1de447319)). Manipur's own LGD district codes were not found in any result.

Minimal pipeline (run on the user's machine; [R], untested):

```python
# 01_boundaries.py  ->  manipur_districts_legacy9.gpkg
import re, requests, geopandas as gpd, pandas as pd
PARENT = {"jiribam":"Imphal East","kakching":"Thoubal","kamjong":"Ukhrul","pherzawl":"Churachandpur",
          "kangpokpi":"Senapati","noney":"Tamenglong","tengnoupal":"Chandel"}
ALIAS  = {"bishenpur":"Bishnupur","imphalwest":"Imphal West","imphaleast":"Imphal East"}  # extend after printing names
key = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("district",""))
def legacy(name):
    k = key(name)
    if k in PARENT: return PARENT[k]
    return ALIAS.get(k, name.strip().title())

meta = requests.get("https://www.geoboundaries.org/api/current/gbOpen/IND/ADM2/", timeout=60).json()
print(meta.keys())                                    # confirm the key below exists
g2 = gpd.read_file(meta["gjDownloadURL"])
m1 = requests.get("https://www.geoboundaries.org/api/current/gbOpen/IND/ADM1/", timeout=60).json()
a1 = gpd.read_file(m1["gjDownloadURL"])
mn = a1[a1.shapeName.str.contains("Manipur", case=False)].union_all()   # use .unary_union on older geopandas
g  = g2[g2.representative_point().within(mn)].copy()
print(len(g), sorted(g.shapeName))                    # 9 or 16? decides whether to dissolve
g["district"] = g.shapeName.map(legacy)
leg = g.dissolve(by="district", as_index=False)[["district", "geometry"]].to_crs(4326)
assert len(leg) == 9, sorted(leg.district)
proj = leg.to_crs(32646)                              # UTM 46N, [R] valid for Manipur
leg["area_km2"] = proj.area / 1e6
pt = proj.representative_point().to_crs(4326)         # always inside the polygon
leg["centroid_lon"], leg["centroid_lat"] = pt.x, pt.y
leg["valley_flag_name"] = leg.district.isin(["Imphal East","Imphal West","Bishnupur","Thoubal"]).astype(int)  # [R]
leg.to_file("manipur_districts_legacy9.gpkg", driver="GPKG")
```

If the DataMeet route is preferred, `git clone --depth 1 https://github.com/datameet/maps.git`, list `Districts/Census_2011`, open the shapefile, filter the state-name column to Manipur, and skip the dissolve (the exact file and field names are unverified). Then join LGD codes by `key(district)` against the India Data Portal CSV after printing its columns.

### Elevation

Use Copernicus GLO-30 rather than SRTM, because the AWS bucket needs no login whereas the Earthdata Login requirement for SRTM was not confirmed either way. Tiles are 1x1 degree Cloud-Optimized GeoTIFFs named `Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM`, where "10" means 30 m and the name gives the south-west corner ([AWS registry](https://registry.opendata.aws/copernicus-dem/), [Digital Earth Africa](https://docs.digitalearthafrica.org/en/latest/data_specs/COP_DEM_specs.html)). Manipur should need tiles N23-N25 by E092-E094, and the loop below tries every tile that its bounding box touches and skips any that return an error. Some country tiles are withheld from the public bucket and the notes did not check whether any Indian tile is, so a failed fetch means you should fall back to Earthdata SRTMGL1 ([Earthdata SRTMGL1](https://www.earthdata.nasa.gov/es/data/catalog/lpcloud-srtmgl1-003?page=8%2C0)).

```python
# 02_static_covariates.py  ->  district_static_covariates.csv   (needs GDAL CLI for the SoilGrids part)
import numpy as np, geopandas as gpd, rasterio, rasterio.mask, requests, subprocess
from rasterio.merge import merge
from rasterstats import zonal_stats
leg = gpd.read_file("manipur_districts_legacy9.gpkg")
b = leg.total_bounds
tiles = []
for lat in range(int(np.floor(b[1])), int(np.floor(b[3])) + 1):
    for lon in range(int(np.floor(b[0])), int(np.floor(b[2])) + 1):
        n = f"Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM"
        r = requests.get(f"https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/{n}/{n}.tif", timeout=300)
        if r.ok: open(f"{n}.tif", "wb").write(r.content); tiles.append(f"{n}.tif")
        else: print("missing tile", n, r.status_code)
srcs = [rasterio.open(t) for t in tiles]; arr, tr = merge(srcs)
meta = srcs[0].meta.copy(); meta.update(height=arr.shape[1], width=arr.shape[2], transform=tr)
with rasterio.open("dem_manipur.tif", "w", **meta) as d: d.write(arr)
nod = srcs[0].nodata; print("DEM nodata:", nod)             # unverified, so inspect
geoms = list(leg.geometry)
zs = zonal_stats(geoms, "dem_manipur.tif", stats=["mean","min","max","std"], nodata=nod)
for k, o in [("mean","elev_mean_m"),("min","elev_min_m"),("max","elev_max_m"),("std","elev_std_m")]:
    leg[o] = [z[k] for z in zs]
def share_below(geom, thr=1000):                          # threshold is a modelling choice, not a sourced fact
    with rasterio.open("dem_manipur.tif") as d:
        a, _ = rasterio.mask.mask(d, [geom], crop=True, filled=False)
    a = a[0].compressed() if hasattr(a[0], "compressed") else a[0].ravel()
    return float((a < thr).mean())
leg["share_below_1000m"] = [share_below(g_) for g_ in geoms]

# SoilGrids: read windows of the VRT over /vsicurl, never the 5 GB global maps
BASE = "/vsicurl/https://files.isric.org/soilgrids/latest/data"
DEPTHS = {"0-5cm": 5, "5-15cm": 10, "15-30cm": 15}
SCALE  = {"phh2o": 10, "soc": 10, "sand": 10, "clay": 10, "nitrogen": 100}   # stored integer -> pH, g/kg, %, g/kg
W, S, E, N = b[0]-0.05, b[1]-0.05, b[2]+0.05, b[3]+0.05
for v in SCALE:
    for d in DEPTHS:
        subprocess.run(["gdalwarp","-overwrite","-t_srs","EPSG:4326","-te",str(W),str(S),str(E),str(N),
                        "-tr","0.0025","0.0025","-r","bilinear","-co","COMPRESS=DEFLATE",
                        f"{BASE}/{v}/{v}_{d}_mean.vrt", f"{v}_{d}.tif"], check=True)
for v, sc in SCALE.items():
    acc = np.zeros(len(leg))
    for d, w in DEPTHS.items():
        with rasterio.open(f"{v}_{d}.tif") as r: nd = r.nodata
        zs = zonal_stats(geoms, f"{v}_{d}.tif", stats=["mean"], nodata=nd)
        acc += w * np.array([z["mean"] for z in zs], float)
    leg[f"{v}_0_30cm"] = acc / sum(DEPTHS.values()) / sc
cols = ["district","centroid_lat","centroid_lon","area_km2","elev_mean_m","elev_min_m","elev_max_m","elev_std_m",
        "share_below_1000m","valley_flag_name","phh2o_0_30cm","soc_0_30cm","sand_0_30cm","clay_0_30cm","nitrogen_0_30cm"]
leg[cols].to_csv("district_static_covariates.csv", index=False)
```

The valley indicator deserves care. The only classification available is recalled: four valley districts (Imphal East, Imphal West, Bishnupur, Thoubal) and five hill districts (Senapati, Tamenglong, Churachandpur, Chandel, Ukhrul), with the valley floor near 780-800 m and hills above 2,000 m. No retrieved source states it, so the script writes both the name-based flag and the DEM-derived `share_below_1000m`, and the project should prefer the latter as the model feature and use the former only as a label for reporting. The 1,000 m cut is arbitrary. Thoubal's own hills and Senapati's valley fringe will both look intermediate in the DEM statistics, which is information the binary flag throws away.

## Weather covariates: start with POWER, then add a second rainfall source

### Step 2: NASA POWER

NASA POWER is the right first source because it needs no key and returns daily rain, Tmax, Tmin, humidity and solar radiation for a point in one call ([NASA POWER daily API docs](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)). The R client's maintainers ask for published work to acknowledge the POWER project ([nasapower README](https://ftp.fau.de/cran/web/packages/nasapower/readme/README.html)). Recalled and unverified: the CSV has a free-text header ending in `-END HEADER-`, columns `YEAR,MO,DY,<parameters>`, and `-999` for missing values; the meteorology is MERRA-2 at about 0.5 by 0.625 degrees. A confirmed summary says POWER uses a 0.5-degree grid ([POWER docs](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)), so Manipur's nine districts share only a handful of cells. The script must therefore check for duplicated series across districts, and the temperature and rainfall it produces should be treated as regional rather than district-discriminating. The parameter set `PRECTOTCORR, T2M, T2M_MAX, T2M_MIN, RH2M, ALLSKY_SFC_SW_DWN` is assembled from examples seen with community AG or RE. Availability of the solar parameter under AG was not confirmed, so the script retries with RE.

The end date matters. The user's panel stops at 2023, and rabi "2023" runs from November 2023 to March 2024, so fetch through `20240331` (or `20250331` if the panel will be extended). Seasons are kharif June-October of year Y, and rabi November of Y to March of Y+1 (the notes' own convention, not a sourced standard). Check it against the crop-wise file's season definitions before use.

```python
# 03_power.py  ->  weather_district_season.csv   (source = "power")
import io, time, requests, numpy as np, pandas as pd, geopandas as gpd
from scipy import stats
BASE = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMS = "PRECTOTCORR,T2M,T2M_MAX,T2M_MIN,RH2M,ALLSKY_SFC_SW_DWN"
def power_daily(lat, lon, start="19970101", end="20240331"):
    for comm in ("AG", "RE"):
        r = requests.get(BASE, params=dict(parameters=PARAMS, community=comm, latitude=lat, longitude=lon,
                                           start=start, end=end, format="CSV"), timeout=180)
        if r.ok: break
    r.raise_for_status()
    lines = r.text.splitlines()
    k = next(i for i, l in enumerate(lines) if "-END HEADER-" in l)
    df = pd.read_csv(io.StringIO("\n".join(lines[k+1:])))
    df["date"] = pd.to_datetime(dict(year=df.YEAR, month=df.MO, day=df.DY))
    return df.replace(-999, np.nan).set_index("date").drop(columns=["YEAR","MO","DY"])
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
def features(df, rain="PRECTOTCORR", tmax="T2M_MAX", tmin="T2M_MIN"):
    t = [season_tag(d) for d in df.index]
    df = df.assign(season=[a for a, _ in t], year=[b for _, b in t]).dropna(subset=["season"])
    g = df.groupby(["year", "season"])
    out = pd.DataFrame({"rain_total_mm": g[rain].sum(min_count=1),
        "rainy_days_ge1mm": g[rain].apply(lambda s: (s >= 1).sum()),
        "rainy_days_ge2_5mm": g[rain].apply(lambda s: (s >= 2.5).sum()),
        "max_dry_spell_days": g[rain].apply(longest_dry),
        "tmax_mean": g[tmax].mean(), "tmin_mean": g[tmin].mean(), "n_days": g[rain].count()}).reset_index()
    def spi(s):
        s = s.dropna(); a, _, sc = stats.gamma.fit(s[s > 0], floc=0)
        return pd.Series(stats.norm.ppf(stats.gamma.cdf(s.clip(lower=1e-6), a, loc=0, scale=sc)), index=s.index)
    out["spi_season"] = out.groupby("season")["rain_total_mm"].transform(spi)   # 27-28 values: indicative only
    return out
leg = gpd.read_file("manipur_districts_legacy9.gpkg")
frames = []
for _, row in leg.iterrows():
    f = features(power_daily(row.centroid_lat, row.centroid_lon)); f["district"] = row.district; f["source"] = "power"
    frames.append(f); time.sleep(2)
w = pd.concat(frames)
full = {"kharif": 153, "rabi": 151}                       # rabi is 152 in leap-year spans, so allow a tolerance
w["complete_season"] = w.n_days >= w.season.map(full)
print("identical series across districts:", w.groupby(["year","season"]).rain_total_mm.nunique().eq(1).mean())
w.to_csv("weather_district_season.csv", index=False)
```

### Step 6: the second, third and fourth sources

The confirmed regional evidence argues against trusting any single source in the hills. A ground validation of eleven gridded products in the Eastern Himalaya found ERA5, ERA5-Land, AgERA5, TRMM-3B42RT and IMD 0.25 degrees had the lowest bias on large storms, and recommended IMD 0.25 degrees for trend and variability, with bias correction needed at high elevation ([Univ. Birmingham](https://research.birmingham.ac.uk/en/publications/measuring-precipitation-in-eastern-himalaya-ground-validation-of-/)). Other studies conflict: one found CHIRPS and APHRODITE closer to IMDAA than IMD was ([Springer 10.1007/s00704-024-05191-3](https://link.springer.com/article/10.1007/s00704-024-05191-3)), and an India-wide climate-zone comparison called CHIRPS least suitable everywhere while rating TerraClimate and ERA5 best in humid-subtropical and montane zones ([repository.ias.ac.in/141231](https://repository.ias.ac.in/141231)). CORDEX-CORE regional models showed +7-13% against IMD but -14-18% against ERA5 for one suite in the same region, so IMD and ERA5 themselves differ by tens of percent in north-east monsoon rainfall (same source). The practical rule is to carry IMD, CHIRPS v3 and at least one of ERA5-Land or TerraClimate side by side, store them as separate `source` rows, and report disagreement as a sensitivity check rather than picking a winner.

**IMD via imdlib** needs no registration. `pip install imdlib` gives access to 0.25-degree daily rainfall from 1901 and temperature from 1951 ([imdlib on PyPI](https://pypi.org/project/imdlib/), [imdlib docs](https://imdlib.readthedocs.io/en/latest/Usage.html)). The package API changed between versions: newer docs describe `imd.load()` with a local cache (`imd.cache.info()`, `imd.cache.set_dir()`), older examples use `imd.get_data(var, start, end, fn_format="yearwise", file_dir=...)`, and PyPI showed 0.1.20 while conda-forge showed 0.3.1, so run `help(imd)` after install. Recalled raw-grid facts: rainfall 135 by 129 cells, about 25 MB per year, so roughly 0.7 GB for 28 years. The temperature grid is described as 1 degree in some sources and 0.5 degree in one summary; resolve this in the docs, because a 1-degree grid cannot separate valley from hills.

```python
# 04_gridded_rain.py  (IMD, then zonal means; same pattern for CHIRPS/ERA5-Land NetCDFs)
import imdlib as imd, numpy as np, pandas as pd, geopandas as gpd, regionmask
leg = gpd.read_file("manipur_districts_legacy9.gpkg")
rain = imd.get_data("rain", 1997, 2023, fn_format="yearwise", file_dir="imd_data")   # or imd.load(...) per newer docs
ds = rain.get_xarray()                                      # dims: time, lat, lon ; no-data -999 (check)
ds = ds.where(ds["rain"] > -900)
mask = regionmask.mask_geopandas(leg, ds.lon, ds.lat)        # cell -> district index (centre-in-polygon)
dist = leg.district.tolist()
rows = []
for i, d in enumerate(dist):
    s = ds["rain"].where(mask == i).mean(dim=["lat", "lon"]).to_series().rename("rain").to_frame()
    s["district"] = d; rows.append(s)
daily = pd.concat(rows)                                      # empty cells for small districts: check count of valid cells per district
# then reuse season_tag / features() from 03_power.py with rain="rain" (IMD temperature needs its own tmax/tmin variables)
```

A 0.25-degree cell is about 27 km across, and small districts such as Imphal West and Bishnupur may contain no cell centre. When `mask == i` selects nothing, fall back to the nearest cell or to area-weighted fractional coverage via `xesmf`. Count valid cells per district and report it.

**CHIRPS v3** is public domain with copyright waived for v3, per a search summary of the CHC page ([CHC CHIRPS](https://chc.ucsb.edu/data/chirps)), and v2 production ends after December 2026, so pin v3 and record the version ([CHC CHIRPS3 announcement](https://chc.ucsb.edu/node/534)). Two routes exist. The no-registration route is the CHC file server, README at `data.chc.ucsb.edu/products/CHIRPS/v3.0/README-CHIRPSv3.0.txt`; the subfolder names and file patterns for v3 were not confirmed. The v2 pattern `global_daily/tifs/p05/<YYYY>/chirps-v2.0.<YYYY>.<MM>.<DD>.tif.gz` is recalled and implies about 10,000 daily files for 1997-2024, so prefer a monthly NetCDF if the server offers one. The Earth Engine route gives true district means: collection IDs `UCSB-CHC/CHIRPS/V3/DAILY_RNL` and `UCSB-CHC/CHIRPS/V3/DAILY_SAT` ([GEE CHIRPS V3 DAILY SAT](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHC_CHIRPS_V3_DAILY_SAT)), with `ee.Authenticate()`, `ee.Initialize(project=...)`, `.select("precipitation")` (band name recalled from v2), and `reduceRegions` over the nine polygons with `ee.Reducer.mean()`. CHC itself cautions that daily CHIRPS is not a substitute for daily gauge observations because station values are blended in ([CHC CHIRPS](https://chc.ucsb.edu/data/chirps)), so rainy-day and dry-spell counts from CHIRPS are the least trustworthy features.

**TerraClimate** is monthly at 1/24 degree (about 4 km), so it supplies PDSI, soil moisture and PET but never rainy days or dry spells. The aggregated THREDDS catalogue is at `tds-proxy.nkn.uidaho.edu/thredds/terraclimate_aggregated.html`, and older guides point to `thredds.northwestknowledge.net:8080`, which may be outdated ([NKN THREDDS](https://tds-proxy.nkn.uidaho.edu/thredds/terraclimate_aggregated.html), [UCAR Climate Data Guide](https://climatedataguide.ucar.edu/climate-data/terraclimate-global-high-resolution-gridded-temperature-precipitation-and-other-water)). Open the catalogue in a browser, copy the OPeNDAP URL for `ppt`, and subset with `xr.open_dataset(url).sel(lat=slice(26,23.5), lon=slice(92.8,95.0), time=slice("1997","2025"))`, noting that latitude may be descending so the slice order can need reversing. Cite Abatzoglou et al. 2018 (DOI 10.1038/sdata.2017.191) ([Scientific Data](https://link.springer.com/article/10.1038/sdata.2017.191)). The GEE copy ended at December 2024 in the snapshot seen.

**ERA5-Land** needs a free Copernicus CDS account, a personal access token in `~/.cdsapirc` (`url: https://cds.climate.copernicus.eu/api`, `key: <token>`, no `UID:` prefix), `cdsapi>=0.7.2` (another ECMWF page says `>=0.7.7`), and acceptance of the dataset's terms on the web page ([CDS how-to-api](https://cds.climate.copernicus.eu/how-to-api), [cdsapi on PyPI](https://pypi.org/project/cdsapi/)). The monthly product is `reanalysis-era5-land-monthly-means`, regridded to 0.1 degrees ([CDS dataset page](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means)). In that product accumulated variables are averaged, not summed, unlike the Earth Engine monthly bands, so multiply the monthly-mean daily rainfall (metres) by 1000 and by days in the month ([GEE ERA5-Land monthly](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY)). Monthly means give no Tmax, Tmin or rainy days; for those use the hourly dataset, the recalled `derived-era5-land-daily-statistics` id, or Earth Engine `ECMWF/ERA5_LAND/DAILY_AGGR`. The request below uses the post-2024 argument names as recalled, and the bounding box in the notes is `[N, W, S, E] = [26.0, 92.8, 23.5, 95.0]`, which should be derived from the boundary file instead.

```python
import cdsapi
cdsapi.Client().retrieve("reanalysis-era5-land-monthly-means", {
    "product_type": "monthly_averaged_reanalysis",
    "variable": ["2m_temperature", "total_precipitation", "volume_of_soil_water_layer_1"],
    "year": [str(y) for y in range(1997, 2025)], "month": [f"{m:02d}" for m in range(1, 13)], "time": "00:00",
    "area": [26.0, 92.8, 23.5, 95.0], "data_format": "netcdf", "download_format": "unarchived"},
    "era5land_monthly_manipur.nc")
```

## Soil: SoilGrids is modelled and complete, Soil Health Card is measured and uncertain

SoilGrids supplies pH, soil organic carbon, total nitrogen, sand and clay, but it has no available-phosphorus or available-potassium layer, and its nitrogen is total N rather than the alkaline-permanganate "available N" that Soil Health Cards report ([SoilGrids layers FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html), [soilDB fetchSoilGrids](https://search.r-project.org/CRAN/refmans/soilDB/html/fetchSoilGrids.html)). The stored units matter: pH is stored times 10, nitrogen in cg/kg (divide by 100 for g/kg), SOC in dg/kg (divide by 10 for g/kg), sand and clay in g/kg (divide by 10 for percent), and `ocd` has conflicting unit statements so avoid it ([SoilGrids layers FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html)). Depth intervals are 0-5, 5-15, 15-30, 30-60, 60-100 and 100-200 cm, and the statistics are mean, Q0.05, Q0.5, Q0.95 and uncertainty. The pipeline in the previous section averages the top three layers with thickness weights, which approximates a 0-30 cm mean. Do not build on the SoilGrids REST API: ISRIC documentation reports it was paused with a fair-use limit of 5 calls per minute, and the older REST service is no longer operational ([SoilGrids access FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html), [SoilInfo](https://www.isric.org/explore/soilinfo)). The WCS route works as a fallback, but its SUBSET coordinates are in Interrupted Goode Homolosine metres, not lon/lat ([SoilGrids WCS](https://docs.isric.org/globaldata/soilgrids/wcs.html)). The licence is CC BY 4.0 per a search summary; an older mailing-list post said ODbL for pre-2.0 data ([R-sig-Geo 2016](https://stat.ethz.ch/pipermail/r-sig-geo/2016-July/024732.html)). Cite Poggio et al. 2021, SOIL 7:217 ([SOIL paper](https://soil.copernicus.org/articles/7/217/2021/)).

Because SoilGrids carries no year dimension, it can explain differences between districts but not between years. That limitation is structural and should be stated wherever the model's soil effects are interpreted. The notes found no evidence on how many Manipur profiles trained SoilGrids, and a 250 m model smooths the contrast between acidic hill soils and valley alluvium. The Manipur Horticulture and Soil Conservation Department describes four soil orders, with acidity and strong phosphorus fixation as the main constraints ([Soil of Manipur](https://horticulture.mn.gov.in/soil-of-manipur/)), and ICAR describes the red and yellow soils as moderately deep, acidic and P-deficient ([ICAR](https://icar.org.in/en/node/17274)). Those are qualitative priors, useful for judging whether SoilGrids pH looks plausible by district, not data.

The Soil Health Card is the only measured source of available N, P and K. The scheme analyses pH, EC, organic carbon, N, P, K, S and micronutrients ([PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/aug/doc2025816613501.pdf)), and Manipur had 251,334 cards issued, with district counts for 2023-24 and 2024-25 in a Lok Sabha annexure ([Lok Sabha](https://eparlib.sansad.in/bitstream/123456789/2989191/1/AS34_TvCLSp.pdf)). The open mirrors are the India Data Portal "Soil Nutrient Analysis" resource (national, district and block fields, village-level dictionary with village code, nutrient type, nutrient name, nutrient level and value, last updated 26 August 2025, source soilhealth.dac.gov.in), an AIKosh `SHCDataset.csv` that one summary calls plot-level and another village-level, and a third-party Dataful listing with year, district, village and N, P, K, S, OC, pH, EC, B, Fe, Zn, Cu, Mn whose price and licence were not seen ([India Data Portal SHC](https://ckandev.indiadataportal.com/dataset/soil-health-card), [AIKosh SHC](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html), [Dataful 24077](https://dataful.in/datasets/24077/)). Whether any of these actually contain Manipur rows was not established in any note, and the AIKosh file may be a roughly 490 KB sample of a nominally five-crore-sample set. The test is small: download the India Data Portal CSV, filter the state column to Manipur, and count rows by district and year. If the count is thin, drop SHC as a model feature and use it only to sanity-check SoilGrids pH by district. If it is rich, aggregate to district-by-cycle means plus sample counts, and carry the counts as a feature because sampling is not random. A 2026 CAU atlas does give district maps of available S, Zn, Fe, Cu, Mn and B for Manipur (pp. 416-511), but as map images, not N/P/K, so it supports only a manual micronutrient digitisation ([CAU atlas](https://cau.ac.in/wp-content/uploads/2026/06/Northeast.atlas_FULL.pdf)).

## Prices, MSP and costs: the price side is assemblable, the cost side is a proxy

### What exists for Manipur

The price landscape has four tiers. Annual farm-gate prices come from DES Farm Harvest Prices of Principal Crops, which are PDFs with state-wise weighted-average prices in Rs per quintal and district-wise sections in some editions, compiled at district headquarters from state government data ([FHP 2023-24](https://desagri.gov.in/wp-content/uploads/2025/06/Farm-Harvest-Prices-of-Principal-Crops-in-India-2023-24-PDF.pdf), [FHP 2016-17](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_2016-17.pdf)). Editions listed include 2010-11 through 2023-24, and older Manipur-specific PDFs exist for 1998-2001 and a file named Manipur-3 ([FHP Manipur 98-2001](https://desagri.gov.in/wp-content/uploads/2021/04/FHP_MANIPUR_98-2001-.pdf)). Market-level history comes from the CEDA Ashoka cleaned Agmarknet file, unique at date by market by commodity by variety by grade, with Census 2011 district matching, free for non-commercial use, to be cited as "CEDA Agri Market Data (CEDA-AMD), 2000-2023" ([CEDA README](https://agmarknet.ceda.ashoka.edu.in/README.html), [download page](https://agmarknet.ceda.ashoka.edu.in/home/download)). Recent prices come from the data.gov.in "Current Daily Price of Various Commodities from Various Markets (Mandi)" resource, whose page says no API exists and offers a "Request API" button, under the Open Government Licence - India ([data.gov.in resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi)). The floor price is MSP, which is uniform across states per a DES RTI reply, with the all-India weighted cost used by the Commission for Agricultural Costs and Prices ([DES RTI reply](https://desagri.gov.in/wp-content/uploads/2021/05/RTI-Reply-29.10.2020.pdf)).

Manipur's market density is the main unknown and the evidence leans pessimistic. Third-party aggregators list Imphal, Lamlong Bazaar, Thoubal, Bishenpur and Moreh, and one shows Imphal with only potato tracked ([Bharat Kheti](https://www.bharatkheti.com/mandi/manipur/imphal-west/imphal), [NaPanta Manipur](https://www.napanta.com/agri-commodity-prices/manipur/millets/11-Apr-2026)), though aggregators are not an official statement. A 2018 Commission report found north-eastern farmers hardly receive MSP because Food Corporation of India procurement is absent in the major north-eastern rice states ([Hindustan Times via PressReader](https://www.pressreader.com/india/hindustan-times-lucknow/20180708/281977493379688)). So MSP serves as a policy floor and a reference for the gap to realised prices, not as the price in a risk-adjusted ranking. For crops with no price series at all (the notes name black rice and king chilli), flag them "data-poor" and rank them with wide intervals or exclude them from the CVaR term, as the earlier report recommended.

### Confirmed MSP seed values

These are the only MSP values confirmed by search results; every other year and crop must be extracted from the DES MSP Statement PDFs.

| Crop and marketing season | MSP, Rs per quintal | Source |
|---|---|---|
| Paddy (common) 2013-14 | 1,310 | [RBI HBS table](https://website.rbi.org.in/documents/d/rbi/24t_hbs-2024-25_29082025) |
| 2014-15 | 1,360 | same |
| 2015-16 | 1,410 | same |
| 2016-17, 2017-18 | not confirmed (recalled 1,470 and 1,550 [R]) | extract from [MSP Statement](https://desagri.gov.in/wp-content/uploads/2025/12/MSP-Statement_English_As-on-12.12.2025.pdf) |
| 2018-19 / 2019-20 / 2020-21 | 1,750 / 1,815 / 1,868 | [PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/feb/doc2024229315101.pdf), [RBI](https://website.rbi.org.in/documents/87730/111191556/24T_130920245798BB09403A4D29ACBB15D01C631D93.pdf) |
| 2021-22 / 2022-23 / 2023-24 | 1,940 / 2,040 / 2,183 | [DES RTI reply](https://desagri.gov.in/wp-content/uploads/2026/05/RTI-reply-of-Sandeep-Rathore.pdf) |
| 2024-25 / 2025-26 | 2,300 / 2,369 (grade A 2,389) | [Business Standard](https://www.business-standard.com/india-news/cabinet-hike-msp-paddy-kharif-season-125052801082_1.html) |
| Rapeseed-mustard rabi 2026-27 | 6,200 (+250) | [Statesman](https://www.thestatesman.com/india/cabinet-approves-msp-for-rabi-crops-for-marketing-season-2026-27-1503493857.html) |
| Rapeseed-mustard rabi 2027-28 | 6,613 (+413), news-level only | [AIR](https://newsonair.gov.in/cabinet-hikes-msp-for-all-rabi-crops-safflower-gets-%e2%82%b9675-increase/), [UNI](https://www.uniindia.com/national/cabinet-ccea-rabi-msp-hike/198014) |
| Gram rabi 2026-27 / wheat rabi 2026-27 | 5,875 / 2,585 | [Statesman](https://www.thestatesman.com/india/cabinet-approves-msp-for-rabi-crops-for-marketing-season-2026-27-1503493857.html), [Tribune](https://www.tribuneindia.com/news/india/govt-raises-wheat-msp-by-6-59-to-rs-2585-per-quintal-for-2026-27) |

The A2+FL versus C2 distinction matters when MSP is later compared against cost: a farmers' group quoted 2024-25 paddy at Rs 2,300 on an A2+FL+50% basis against Rs 3,012 on C2+50% ([LatestLY](https://www.latestly.com/agency-news/india-news-at-cacp-meet-aiks-reiterates-demand-for-msp-as-recommended-by-swaminathan-commission-6653010.html)), a secondary source. Map marketing season to crop year consistently: a kharif MSP announced in year Y applies to the crop harvested at the end of Y, which falls in crop year Y to Y+1 (the notes' mapping).

### Pipeline for prices, MSP and the input index

```python
# 05_prices.py -- four independent pieces; each writes one CSV
import os, re, time, requests, pandas as pd

# (a) FHP extraction: download editions from the URLs in the notes, then pull the Manipur block
#     pip install pdfplumber ; page/table layout is unverified, so print before parsing
import pdfplumber
def fhp_manipur(pdf_path, edition):
    rows = []
    with pdfplumber.open(pdf_path) as pdf:
        for pno, page in enumerate(pdf.pages, 1):
            text = page.extract_text() or ""
            if "Manipur" not in text: continue
            for tbl in page.extract_tables():
                for r in tbl:
                    if r and any(c and "Manipur" in c for c in r):
                        rows.append({"edition": edition, "page": pno, "raw_row": "|".join(map(str, r))})
    return pd.DataFrame(rows)       # then hand-map crop headers to `crop`, years to `year`, units Rs/quintal

# (b) CEDA Manipur coverage audit: after downloading the per-state or per-commodity files by hand
def ceda_audit(path):
    df = pd.read_csv(path) if path.endswith(".csv") else pd.read_excel(path)
    print(df.columns.tolist())       # record these headers; Census 2011 codes are said to be present
    # rename once known, e.g. date, state, district, market, commodity, variety, grade, min, max, modal, arrivals
    # then: df.groupby(["commodity", df.date.dt.year]).market.nunique().unstack()   # crop x year market counts
    return df

# (c) data.gov.in daily snapshot (run from cron/Task Scheduler); resource id must be copied from the dataset's API tab
KEY, RES = os.environ["DATAGOV_KEY"], os.environ["MANDI_RESOURCE_ID"]
def snapshot(state_filter_name="filters[state.keyword]"):           # try "filters[State]" too
    out, off = [], 0
    while True:
        r = requests.get(f"https://api.data.gov.in/resource/{RES}", timeout=60,
              params={"api-key": KEY, "format": "json", "limit": 1000, "offset": off, state_filter_name: "Manipur"})
        if r.status_code in (403, 429): time.sleep(30); continue
        rows = r.json().get("records", [])
        if not rows: break
        out += rows; off += 1000
    df = pd.DataFrame(out); df["snapshot_date"] = pd.Timestamp.today().date()
    df.to_csv(f"manipur_mandi_{pd.Timestamp.today():%Y%m%d}.csv", index=False)

# (d) WPI: download the 2011-12 series Excel and the 2022-23 series from eaindustry.nic.in by hand;
#     keep rows for fertilisers, pesticides, diesel; rebase with the linking factor page (eaindustry.nic.in/linking_factor2223.asp)
```

The data.gov.in API call pattern is [X]: `https://api.data.gov.in/resource/<resource_id>?api-key=KEY&format=json&offset=0&limit=N&filters[field]=value`, with records under the `records` key and paging by offset ([matrix-db directory](https://matrix-db-api-directory.pages.dev/api/open-government-india), [datagovindia package](https://pypi.org/project/datagovindia/0.4)). Community posts cite resource ids `35985678-0d79-46b4-9ed6-6f13308a1d24` and `9ef84268-d588-465a-a308-a864a43d0070` with capitalised field names such as `State` and `Arrival_Date` ([dev.to](https://dev.to/shariqmirza/i-built-a-real-time-indian-mandi-price-api-heres-how-50k9)), but they may be stale and must be checked against the dataset's own API tab. A 403 can mean the key is not yet activated. Because the resource is a current-day snapshot, history before you begin logging must come from CEDA.

### Costs: no Manipur series, so build a proxy ladder and say so

The DES Comprehensive Scheme covers 25 principal crops through implementing agencies in 19 states (another source says 20 states and 16 institutions), with data from 8,100 holdings ([DES scheme page](https://desagri.gov.in/programs-schemes/comprehensive-scheme-for-studying-cost-of-cultivation-of-principal-crops-in-india/), [Lok Sabha question](https://cms.neva.gov.in/NeVA/LS/FileStructure/AssemblyFiles/16/17/20190212/Starred/135.pdf)). Assam (AAU Jorhat) is the only confirmed north-eastern state ([AAU AERC-NEI](https://aercnei.aau.ac.in/about_ccs.php)). Whether Manipur appears was not settled: the list of implementing agencies snippet showed only Andhra Pradesh and Assam, and the crops-covered PDF for the 2017-20 and 2020-23 blocks was not read ([DES IA list](https://desagri.gov.in/wp-content/uploads/2022/08/Updated-list-of-Implementing-Agencies-1.pdf), [Crops Covered PDF](https://desagri.gov.in/wp-content/uploads/2022/07/Crops-Covered-under-the-Comprehensive-Scheme-in-India.pdf)). Opening those two PDFs and searching for "Manipur" is a two-minute test that decides the whole cost design. Even if Manipur is covered, ginger, turmeric, king chilli, pineapple and black rice are probably absent from the principal-crop list in every state (an inference from the snippet).

The proxy ladder, in decreasing order of Manipur-specificity, is as follows. First, Manipur micro-studies, inflated to a common base year: black rice in Imphal West and East at Rs 143,884 per hectare total cost with net returns of Rs 100,174 per hectare across 140 farmers ([ResearchGate](https://researchgate.net/profile/Manish-Sharma-197/publication/376147217_Profitability_of_Black_Rice_Evidence_from_Manipur_India/links/656dace7ce88b8703131c1f1/Profitability-of-Black-Rice-Evidence-from-Manipur-India.pdf)), improved-variety rice at Rs 46,975 versus Rs 43,242 per hectare in six districts ([IJHF](https://epubs.icar.org.in/index.php/IJHF/article/view/84063)), and pineapple at a benefit-cost ratio of about 1.23 ([IJHF](https://epubs.icar.org.in/index.php/IJHF/article/view/58586)). Second, NABARD Manipur documents: the State Focus Paper 2024-25, a "Manipur Unit Cost 2025-26" PDF and the 2026-27 paper, none of which showed per-hectare crop costs in the snippets ([State Focus Paper 2024-25](https://databank.nedfi.com/sites/default/files/2025-09/State%20Focus%20Paper%20Manipur%2C%202024-25.pdf), [NABARD unit cost](https://www.nabard.org/auth/writereaddata/tender/pub_2810250540531866.pdf)). Third, Assam or all-India CACP A2+FL and C2 for paddy and maize. Fourth, index forward and backward with the WPI fertiliser sub-index (weight 2.661 in the 2011-12 series per an RBI table, [RBI Bulletin](https://rbi.org.in/scripts/BS_ViewBulletin.aspx?Id=14011)) and wage or diesel series. Costs enter the ranking as a scenario grid (multipliers 0.7 to 1.5; A2, A2+FL and C2 treated separately; proxy-source swap), with price and yield carrying the stochastic risk, as the earlier report proposed. The RTI wording drafted in the notes asks DES for the list of states and districts covered in each block period since 2004-05, Manipur's crop-wise A2, A2+FL, B2 and C2 per hectare and per quintal in Excel, the reason if not covered, and the holding counts, with a copy to CACP. The portal, fee and 30-day clock are recalled ([R]); the DES replies found show "NIL" answers when data are not maintained, so ask narrowly ([DES RTI replies](https://desagri.gov.in/wp-content/uploads/2021/05/RTI-ES.pdf)).

### UPAg exports

UPAg (www.upag.gov.in, launched September 2023) is confirmed to integrate price, trade, procurement and stock data alongside area-production-yield, with vetted Agmarknet price data ([Vikaspedia UPAg](https://en.vikaspedia.in/agriculture/agri-directory/unified-portal-for-agricultural-statistics), [PIB PRID=1957771](https://pib.gov.in/PressReleasePage.aspx?PRID=1957771)). Nothing confirms export buttons, file formats, a Farm Harvest Price module or Manipur price coverage. The practical test is a one-sitting manual session: for rice and rapeseed-mustard, set state to Manipur, find the price module, look for an Excel or CSV icon, and record the exact header row and the granularity (state-month, market-day or district-season). If it only offers state or national views, the join key becomes `(state, crop, year, month)` rather than district, which is fine for a price term. Normalise crop names before joining, since price commodities and APY crops differ (paddy versus rice, rapeseed and mustard). NEDFi's databank mirrors UPAg foodgrain data for Manipur, but its units look inconsistent with the state's own tables, so do not use it to fix a join ([NEDFi databank](https://databank.nedfi.com/node/438)).

## The file formats the project code should expect

The project should treat every downloaded file as an input to a small script that emits one of the canonical files below, so that downstream code never touches raw headers. The key convention is `district` (one of nine legacy names, title case, no "District"), `year` (integer crop-year start) and `season` (`kharif` or `rabi`, plus whatever other season labels the crop-wise file uses, which must be copied verbatim from that file). The column names for the first three files come from the soil and weather notes' scripts, with one change: both use their own names for the key (`legacy`, `syear`), and this report standardises them to `district` and `year`. All other schemas are my proposal, because no real file header was seen in any note.

| File | Key | Columns (exact) | Provenance of the names |
|---|---|---|---|
| `manipur_districts_legacy9.gpkg` | `district` | district, area_km2, centroid_lon, centroid_lat, valley_flag_name, lgd_district_code, census2011_district_code, geometry (EPSG:4326) | Notes' scripts; LGD columns are placeholders until a source is verified |
| `district_static_covariates.csv` | `district` | district, centroid_lat, centroid_lon, area_km2, elev_mean_m, elev_min_m, elev_max_m, elev_std_m, share_below_1000m, valley_flag_name, phh2o_0_30cm (pH), soc_0_30cm (g/kg), sand_0_30cm (%), clay_0_30cm (%), nitrogen_0_30cm (g/kg) | Notes' scripts plus min/max and area |
| `weather_district_season.csv` | `district, year, season, source` | rain_total_mm, rainy_days_ge1mm, rainy_days_ge2_5mm, max_dry_spell_days, tmax_mean, tmin_mean, n_days, spi_season, complete_season | Notes' script; `source` in {power, imd, chirps3, terraclimate, era5land} is added |
| `shc_manipur_district.csv` | `district, cycle` | n_samples, ph_mean, oc_mean, n_mean, p_mean, k_mean, plus counts and units as in the raw nutrient-level field | Proposal; raw dictionary is village code, nutrient type, nutrient name, nutrient level, value |
| `msp_national.csv` | `crop, marketing_season` | crop, marketing_season (e.g. 2025-26), season, msp_rs_per_q, grade, announced_date, source_url | Proposal |
| `fhp_manipur.csv` | `crop, year, level, district` | crop, year, level (state or district), district, price_rs_per_q, edition, page, source_url | Proposal; unit Rs per quintal is confirmed |
| `mandi_price_monthly.csv` | `crop, year, month, market` | crop, year, month, market, district, state, min_price, max_price, modal_price, arrivals, n_obs, source | Proposal; raw field names (state, district, market, commodity, variety, grade, arrival_date, min/max/modal price) are recalled, community examples capitalise them |
| `cost_proxy.csv` | `crop, base_year, cost_concept` | crop, base_year, cost_concept (A2, A2_FL, C2), rs_per_ha, low, high, source, manipur_specific (0/1), proxy_type | Proposal |
| `wpi_input_index.csv` | `series, month` | series, month, index_value, base (2011-12 or 2022-23), rebased_to_base_year | Proposal |

Two format cautions apply. First, rainy-day thresholds should be reported at both 1 mm and 2.5 mm, since daily reanalysis and satellite products over-produce light-drizzle days, so counts depend on the product (the 2.5 mm IMD convention is recalled). Second, every file should carry a `source` or `edition` column and a sidecar text file recording download date, URL and version, which supports the checksums-not-redistribution approach the earlier report recommended for CEDA's non-commercial data.

## Licences, citations and what to upload

| Dataset | Terms as found | Required acknowledgement | Grade |
|---|---|---|---|
| NASA POWER | Open; no key | Acknowledge the POWER project (wording not retrieved) | [C] for the request, [R] for wording |
| CHIRPS v3 | Public domain, copyright waived | Cite Funk et al. / CHC; exact reference not retrieved | [C] summary |
| ERA5-Land | CC-BY | "Copernicus Climate Change Service Information" plus CDS dataset citation | [C] ([CDS](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land)) |
| IMD gridded | No registration for imdlib as recalled | Pai et al. 2014 (rain) and Srivastava et al. 2009 (temperature) [R], verify | [R] |
| TerraClimate | Recalled open | Abatzoglou et al. 2018, doi 10.1038/sdata.2017.191 | [C] citation, [R] licence |
| SoilGrids | CC BY 4.0 (older ODbL) | Poggio et al. 2021, SOIL 7:217 | [C] summary |
| Copernicus DEM GLO-30 | Copernicus free-of-charge licence, modified-data notice | See the licence PDF ([COPDEM-30 licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)); the AWS readme link was reported outdated | [C] |
| SRTM | US government works | Cite DOI 10.5067/MEASURES/SRTM/SRTMGL1.003 | [C] |
| geoBoundaries | Attribution | Cite per README | [C] |
| DataMeet maps | CC BY 4.0 per README; CC BY 2.5 India stated on a project page | Attribute DataMeet; resolve which applies | [C] with conflict |
| GADM 4.1 | Non-commercial, no redistribution | Avoid committing it | [C] |
| Soil Health Card | Open Data Commons Attribution per India Data Portal; NDSAP/GODL recalled elsewhere | Attribute the ministry and portal | [C] with conflict |
| CEDA-AMD | Free, non-commercial, no warranties | "CEDA Agri Market Data (CEDA-AMD), 2000-2023", Centre for Economic Data & Analysis, Ashoka University | [C] |
| data.gov.in mandi | Open Government Licence - India | Attribute data.gov.in | [C] |
| DES FHP, MSP statements, WPI | No licence statement found | Cite publication and edition | not found |

For the assistant, upload derived small files and not raw archives: the nine-row static covariates CSV, the weather CSV, the district GPKG (from geoBoundaries or DataMeet, not GADM), the first 50 rows and header of every raw price or SHC file, the extracted MSP and FHP CSVs, and the printed outputs of the verification checks. Raw CEDA files carry non-commercial terms, so share aggregates and scripts, not the bulk download.

## Why hilly Manipur degrades every one of these sources

The common failure is resolution against terrain. Manipur is only a few degrees wide, so a 1-degree IMD temperature grid or a 0.5-degree POWER cell assigns near-identical values to several districts, and temperature will not discriminate valley districts from hill districts ([Univ. Birmingham validation](https://research.birmingham.ac.uk/en/publications/measuring-precipitation-in-eastern-himalaya-ground-validation-of-/) shows the broader elevation bias). The notes recommend ERA5-Land or TerraClimate temperature with a DEM-based lapse-rate correction, but no source supplies the lapse rate, so estimate it from your own data or leave temperature differences between districts uninterpreted. No Manipur-specific validation of POWER, CHIRPS v3, ERA5-Land or TerraClimate was found, and most regional evidence is CHIRPS v2-era. A study in the Thoubal watershed found a rainfall decline of about 10.3 mm per year over 1981-2020 and warming of 0.01-0.035 degrees per year ([Springer 10.1007/s40808-023-01799-y](https://link.springer.com/article/10.1007/s40808-023-01799-y)), which means trends within a 28-year panel can matter as much as district differences. A pre-2000 homogeneity break in satellite-assisted products is a possible risk, but that is reasoning only. Two local sanity checks exist: the Manipur Climate Change portal's district annual rainfall table for 2013-2022 (for example Imphal East about 766-1,426 mm), whose data source is not stated, and the IMD Imphal station page ([ccmanipur](https://ccmanipur.mn.gov.in/en/), [IMD Imphal](https://city.imd.gov.in/citywx/citywxnew.php?id=42623)).

Soil, boundary and price layers have their own hill-specific weaknesses. SoilGrids is a smooth model with unknown Manipur training support. District polygons shift with the 2016 split and the Naga dispute. Agmarknet coverage in Manipur is probably vegetable-heavy, and no source confirms it for field crops. MSP is not realised in the region. The 2023 conflict means that area and production for 2023 and later are flagged as estimates, as in the Agriculture Department's 2025-26 report giving kharif 2025 paddy at 164,660 hectares and 330,570 tonnes of clean rice ([AA Report 2025-26](https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%202025-26_Agriculture%20Department.pdf)). Carry a `post_2023_flag` in the model and run results with and without those years.

## Where the notes contradict each other, and what is still missing

| # | Topic | Disagreement | Suggested resolution |
|---|---|---|---|
| 1 | Valley versus hill districts | Four valley and five hill is recalled in the soil note only; no retrieved source | Use the DEM share below 1,000 m as the feature; verify the classification from Census or state documents |
| 2 | IMD temperature grid | 1 degree (31 by 31, recalled) versus "0.5 deg (archive: 1.0 deg)" in one summary | Read the imdlib docs and grid dimensions after download |
| 3 | imdlib API and version | `get_data` and `file_dir` versus `load()` with cache; PyPI 0.1.20 versus conda-forge 0.3.1 | Run `help(imd)` after install; pin the version |
| 4 | CHIRPS licence | Earlier note: public domain, copyright waived for v3; weather note: licence wording not retrieved | Read the CHC page and README |
| 5 | POWER start year and resolution | Weather note recalls solar from CERES from 1981; the earlier note says meteorology from 1981 and solar from 1984; resolution described as 0.5 degrees | Irrelevant for 1997 onward; read the header of the first response |
| 6 | ERA5-Land start | 1950 (CDS) versus "1981" in one citation | Treat 1981 as a typo; irrelevant for this panel |
| 7 | ERA5-Land rainfall units | CDS monthly product averages accumulations; GEE monthly bands sum them | Convert explicitly and test against IMD |
| 8 | SoilGrids access | Earlier note: WebDAV not confirmed; soil note: WebDAV and WCS confirmed, REST paused | Use WebDAV/VRT; do not use REST |
| 9 | SoilGrids licence | CC BY 4.0 versus ODbL in older material | Read the ISRIC licence page |
| 10 | SHC licence and scope | ODC Attribution (earlier note) versus NDSAP/GODL (recalled); AIKosh "5 crore samples" versus a 490 KB file; plot-level versus village-level | Open the file and the dataset licence field |
| 11 | DataMeet licence | CC BY 4.0 in README versus CC BY 2.5 India on a project page | Use the licence in the cloned README and cite DataMeet |
| 12 | District counts for polygon layers | geoBoundaries IND ADM2 and GADM Manipur district counts not verified (9 versus 16) | Print `len(g)` and names as the script does |
| 13 | Jiribam parentage | Confirmed only via summarised news; one mapsofindia table lists Kamjong's headquarters as Pherzawl (likely a typo) | Check the gazette or Wikipedia table |
| 14 | CEDA start year and size | 2000 versus 2001; "over 300 commodities from over 2,700 mandis" versus 344 commodities and 650+ districts | Inspect the downloaded files |
| 15 | FHP district tables | Price note: district-wise sections in several editions; earlier report: the 2022-23 edition adds district-wise prices | Open each edition's table of contents |
| 16 | data.gov.in API | Page says no API and offers "Request API"; community examples show a working API with two different resource ids; state filter named `state.keyword` or `State` | Request the API, copy the id from the API tab, try both filter names |
| 17 | Cost scheme coverage | 19 versus 20 states; 19 universities versus 16 institutions | Open the implementing-agency list and the crops-covered PDF |
| 18 | Panel coverage | Public APY listings show 1997-2021 and 712 or 740 districts; your panel runs to 2023 with nine districts | Check whether your file is a legacy-district aggregation and where it came from |
| 19 | Regional rainfall products | IMD recommended for trends versus CHIRPS closer to IMDAA versus CHIRPS least suitable | Carry multiple sources; no single ranking is defensible |
| 20 | Weather bounding boxes | ERA5 box `[26.0, 92.8, 23.5, 95.0]`, SoilGrids box 92.9-94.9 E, 23.7-25.8 N, recalled Manipur extent 93.0-94.8 E, 23.8-25.7 N | Derive from the boundary file with a 0.05 degree margin |

Beyond contradictions, the gaps that nothing in the notes closes are: the exact CEDA click-path and headers; whether Manipur has any field-crop mandi series; UPAg export formats; Manipur LGD district codes (old and new); whether SHC has Manipur rows; which DES FHP editions contain Manipur rows; MSP for 2016-17 and 2017-18 and for maize, pulses and sugarcane FRP across years; a Manipur-specific rate-limit for any API; Manipur's membership in the Comprehensive Scheme; and a Manipur-specific validation of any gridded weather product.

## Prioritised checklist

**Download first (in this order)**
- [ ] 0. Print the distinct district names, year labels and season labels in the existing crop-wise file for 2015-2023 (no download).
- [ ] 1. Open the DES Crops Covered PDF and the Implementing Agencies PDF and search for "Manipur"; file the RTI the same day if it is absent.
- [ ] 2. Boundaries: run `01_boundaries.py`; confirm 9 features, LGD join, valley flag; commit the GPKG.
- [ ] 3. NASA POWER: run `03_power.py`; check duplicated series across districts and `complete_season`.
- [ ] 4. DEM and SoilGrids: run `02_static_covariates.py`; compare pH and SOC against the qualitative priors.
- [ ] 5. DES MSP Statement PDF (12.12.2025 copy), FHP editions 2010-11 to 2023-24, and OEA WPI downloads (2011-12 and 2022-23 series).
- [ ] 6. CEDA: download Manipur (and commodity) files and run the market-by-commodity-by-year audit.
- [ ] 7. IMD via imdlib, CHIRPS v3 (monthly file or Earth Engine), TerraClimate OPeNDAP; ERA5-Land only if soil moisture or a finer temperature field is needed.
- [ ] 8. Soil Health Card CSV from the India Data Portal: count Manipur rows.
- [ ] 9. data.gov.in: register, request the API, copy the resource id, start a daily cron snapshot.
- [ ] 10. UPAg: one manual session for rice and mustard; record the header and granularity.

**Upload to the assistant**
- [ ] The district GPKG and `district_static_covariates.csv` (nine rows).
- [ ] `weather_district_season.csv` for each source obtained, plus the duplicate-series check output.
- [ ] Headers and the first 50 rows of the CEDA, SHC, UPAg and data.gov.in files, plus the coverage audit table.
- [ ] Extracted MSP and FHP CSVs, and the page numbers where Manipur appears in each FHP edition.
- [ ] The district-name, year and season listing from step 0, and the printed `help(imd)` output.
- [ ] Text of the two DES PDF searches (Manipur present or absent) and a copy of any RTI reply.

**Verify (decisions each check unlocks)**
- [ ] Panel district names after 2016: nine or sixteen (decides yield re-aggregation).
- [ ] Jiribam to Imphal East and the other six parent pairs against the gazette.
- [ ] The valley and hill classification, from a Census or state source.
- [ ] Whether geoBoundaries ADM2 has nine or sixteen Manipur features.
- [ ] GLO-30 nodata value and that all needed tiles exist.
- [ ] IMD temperature grid resolution; whether any district has no cell centre.
- [ ] POWER parameter availability under AG and the units of solar radiation.
- [ ] Whether SHC contains Manipur rows, in what years, at what granularity.
- [ ] Which Manipur crops have at least 10 years of market-months in CEDA.
- [ ] MSP for paddy 2016-17 and 2017-18 and the 2027-28 rabi figures against the PIB release.
- [ ] Manipur membership in the Comprehensive Scheme, and the RTI reply when it arrives.
- [ ] Licence statements for DataMeet, SoilGrids, SHC and CHIRPS v3 against the live pages.

If the session network is to be used for re-verification instead, the hosts to allow are power.larc.nasa.gov, chc.ucsb.edu, data.chc.ucsb.edu, cds.climate.copernicus.eu, files.isric.org, maps.isric.org, docs.isric.org, copernicus-dem-30m.s3.eu-central-1.amazonaws.com, geoboundaries.org, github.com, lgdirectory.gov.in, desagri.gov.in, upag.gov.in, agmarknet.ceda.ashoka.edu.in, data.gov.in, ckandev.indiadataportal.com, eaindustry.nic.in, imdlib.readthedocs.io and tds-proxy.nkn.uidaho.edu.

## Conclusion

The data inventory is not the obstacle: weather, elevation, soil, MSP and a price backbone can all be assembled in a few days with free sources. The obstacle is that two of the three layers that turn a yield panel into an *economic* ranking are thin where this project needs them. Manipur costs very probably do not exist as a survey series, and Manipur market prices exist only for a narrow set of commodities, while MSP is a floor that Manipur farmers rarely realise. The defensible product is therefore a yield-and-weather dataset with a price term estimated only for crops that pass the CEDA coverage audit, and a cost term expressed as a scenario grid with its proxy source recorded on every row.

Two checks before any code runs would save the most rework: the district and year labels in the existing panel, which determine whether the crosswalk and the season mapping are needed at all, and the search for "Manipur" in two DES PDFs, which determines whether the cost design is a survey-based anchor or a pure proxy. Everything else in this report is a scripted download whose first run will surface its own header-level surprises, and the discipline that keeps those cheap is mapping each raw file onto the canonical schemas above in one place, before any modelling code reads it.
