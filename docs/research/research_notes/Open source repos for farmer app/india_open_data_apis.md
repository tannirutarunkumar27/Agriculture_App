# Open data APIs and Indic language/voice resources for an India farmer crop-advice app

Research date: 2026-12-07. Test coordinates were generic (10.0,76.3; 10.5,76.5; 20.0,77.0). No personal data was sent.

Legend used below:
- **[VERIFIED-LIVE]**: called from this cloud session with curl, sending `Origin: https://example.org`; the headers and body shown were observed.
- **[DOCS]**: read in official docs or repo files fetched in this session.
- **[SEARCH]**: from web-search summaries of the cited pages. The page itself could not be opened here, so treat these as secondary.
- **[UNVERIFIED]**: from prior knowledge, or a plausible endpoint not confirmed this session. Do not ship it without testing.

Reachability from this cloud session. "Blocked here" means the session's proxy blocked the host. It does not mean the host is blocked for real users.
- Reachable: `power.larc.nasa.gov`, `rest.isric.org`, `raw.githubusercontent.com`, `api.github.com` (unauthenticated repo metadata was refused for repos not attached to the session).
- Blocked here (proxy 403 or DNS failure): `api.open-meteo.com`, `archive-api.open-meteo.com`, `climate-api.open-meteo.com`, `open-meteo.com`, `api.data.gov.in`, `www.data.gov.in`, `nominatim.openstreetmap.org`, `operations.osmfoundation.org`, `docs.isric.org`, `dhruva-api.bhashini.gov.in`, `meity-auth.ulcacontrib.org`, `huggingface.co`, `www.fao.org`, `cropcalendar.apps.fao.org`, `api-cropcalendar.apps.fao.org`, `mausam.imd.gov.in`, `enam.gov.in`, `agmarknet.gov.in`, `soilhealth.dac.gov.in`.

## Weather and climate: Open-Meteo, NASA POWER, IMD

### Takeaway
NASA POWER is the safest no-key, browser-callable source for climate normals and daily history. It was verified live with `Access-Control-Allow-Origin: *` and is licensed CC BY 4.0, so commercial use is allowed with attribution. Open-Meteo is the better source for short-range forecasts and needs no key, but its free API is limited to non-commercial use and about 10,000 calls a day. It could not be tested from here. IMD's official API needs IP whitelisting, so a static PWA cannot call it.

### Cited Findings
**NASA POWER**
- [VERIFIED-LIVE] Climatology request `GET https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M,PRECTOTCORR&community=AG&longitude=76.3&latitude=10.0&format=JSON` returned HTTP 200 and `access-control-allow-origin: *`. The body held monthly and annual normals, e.g. T2M ANN 27.31 °C and PRECTOTCORR ANN 7.26 mm/day (JUN 16.47 mm/day). The header said `"api":{"version":"v2.10.2","name":"POWER Climatology API"}` and `"sources":["MERRA2"]`, with the title "Source Native Resolution Climatology". — [NASA POWER API](https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M,PRECTOTCORR&community=AG&longitude=76.3&latitude=10.0&format=JSON)
- [VERIFIED-LIVE] Daily request `GET https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,PRECTOTCORR,RH2M&community=AG&longitude=76.3&latitude=10.0&start=20240101&end=20240103&format=JSON` returned 200 with `access-control-allow-origin: *`. Example values: T2M 27.42 °C and PRECTOTCORR 1.45 mm/day on 2024-01-01, RH2M ~76 %, API v2.10.5, `fill_value` −999.0, and `time_standard` "LST". — [NASA POWER Daily API](https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,PRECTOTCORR,RH2M&community=AG&longitude=76.3&latitude=10.0&start=20240101&end=20240103&format=JSON)
- [VERIFIED-LIVE] An OPTIONS preflight to the daily endpoint returned 404. A plain `fetch(url)` GET with no custom headers is a CORS "simple request" with no preflight, so it works. Adding custom request headers would trigger a preflight and fail. — observed in this session
- [DOCS] POWER's llms.txt says: "All endpoints are publicly accessible with no authentication"; "License: CC BY 4.0"; latency "2 to 7 days depending on source provider"; meteorology from 1981 and radiation from 1984 to present; temporal levels hourly, daily, monthly, annual and climatology; 300+ parameters. — [POWER llms.txt](https://power.larc.nasa.gov/llms.txt)
- [DOCS] The referencing guide says publications must "include both POWER's Reference and POWER's Data Reference", starting "The data was obtained from National Aeronautics and Space Administration (NASA) Langley Research Center's Prediction Of Worldwide Energy Resources…". — [POWER Referencing Guide](https://power.larc.nasa.gov/docs/referencing/)
- [DOCS] The API overview defines HTTP 429 "Too Many Requests" but states no numeric limit. — [POWER API docs](https://power.larc.nasa.gov/docs/services/api/)
- [SEARCH] Rate-limit reports disagree. In 2021 the POWER team said climatology was limited to 30 requests per minute ([nasapower issue #57](https://github.com/ropensci/nasapower/issues/57)). A later Earthdata forum reply said "there is no set rate limit" but usage is monitored ([Earthdata forum](https://forum.earthdata.nasa.gov/viewtopic.php?p=15146)).

**Open-Meteo**
- [VERIFIED-LIVE, blocked here] `api.open-meteo.com`, `archive-api.open-meteo.com` and `climate-api.open-meteo.com` all returned the proxy's 403 "no rule or network setting allows this host". CORS and responses could not be checked here.
- [SEARCH] The terms say the free API may only be used for non-commercial purposes, with limits of "less than 10'000 API calls per day, 5'000 per hour and 600 per minute". The data is offered under CC BY 4.0 with attribution to Open-Meteo, and commercial use needs a paid plan. — [Open-Meteo Terms](https://open-meteo.com/en/terms); [Open-Meteo pricing](https://open-meteo.com/en/pricing); [Open-Meteo licence](https://open-meteo.com/en/licence)
- [SEARCH] The GitHub README says "if your application exceeds 10'000 requests per day, please contact us". — [open-meteo README](https://github.com/open-meteo/open-meteo/blob/main/README.md)
- [SEARCH] Only third-party sources report `Access-Control-Allow-Origin: *` and browser `fetch()` working. I found no official statement on CORS. — [dev.to article](https://dev.to/0012303/open-meteo-has-a-free-weather-api-no-key-no-signup-real-forecast-data-2nna); [API Bouncer listing](https://www.apibouncer.com/apis/1168/open-meteo)
- [SEARCH] The full Open-Meteo dataset is also on the AWS Open Data registry, an option for self-hosting or bulk use. — [AWS Registry: Open-Meteo](https://registry.opendata.aws/open-meteo/)

**IMD**
- [SEARCH] IMD's official API reference lists a 7-day city forecast, e.g. `https://api.imd.gov.in/api/v1/cityforecast?id=42182`, keyed by station ID, plus current-weather and nowcast endpoints. — [IMD API reference](https://api.imd.gov.in/public/api_reference.html); [IMD API portal](https://api.imd.gov.in/)
- [SEARCH] Access needs IP whitelisting. The request form asks for "Public IP Address (One IP at a time)", and the docs say "User has to provide their public IP so that same could be whitelisted at our end." — [IMD whitelisting form](https://city.imd.gov.in/citywx/api_request.php); [IMD API doc PDF](https://mausam.imd.gov.in/Forecast/marquee_data/API_doc.pdf)
- [SEARCH] IMD runs a "Dynamic Crop Weather Calendar" (user manual PDF) and publishes district agromet advisories as web pages, not as an open REST API. — [IMD Dynamic Crop Weather Calendar manual](https://mausam.imd.gov.in/imd_latest/contents/agromet/Calendar/UserManualDynamicCropWeatherCalender.pdf); [IMD district forecast page](https://mausam.imd.gov.in/imd_latest/contents/agromet/advisory/indiadistrictforecast.php)

### Inferences
- For the PWA's "prefill climate" button, call NASA POWER climatology directly from the browser. It gives monthly T2M and PRECTOTCORR normals for one point. Convert mm/day × days in month to mm, and sum over the season for the engine's rainfall input. It needs no key, CORS works and the licence allows commercial use. Response time was under 1 s here (`"times":{"data":0.201}`).
- Use Open-Meteo only for an optional 7-to-16-day forecast panel, and only while the app is non-commercial. Show "Weather data by Open-Meteo.com" with a CC BY 4.0 link. If the app becomes commercial, switch to POWER or a paid Open-Meteo plan.
- [UNVERIFIED, from prior knowledge] Open-Meteo endpoints worth testing:
  - forecast: `https://api.open-meteo.com/v1/forecast?latitude=10.0&longitude=76.3&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=Asia%2FKolkata`
  - ERA5/ERA5-Land history: `https://archive-api.open-meteo.com/v1/archive?...&start_date=...&end_date=...`
  - CMIP6 projections: `https://climate-api.open-meteo.com/v1/climate?...&models=...`
  - These are reportedly about 0.25° for ERA5 and 0.1° for ERA5-Land. None of this was confirmed this session.
- Cache responses in the service worker and localStorage, keyed by a rounded lat/lon (e.g. 0.1°), to stay well under any rate limit.

### Gaps
- POWER's native grid resolution (meteorology vs solar) was not confirmed from POWER docs this session. The meteorology methodology page did not return parseable text.
- Open-Meteo CORS, actual responses, and whether the CC BY 4.0 data licence lets a commercial app use the *free API* could not be checked here. The terms say no, so treat it as non-commercial only.
- No public open-data REST API from IMD was found that needs no whitelisting.

## Soil: ISRIC SoilGrids, Soil Health Card, data.gov.in

### Takeaway
SoilGrids v2.0 REST works from a browser (`Access-Control-Allow-Origin: *`, preflight OK) and needs no key. It is beta, with a fair-use limit of 5 calls per minute, and it was slow here (9–50 s per call). It returns `null` at urban or water pixels such as 10.0,76.3. Use it as an optional, cached prefill with a fallback. Pre-computing district values on the server is better. I found no Soil Health Card API; its data is on a dashboard and mirrors.

### Cited Findings
- [VERIFIED-LIVE] `GET https://rest.isric.org/soilgrids/v2.0/properties/query?lon=76.5&lat=10.5&property=phh2o&property=clay&property=sand&property=soc&depth=0-5cm&value=mean&value=Q0.05&value=Q0.95` returned 200 in 9.2 s.
  - Results: phh2o mean 53 (pH 5.3 after dividing by `d_factor` 10, Q0.05–Q0.95 4.2–6.7); clay 302 g/kg×10 → 30.2 %; sand 42.5 %; soc 395 dg/kg.
  - At 20.0,77.0 it returned pH 7.4, clay 48.8 % and sand 25.9 % in 9.6 s.
  - Units come from `unit_measure`: phh2o "pH*10" and clay "g/kg" with `d_factor` 10, `target_units` "%". — [SoilGrids REST](https://rest.isric.org/soilgrids/v2.0/properties/query?lon=76.5&lat=10.5&property=phh2o&property=clay&property=sand&property=soc&depth=0-5cm&value=mean)
- [VERIFIED-LIVE] At 10.0,76.3 the same query returned 200, but every value was `"mean":null` (no data at that pixel). That call took 49.7 s. — observed in this session
- [VERIFIED-LIVE] Response CORS headers: `access-control-allow-origin: *`; `Access-Control-Allow-Methods: GET, PUT, POST, DELETE, PATCH, OPTIONS`; `Access-Control-Max-Age: 1728000`. The OPTIONS preflight returned 204 with the same headers. — observed in this session
- [VERIFIED-LIVE] `GET https://rest.isric.org/soilgrids/v2.0/classification/query?lon=77.0&lat=20.0&number_classes=3` (WRB soil class) timed out after 90 s. — observed in this session
- [SEARCH] ISRIC's REST entry page sets the fair-use policy at 5 API calls per minute and says "The REST API v2.0 is still under active development (beta stage)". The FAQ recommends WebDAV or the web services (WCS) for anything beyond one-off queries. — [ISRIC REST entry page](https://rest.isric.org/); [SoilGrids FAQ](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_02.html)
- [SEARCH] An undated ISRIC page says "we are currently experiencing issues with the REST API for SoilGrids, and have decided to temporarily pause the service". The live calls above show it working on 2026-12-07. — [ISRIC SoilGrids page](https://www.isric.org/explore/soilgrids)
- [SEARCH] ISRIC docs (updated 2025-12-18) say the SoilGrids maps are under CC BY 4.0. Older or third-party material (a 2017 paper, a Purdue page) cites ODbL for SoilGrids250m v1. The resolution is 250 m. — [SoilGrids docs](https://docs.isric.org/globaldata/soilgrids/); [SoilGrids 2.0 paper, SOIL 7:217, 2021](https://soil.copernicus.org/articles/7/217/2021/); [Purdue SoilGrids v1 page](https://docs.rcac.purdue.edu/datasets/geospatial/SOIL_GRIDS_V1)
- [SEARCH] The Soil Health Card covers 12 parameters (N, P, K, S, Zn, Fe, Cu, Mn, B, pH, EC, OC). — [PIB release](https://pib.gov.in/PressReleasePage.aspx?PRID=2104403)
- [SEARCH] An India Data Portal mirror lists a "Soil Nutrient Analysis" dataset from the Soil Health Card scheme: village-level, yearly, last updated 26-08-2025. It points to the official dashboard `soilhealth.dac.gov.in/nutrient-dashboard` for extraction, not to an API. — [India Data Portal: Soil Health Card](https://ckandev.indiadataportal.com/dataset/soil-health-card/resource/024cf507-4281-4c89-a40e-37b5add3a4df)
- [SEARCH] data.gov.in has state/UT counts of cards issued (coverage, not nutrient values). AIKosh lists a small (~490 KB) Soil Health Card dataset. — [community.data.gov.in note](https://community.data.gov.in/?p=118527); [AIKosh SHC dataset](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html)

### Inferences
- **Mapping to the engine:**
  - pH = `phh2o/10`.
  - Texture class = USDA triangle on clay/sand/silt % (each `/10`).
  - SOC can feed a fertility hint.
  - Drainage and salinity have no direct SoilGrids property in this query. Keep them as farmer inputs.
- **Browser use:** call one point with only the needed properties, at depths 0-5cm and 5-15cm, `value=mean`. Show a spinner and give up after about 20 s. If all values are null, retry a nearby offset point (e.g. ±0.02°) or fall back to a bundled district table. The project already has SoilGrids values for 55 districts (task #72). Cache results per rounded coordinate.
- **Better for scale:** precompute SoilGrids district means server-side with WCS or WebDAV, and ship them as a static JSON table with the PWA. That avoids the 5-calls-per-minute limit and beta instability.
- **Attribution text:** "Soil data: SoilGrids 2.0, ISRIC (CC BY 4.0)".

### Gaps
- No public JSON API was confirmed for Soil Health Card farm-level data, and the licence for SHC dashboard exports was not verified.
- data.gov.in soil-nutrient resources (resource IDs, CORS) could not be tested because `api.data.gov.in` was blocked here.

## Crop calendars: FAO, ICAR/state, data.gov.in

### Takeaway
I found no documented, key-free crop-calendar REST API for India that I could verify. The FAO Crop Calendar web app covers India, with IMD as a partner. The practical path is a bundled static calendar table built from FAO, IMD, ICAR and state package-of-practice sources, plus the gridded global datasets (Sacks et al./GEMS) for sowing/harvest windows.

### Cited Findings
- [SEARCH] The FAO Crop Calendar web app is a searchable platform for planting/harvest periods, sowing rates and practices by agro-ecological zone. It covers "over 100 crops in more than 80 countries", and its partners include the India Meteorological Department. — [FAO Agritech Observatory: Crop Calendar](https://agritechobservatory.review.fao.org/crop-calendar); [FAO crop calendar sitemap](https://cropcalendar.apps.fao.org/sitemap.xml)
- [SEARCH] No API documentation was found on the cropcalendar.apps.fao.org domain. — [search summary of FAO pages](https://cropcalendar.apps.fao.org/sitemap.xml)
- [SEARCH] FAO AQUASTAT has irrigated crop calendars by sub-national zone (north, south, west, east) for India. — [AQUASTAT crop calendar](https://www.fao.org/aquastat/en/databases/crop-calendar)
- [SEARCH] The University of Minnesota GEMS Crop Calendar API gives global planting and harvest dates based on Sacks et al. (2010). — [GEMS Crop Calendar API](https://gems.umn.edu/apis/crop-calendar)
- [SEARCH] IMD publishes a Dynamic Crop Weather Calendar (user manual PDF). — [IMD manual](https://mausam.imd.gov.in/imd_latest/contents/agromet/Calendar/UserManualDynamicCropWeatherCalender.pdf)
- [SEARCH] ICAR's KRISHI repository holds crop-calendar publications. — [KRISHI record](https://krishi.icar.gov.in/jspui/handle/123456789/30952?mode=full)

### Inferences
- [UNVERIFIED] FAO has a backend at `api-cropcalendar.apps.fao.org/api/v1/...` (e.g. `/countries`). It was unreachable here (DNS failure), and I did not confirm that it exists or what its terms are. Test it from a normal network before relying on it.
- For a static PWA, the most robust design is a hand-curated `crop_calendar.json` keyed by (state or agro-climatic zone, crop, season: kharif/rabi/zaid), with sowing and harvest months. Cite FAO/ICAR/state Agriculture Department sources per row. The app can then show local calendars offline.

### Gaps
- No machine-readable, openly licensed state crop calendar for India was found on data.gov.in during this session; that host was blocked.
- The licence of FAO Crop Calendar content, and whether its API is public, were not verified.

## Mandi prices: data.gov.in Agmarknet API, eNAM

### Takeaway
The "Current Daily Price of Various Commodities from Various Markets (Mandi)" dataset on data.gov.in comes from AGMARKNET and is served through the data.gov.in API. It needs an API key, which comes free with registration, passed as the `api-key` query parameter. CORS could not be tested because `api.data.gov.in` was blocked here. Proxy it through the FastAPI server so the key is not exposed. I found no open eNAM API.

### Cited Findings
- [SEARCH] The data.gov.in dataset "Current Daily Price of Various Commodities from Various Markets (Mandi)" is generated through the AGMARKNET portal. A variety-wise daily price dataset also exists. — [data.gov.in current daily price](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi); [data.gov.in variety-wise prices](https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity)
- [SEARCH] Keys come after registering, from the "My Account" page. Requests pass `api-key`, `format=json` and `limit` as query parameters. A shared sample key exists but is "heavily rate-limited; testing only". — [datagovindia R package docs](https://econabhishek.github.io/datagovindia); [register_api_key docs](https://rdrr.io/cran/datagovindia/man/register_api_key.html)
- [SEARCH] Ashoka University's CEDA offers a cleaned Agmarknet dataset. — [CEDA Agmarknet README](https://agmarknet.ceda.ashoka.edu.in/README.html)
- [VERIFIED-LIVE, blocked here] `https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?format=json&limit=2` returned the proxy's 403. The resource ID is widely used for the daily mandi price feed, but search could not confirm it. — observed in this session

### Inferences
- [UNVERIFIED] Example request, to send from the FastAPI server only: `GET https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?api-key=$DATAGOVIN_KEY&format=json&limit=100&filters[state]=Kerala&filters[commodity]=Banana`. Confirm the resource ID and the filter field names in the dataset's API tab on data.gov.in.
- [UNVERIFIED, prior knowledge] data.gov.in content is published under the Government Open Data License – India (GODL), which permits commercial use with attribution. Confirm on the portal.
- Even if `api.data.gov.in` sends CORS headers, embedding the key in a static site exposes it. Use the server proxy and cache once a day, since prices update daily.

### Gaps
- The CORS behaviour, rate limits and maximum `limit` of api.data.gov.in were not verified.
- No public eNAM API was found; enam.gov.in was unreachable here.

## Translation: Bhashini/ULCA, AI4Bharat IndicTrans2, Sarvam

### Takeaway
IndicTrans2 model checkpoints are MIT-licensed, verified in the repo LICENSE and README. All 12 app languages are covered (22 scheduled languages plus English), and distilled 200M En↔Indic models are small enough for a small server. Use it offline to pre-translate the app's UI strings and advice templates. Do not translate live in the browser. Bhashini needs registration and API keys, and its terms reportedly limit commercial use without approval. Sarvam's open weights carry mixed licences.

### Cited Findings
- [DOCS] The IndicTrans2 repo LICENSE is MIT. The README's licence table says: model checkpoints MIT; BPCC-H-Wiki/H-Daily seed corpora CC-BY-4.0; IN22 test set CC-BY-4.0; mined corpora and back-translation data CC0. — [IndicTrans2 LICENSE](https://raw.githubusercontent.com/AI4Bharat/IndicTrans2/main/LICENSE); [IndicTrans2 README](https://raw.githubusercontent.com/AI4Bharat/IndicTrans2/main/README.md)
- [DOCS] The README says IndicTrans2 "supports high-quality translations across all the 22 scheduled Indic languages". Checkpoints:
  - Base: `ai4bharat/indictrans2-en-indic-1B`, `indictrans2-indic-en-1B`, `indictrans2-indic-indic-1B`.
  - Distilled: `indictrans2-en-indic-dist-200M`, `indictrans2-indic-en-dist-200M`, `indictrans2-indic-indic-dist-320M`.
  - Fairseq and Hugging Face formats are both available.
  - — [IndicTrans2 README](https://raw.githubusercontent.com/AI4Bharat/IndicTrans2/main/README.md)
- [SEARCH] AIKosh lists IndicTrans2 En-Indic at 1.1B parameters under MIT. — [AIKosh IndicTrans2 1.1B](https://aikosh.indiaai.gov.in/home/models/details/aibharat_indictrans2_en_indic_1_1b.html)
- [SEARCH] The Hugging Face page for the 200M distilled model is tagged MIT and is gated (log in and accept conditions). — [HF indictrans2-en-indic-dist-200M](https://huggingface.co/ai4bharat/indictrans2-en-indic-dist-200M)
- [SEARCH] Bhashini onboarding: register on the ULCA portal, verify email, log in and create API keys. Pipeline config calls use `userID` and `ulcaApiKey` headers against the meity-auth ULCA host. Compute calls go to `dhruva-api.bhashini.gov.in`. Newer quickstarts reportedly use an inference key in the `Authorization` header. — [Bhashini onboarding](https://bhashini.gitbook.io/bhashini-apis/pre-requisites-and-onboarding); [Bhashini API overview](https://bhashini.gitbook.io/bhashini-apis/); [Glific Bhashini ASR guide](https://glific.github.io/docs/docs/Integrations/Bhashini%20ASR)
- [SEARCH] Bhashini's terms: one secondary blog says they allow public-interest, research and education use but prohibit unauthorised commercial use without prior written approval. Bhashini docs reportedly say production or paid use needs contact about paid API versions. I did not see the Terms of Use text itself. — [productgrowth.in blog (secondary)](https://productgrowth.in/insights/ai-ml/bhashini-api-integration-guide-indian-languages/)
- [SEARCH] Sarvam licences:
  - sarvam-translate (Gemma3-4B-IT based, 22 languages) is open-weights; AIKosh tags it GPL-3.0.
  - Sarvam 30B and 105B LLMs are Apache 2.0.
  - Sarvam-1 is listed as Sarvam non-commercial on HF but CC BY-SA 4.0 on AIKosh, a conflict.
  - Sarvam-2B is non-commercial/research only.
  - No open weights were found for the Bulbul TTS model, which is API-only.
  - — [HF sarvam-translate](https://huggingface.co/sarvamai/sarvam-translate); [AIKosh sarvam-translate](https://aikosh.indiaai.gov.in/home/models/details/sarvamtranslate.html); [OpenSourceForU on 30B/105B](https://www.opensourceforu.com/?p=97113); [HF sarvam-1](https://huggingface.co/sarvamai/sarvam-1); [Maginative on Sarvam-2B](https://www.maginative.com/article/sarvam-ai-launches-open-weights-sarvam-2b-model-and-suite-of-ai-products-for-indian-languages/)

### Inferences
- Recommended workflow: at build time, run `indictrans2-en-indic-dist-200M` (MIT) on the FastAPI host or a dev machine over the English locale file. Have a native speaker review agricultural terms, then commit the 11 locale JSONs. Runtime cost is zero, and the static PWA keeps working offline.
- Translating free-text advice live would need the FastAPI server to host the 200M model (CPU inference is feasible but slow per request) or a Bhashini key kept server-side. Neither should be called from the browser, because a browser call would expose the key.
- Avoid sarvam-translate if GPL-3.0 obligations are unwanted, and confirm the licence on its HF card first.

### Gaps
- Bhashini's current Terms of Use text, rate limits and CORS were not verified; the Bhashini hosts were unreachable here.
- Exact disk and RAM needs of the 200M distilled checkpoint were not measured, because huggingface.co was blocked here.

## Text-to-speech: AI4Bharat Indic-TTS, IndicF5, Indic Parler-TTS, browser speechSynthesis, eSpeak NG

### Takeaway
- **Browser:** `speechSynthesis` costs nothing, but Indian-language voice availability on Android Chrome is device-dependent, and Chrome on Android may report languages rather than installed voices. Always set `utterance.lang` and offer a fallback.
- **Self-hosting:** AI4Bharat Indic-TTS code is MIT and its checkpoints cover 9 of the 12 app languages. Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Odia and Assamese are covered, plus Hindi. Punjabi and English are not. IndicF5 is MIT (gated, with a no-unauthorised-voice-cloning condition) and covers 11 Indian languages including Punjabi. Indic Parler-TTS is tagged Apache-2.0 on HF.
- **eSpeak NG:** covers all 11 Indian app languages but is GPL-3.0 and robotic-sounding.

### Cited Findings
- [DOCS] The Indic-TTS repo LICENSE.txt is MIT ("Copyright (c) 2023 AI4Bhārat"). The README says it open-sources TTS models for 13 languages: "Assamese, Bengali, Bodo, Gujarati, Hindi, Kannada, Malayalam, Manipuri, Marathi, Odia, Rajasthani, Tamil and Telugu". The models are FastPitch + HiFi-GAN V1, and checkpoints are at the GitHub release `v1-checkpoints-release`. — [Indic-TTS LICENSE.txt](https://raw.githubusercontent.com/AI4Bharat/Indic-TTS/master/LICENSE.txt); [Indic-TTS README](https://raw.githubusercontent.com/AI4Bharat/Indic-TTS/master/README.md)
- [DOCS] The IndicF5 README says it supports 11 Indian languages: "Assamese, Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu". There is no LICENSE file in the GitHub repo (404). — [IndicF5 README](https://raw.githubusercontent.com/AI4Bharat/IndicF5/main/README.md)
- [SEARCH] The IndicF5 HF page shows "License: mit" and is gated. A derived README states that users "agree to only clone voices for which they have explicit permission". A community thread asking about commercial use had no official answer. — [HF IndicF5](https://huggingface.co/ai4bharat/IndicF5); [AIKosh IndicF5](https://aikosh.indiaai.gov.in/home/models/details/aibharat_indicf5.html); [HF discussion](https://huggingface.co/ai4bharat/IndicF5/discussions/3)
- [SEARCH] Indic Parler-TTS: the HF card says apache-2.0, while AIKosh lists MIT, a conflict. The current card lists 21 languages including English. Older cards and the pretrained variant say 18, and an arXiv paper mentions 24. The model is reportedly gated. — [HF indic-parler-tts](https://huggingface.co/ai4bharat/indic-parler-tts); [AIKosh Indic Parler-TTS](https://aikosh.indiaai.gov.in/home/models/details/ai4bharat_indic_parler_tts_text_to_speech_model.html); [arXiv 2505.18609](https://arxiv.org/html/2505.18609v2)
- [DOCS] eSpeak NG is GPL-3.0 (COPYING). Its `docs/languages.md` lists Assamese (as), Bengali (bn), Gujarati (gu), Hindi (hi), Kannada (kn), Malayalam (ml), Marathi (mr), Oriya (or), Punjabi (pa), Tamil (ta) and Telugu (te). — [eSpeak NG COPYING](https://raw.githubusercontent.com/espeak-ng/espeak-ng/master/COPYING); [eSpeak NG languages.md](https://raw.githubusercontent.com/espeak-ng/espeak-ng/master/docs/languages.md)
- [SEARCH] Readium's Web Speech notes say Chrome on Android "doesn't return the list of voices available to the users, instead it returns an unfiltered list of languages/regions". They also say vanilla Android has high-quality voices covering 67 languages/regions as of April 2024. — [Readium: SpeechSynthesis in browsers and OSes](https://readium.org/speech/docs/WebSpeech.html)
- [SEARCH] The Android Developers Blog (Sept 2022) lists HI-IN among upgraded TTS speaker languages. — [Android Developers Blog](https://android-developers.googleblog.com/2022/09/listen-to-our-major-text-to-speech-upgrades-for-64-bit-devices.html)
- [SEARCH] MDN documents `SpeechSynthesis.getVoices()`. Voices load asynchronously (the `voiceschanged` event). — [MDN getVoices](https://developer.mozilla.org/docs/Web/API/SpeechSynthesis/getVoices)

### Inferences
- **Coverage table for the 12 app languages:**

  | Option | Covers | Missing |
  |---|---|---|
  | Indic-TTS (MIT) | hi, te, ta, kn, ml, bn, mr, gu, or, as | en, pa |
  | IndicF5 (MIT, gated) | all 11 Indic languages | en |
  | Indic Parler-TTS (Apache-2.0 per HF, gated) | 21 languages per its card | — |
  | eSpeak NG (GPL-3.0) | all 11 Indic languages, plus English | — |
  | Browser speechSynthesis | whatever Google TTS voice data is installed on the phone | varies by device |

- **Best design for a static PWA:**
  1. Try `speechSynthesis` with `utterance.lang = 'te-IN'` etc. Some Android builds report languages without a voice, so detect `onerror` or speech that never starts.
  2. Fall back to pre-rendered MP3/Opus clips for the fixed UI phrases and advice templates. Generate them offline with Indic-TTS/IndicF5 and cache them in the service worker.
  3. Optionally run a server `/tts` endpoint on FastAPI backed by Indic-TTS.
- Prefer Indic-TTS (MIT, non-gated GitHub release) for production audio. If IndicF5 is used, use only its stock reference voices or voices recorded with consent, because of the voice-cloning condition.
- eSpeak NG (or its WASM builds) could be an offline last resort, but GPL-3.0 affects distribution if bundled. Run it server-side, not bundled in the PWA, to keep licensing simple.

### Gaps
- Real `getVoices()` output on current Android Chrome for ta-IN, te-IN, kn-IN, ml-IN, gu-IN, pa-IN, or-IN and as-IN was not measured; it needs a physical device test.
- The gated conditions on IndicF5 and Indic Parler-TTS (beyond the licence tags) were not readable, because huggingface.co was blocked here.

## Geolocation to district: boundary datasets and reverse geocoding

### Takeaway
For a static PWA, do point-in-polygon on the device against a simplified DataMeet district boundary file. It is CC BY 4.0 (verified in the repo README) and served by raw.githubusercontent.com with `Access-Control-Allow-Origin: *`. This needs no network call per tap and no keys. Use public Nominatim only as an occasional fallback: it allows at most 1 request per second summed across all of the app's users and requires an identifying User-Agent or Referer.

### Cited Findings
- [DOCS] The DataMeet maps README says: "Unless explicitly stated, all datasets in this repository is shared under CC BY 4.0 license". It asks for attribution of the form "*India boundaries by DataMeet India community (CC BY 4.0)*" with links. The data is Shapefile, and the README suggests converting with `ogr2ogr -f GeoJSON` or mapshaper. — [DataMeet maps README](https://raw.githubusercontent.com/datameet/maps/master/README.md)
- [VERIFIED-LIVE] `Districts/Census_2011/2011_Dist.shp` exists (10.2 MB, `access-control-allow-origin: *`), as do `2011_Dist.dbf` (55 KB), `Country/india-composite.geojson` (10.8 MB) and `States/Admin2.shp` (17.1 MB). — [2011_Dist.shp](https://raw.githubusercontent.com/datameet/maps/master/Districts/Census_2011/2011_Dist.shp); [india-composite.geojson](https://raw.githubusercontent.com/datameet/maps/master/Country/india-composite.geojson)
- [SEARCH] The Nominatim usage policy, summarised on the OSM Wiki, allows an absolute maximum of 1 request per second for the whole application, summed over all its users. Apps must identify themselves with a valid HTTP Referer or User-Agent (stock library UAs do not count), and bulk geocoding is discouraged. — [Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/); [OSM Wiki: Nominatim](https://wiki.openstreetmap.org/wiki/Nominatim); [OSM help: referers and user agents](https://help.openstreetmap.org/questions/74205/nominatim-usage-policy-http-referers-and-user-agents)
- [VERIFIED-LIVE, blocked here] `https://nominatim.openstreetmap.org/reverse?lat=10.0&lon=76.3&format=jsonv2&zoom=10` returned the proxy's 403, so CORS was not tested.

### Inferences
- **Pipeline:**
  1. Run `mapshaper 2011_Dist.shp -simplify 2% -o format=geojson precision=0.001` (or similar) to get a district GeoJSON of roughly 1 MB or less. Exact size is untested.
  2. Ship it in the PWA cache.
  3. Find the district with point-in-polygon in JS (e.g. ray casting or turf.js `booleanPointInPolygon`).
  4. Map the district to the bundled soil, climate and calendar tables.
- Census 2011 districts are out of date: many districts have been created since. Either use the newer "Admin2" layer, after checking its vintage and licence, or map new districts to their 2011 parent for lookup purposes.
- If Nominatim is used from the browser, debounce it and call it only on an explicit tap, never for autocomplete. Cache results, and credit "© OpenStreetMap contributors" (ODbL). For a growing user base, self-host Nominatim or Photon instead.
- India's official boundary depiction is legally sensitive. Show the district *name* only and do not render the boundary map, or use Survey of India-compliant boundaries if a map is displayed. This is an inference; legal requirements were not researched here.

### Gaps
- The vintage and licence of DataMeet `States/Admin2.shp` and of any post-2011 district layer were not verified.
- Nominatim's CORS headers and the exact current policy text were not fetched (blocked here).
- Simplified file size and point-in-polygon accuracy near district borders were not measured.
