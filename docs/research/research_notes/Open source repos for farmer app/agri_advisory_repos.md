# Open-source agriculture and farmer-advisory repositories a small Indian crop-advice PWA could reuse

Method and limits (read first):
- Repository existence and last-commit date were confirmed by a shallow, blob-less `git clone` of each repo's default branch (run 2026-12-07). The licence was read from the LICENSE file in that clone (plus R `DESCRIPTION` / `composer.json` where relevant). Each repo below is cited by its GitHub URL. "Last commit" means the newest commit on the default branch, not releases or issues.
- `gh api repos/...` and `api.github.com` were refused in this session (HTTP 403, "GitHub access to this repository is not enabled for this session"), so **star counts and the GitHub "archived" flag could not be read** except where the README states it. huggingface.co, cran.r-project.org, farm.bot and digitalpublicgoods.net did not resolve from this session, so licences for Hugging Face models/datasets come from web-search snippets only and are marked as such.
- Three repo names I guessed did not exist: `digitalgreenorg/farmer-chat`, `our-sci/surveystack`, `OpenTEAM-ag/surveystack`. No repos are listed below that were not confirmed, except where marked UNVERIFIED.

## 1. Crop recommendation / suitability repos (EcoCrop-based and related)

### Takeaway
The EcoCrop implementations that exist are R (Recocrop, dismo; both GPL-3.0-or-later) and one Python UK research code (OpenCLIM/ecocrop, Open Government Licence v3 with the full FAO EcoCrop CSV). For an MIT project, copy nothing from the GPL R packages. Use them only as a reference to check our envelope logic. The OpenCLIM CSV and PyAEZ (MIT, FAO/AIT) are the permissively licensed pieces. Kaggle-style recommenders such as Harvestify are GPL-3.0 and use unvalidated data. Their only use to us is as a warning: their own disclaimer is the kind of honesty we already practise.

### Cited Findings
- **cropmodels/Recocrop** (R package "Recocrop", implements the EcoCrop algorithm). Confirmed to exist, with the last commit on 2026-08-01. Licence is `GPL (>=3)` per DESCRIPTION, i.e. SPDX `GPL-3.0-or-later`. DESCRIPTION in git still says Version 0.4-0, dated 2021-05-04. The code is C++ via Rcpp plus R. It is installed from `cropmodels.r-universe.dev` — [GitHub](https://github.com/cropmodels/Recocrop); [CRAN refman](https://cran.r-project.org/web/packages/Recocrop/refman/Recocrop.html)
  - Its bundled parameters (`inst/parameters/ecocrop.rds`) are "Default ecocrop parameters for 1710 taxa… derived from values that used to be available on the website of the FAO… User beware: These parameters are expert opinion and not necessarily optimal" — [Recocrop man/parameters.Rd](https://github.com/cropmodels/Recocrop/blob/master/man/parameters.Rd)
  - Recocrop derives values that differ from the raw FAO numbers. Monthly precipitation limits are annual limits divided by (growth duration in months + 1). Duration is GMIN plus one month (the docs give maize GMIN = 65 days and GMAX = 365). The killing-temperature thresholds are KTMP−1 and KTMP+1 — [Recocrop man/parameters.Rd](https://github.com/cropmodels/Recocrop/blob/master/man/parameters.Rd)
- **rspatial/dismo** (it contains the older `ecocrop()` function). It exists, with the last commit on 2024-11-24 (v1.3-15). Licence is `GPL (>=3)`. The language is R — [GitHub](https://github.com/rspatial/dismo)
- **OpenCLIM/ecocrop** (Python EcoCrop climatic suitability on gridded netCDF climate data). It exists, with the last commit on 2026-01-30. There is no LICENSE file. The README says the code is "available under the terms of the Open Government Licence" v3 and asks users to cite the repo. It ships "the full FAO EcoCrop database… as EcoCrop_DB.csv" and a trimmed `EcoCrop_DB_secondtrim.csv`. It scores temperature and precipitation out of 100 and takes the lower of the two, for "un-irrigated crops grown outside". Soils, pests and diseases are not modelled — [GitHub README](https://github.com/OpenCLIM/ecocrop)
- **gicait/PyAEZ** (Python Agro-Ecological Zoning, the GAEZ methodology). It exists, with the last commit on 2026-02-10. Licence is `MIT`, "Copyright (c) 2023 GIC-AIT, Copyright (c) 2023 FAO-UN". It is on PyPI as `PyAEZ` — [GitHub](https://github.com/gicait/PyAEZ); [PyPI](https://pypi.org/project/pyaez/)
- **FAO EcoCrop data terms.** I found no EcoCrop-specific licence. FAO says that from 1 July 2024 its statistical databases are CC BY 4.0, "except for some databases made available under more restrictive terms". It is not confirmed whether EcoCrop is covered. The GAEZ v3.0 user agreement is personal and non-transferable and requires a "FAO/IIASA, 2011" citation — [FAO DB terms](https://www.fao.org/contact-us/terms/db-terms-of-use); [GAEZ v3 User Agreement](https://www.fao.org/fileadmin/user_upload/gaez/docs/User_Agreement_and_Disclaimer_EN.pdf); [FAO EcoCrop page](https://www.fao.org/land-water/resources/tools/databases/ecocrop/en)
- **Gladiator07/Harvestify** (Flask "crop recommendation + fertilizer + disease" demo). It exists, with the last commit on 2023-05-16. Licence is `GPL-3.0`. Its README disclaimer reads: "This is a POC… The data used here comes up with no guarantee… don't use it for making farming decisions" — [GitHub](https://github.com/Gladiator07/Harvestify)
- Crop-model engines that could later replace or support the envelopes, all confirmed:
  - **aquacropos/aquacrop** (AquaCrop-OSPy, the FAO water-productivity model in Python). `Apache-2.0`, last commit 2026-11-16 — [GitHub](https://github.com/aquacropos/aquacrop)
  - **ajwdewit/pcse** (WOFOST/LINTUL in Python). The LICENSE says "EUPL, Version 1.1 or – as soon they will be approved… subsequent versions", i.e. `EUPL-1.1+`. Last commit 2026-11-19 — [GitHub](https://github.com/ajwdewit/pcse)
  - **DSSAT/dssat-csm-os** (DSSAT crop models, Fortran). `BSD-3-Clause`, last commit 2026-10-02 — [GitHub](https://github.com/DSSAT/dssat-csm-os)

### Inferences
- **Reuse:** the algorithm, not the code. Our Python engine already reimplements EcoCrop-style envelopes. Recocrop and dismo are the reference implementations to **test against**: run them side by side in a separate, non-distributed R script and compare tiers for a sample of crops and districts. Running GPL software for testing does not make our code GPL, provided we do not copy or link it into the shipped app.
- **Data provenance:** for crop envelopes, take parameters from the FAO EcoCrop CSV (e.g. OpenCLIM's `EcoCrop_DB.csv`, which is under OGL v3, a permissive, attribution-only licence compatible with MIT) and cite FAO. Do not lift Recocrop's `ecocrop.rds`. Those values are transformed (monthly precipitation, duration = GMIN+1 month, KTMP±1) and sit inside a GPL package. If we copy them we also inherit the transformations without documenting them.
- Recocrop's own warning that the parameters "are expert opinion and not necessarily optimal" is a quotable, sourced basis for our "not validated" banner.
- The PyAEZ MIT code could be vendored for GAEZ-style length-of-growing-period or thermal-zone calculations if we add them later. The pcse EUPL licence is weak copyleft, so keep it as an optional dependency and do not vendor it. AquaCrop (Apache-2.0) and DSSAT (BSD-3) are permissive, but they need daily weather and soil inputs we do not yet have.
- Do not reuse Harvestify or other Kaggle crop recommenders. They are GPL, they rely on the synthetic "Crop_recommendation.csv"-style data, and they give no reasons.

### Gaps
- Could not read CRAN (host blocked) to confirm Recocrop's current CRAN version and date. Git DESCRIPTION still says 0.4-0 (2021).
- The licence of the FAO EcoCrop database itself is not stated in any source found. OpenCLIM's redistribution under OGL does not by itself relicense FAO data.
- No India-specific open crop-suitability repo (e.g. from ICAR/NBSS&LUP) was found.

## 2. Farmer advisory and farm-management platforms

### Takeaway
None of these can be dropped into an MIT, no-build PWA. farmOS (GPL-2.0-or-later), LiteFarm (GPL-3.0) and Field Kit (GPL-3.0) are copyleft. OpenFarm (MIT) is shut down and archived. FarmStack has no clear root licence file. Jugalbandi is deprecated. The useful pieces are permissive: AgStack/OpenAgri services (Apache-2.0), JB-Manager (Apache-2.0), Gooey server (Apache-2.0) and Sunbird portal (MIT). Even these we would mostly mine for patterns, not code. Digital Green's Farmer.Chat code was not found as a public repo. Its open outputs are datasets on Hugging Face.

### Cited Findings
- **farmOS/farmOS.** Last commit 2026-12-03 (actively maintained). `GPL-2.0-or-later` (composer.json). Drupal/PHP — [GitHub](https://github.com/farmOS/farmOS)
- **farmOS/field-kit** (offline-first field companion app). `GPL-3.0`. Last commit 2023-12-06, so it looks dormant — [GitHub](https://github.com/farmOS/field-kit)
- **LiteFarmOrg/LiteFarm.** Last commit 2026-12-03 (active). `GPL-3.0` (LICENSE text "GNU GENERAL PUBLIC LICENSE Version 3"). Node/React. The README says it is "deployed in Canada, the USA, and Latin America" and was "developed with farmers at the center of the design process… with accessibility and approachability in mind" — [GitHub](https://github.com/LiteFarmOrg/LiteFarm)
- **openfarmcc/OpenFarm.** `MIT`. Last commit 2025-04-21. README: "The OpenFarm servers were shutdown in April of 2025… we have decided to shutdown the servers indefinitely and publicly archive this GitHub repository" — [GitHub](https://github.com/openfarmcc/OpenFarm); [FarmBot blog](https://farm.bot/blogs/news/sunsetting-openfarm)
- **FarmBot/Farmbot-Web-App.** `MIT`, last commit 2026-09-17. FarmBot says it copied the crop information it had icons for into its own app when OpenFarm shut — [GitHub](https://github.com/FarmBot/Farmbot-Web-App); [FarmBot blog](https://farm.bot/blogs/news/sunsetting-openfarm)
- **usetania/tania-core** (Go/Vue farm management). `Apache-2.0`. Last commit 2021-05-25, so it is dormant — [GitHub](https://github.com/usetania/tania-core)
- **Ekylibre/ekylibre** (French farm ERP). `AGPL-3.0`, last commit 2026-03-28 — [GitHub](https://github.com/Ekylibre/ekylibre)
- **DickinsonCollege/FarmData2** (farmOS-based teaching project). Licensed as a "Free Cultural Work", with multiple licences listed in a `licenses/` directory. Last commit 2026-01-10 — [GitHub](https://github.com/DickinsonCollege/FarmData2)
- **AgStack (Linux Foundation).** The org exists — [GitHub org](https://github.com/agstack). Repos confirmed:
  - `agstack/OpenAgri-FarmCalendar`. LICENSE file is `Apache-2.0`. Last commit 2026-10-30. The openagri-eu fork's last commit is 2026-12-06 — [GitHub](https://github.com/agstack/OpenAgri-FarmCalendar); [openagri-eu fork](https://github.com/openagri-eu/OpenAgri-FarmCalendar)
  - `agstack/OpenAgri-WeatherService`. LICENSE file is `Apache-2.0`, **but the README badge says "License: EUPL-1.2"** (an internal inconsistency). Last commit 2026-08-06. Some features need a user-supplied OpenWeatherMap API key — [GitHub](https://github.com/agstack/OpenAgri-WeatherService)
  - `agstack/asset-registry` (field-boundary WKT polygon → 256-bit "GeoID" registration API). No LICENSE file at root. Last commit 2026-05-15 — [GitHub](https://github.com/agstack/asset-registry)
  - The OpenAgri (EU) project and AgStack are merging tools under an AI-native framework called "Pancake", which is still in development — [Linux Foundation press](https://linuxfoundation.org/press/openagri-project-and-agstack-foundation-join-forces-to-revolutionize-digital-farming-for-the-ai-era-launch-pancake-to-unify-open-source-tools-in-an-ai-native-framework)
- **Digital Green:**
  - `digitalgreenorg/farmstack`. Exists, last commit 2024-03-04. Contains backend/, frontend/ and installer/. **No root LICENSE file.** Only `installer/LICENSE` (Apache-2.0) was found — [GitHub](https://github.com/digitalgreenorg/farmstack)
  - `digitalgreenorg/datahub-api` (FarmStack API). Last commit 2025-02-04, no LICENSE file. The README states only that FarmStack "is an openly licensed digital solution… recognized as a Digital Public Good… anyone can use FarmStack without any license payments" — [GitHub](https://github.com/digitalgreenorg/datahub-api)
  - Farmer.Chat: O'Reilly says Farmer.Chat and FarmStack are open source, and the IDB open-source catalogue lists Farmer-Chat. **No public Farmer.Chat code repository was found.** — [O'Reilly](https://oreilly.com/radar/generative-ai-for-farming); [IDB catalogue](https://knowledge.iadb.org/en/code-development/open-source-solutions/farmerchat); [Farmer.Chat docs](https://farmer-chat.readthedocs.io)
  - Digital Green's FarmerChat page links to an open dataset of 1.4M farmer questions with FarmerChat-generated answers, and to open ASR benchmarks — [Digital Green](https://www.digitalgreen.org/farmerchat). Search snippets show the HF datasets `DigiGreen/Kenya_Agri_queries` and `DigiGreen/AgricultureVideosQnA2` (includes `Hindi_videos_QnA.xlsx`) tagged Apache-2.0. **UNVERIFIED**: huggingface.co was unreachable — [HF Kenya_Agri_queries](https://huggingface.co/datasets/DigiGreen/Kenya_Agri_queries/blob/main/20001-30000.csv); [HF AgricultureVideosQnA2](https://huggingface.co/datasets/DigiGreen/AgricultureVideosQnA2/discussions)
  - A paper on fine-tuning agri advisory LLMs links `DigiGreen/human_curated_qa_dataset` (expert-verified Q&A). Licence not seen — [arXiv 2603.03294](https://arxiv.org/html/2603.03294v1)
- **GooeyAI/gooey-server** (the low-code AI workflow server Farmer.Chat was reported built on). `Apache-2.0`, last commit 2026-12-03 — [GitHub](https://github.com/GooeyAI/gooey-server)
- **OpenNyAI/Jugalbandi** (WhatsApp/RAG bot services used for Indian govt-scheme and Kisan bots). Last commit 2024-03-04, **no LICENSE file**. README: "This repository is now deprecated… For production-grade deployments, please refer to… Jugalbandi Manager" — [GitHub](https://github.com/OpenNyAI/Jugalbandi)
- **OpenNyAI/JB-Manager.** `Apache-2.0`, last commit 2025-04-15 — [GitHub](https://github.com/OpenNyAI/JB-Manager)
- **Sunbird-Ed/SunbirdEd-portal** (EkStep/Sunbird learning platform portal, Angular). `MIT`, last commit 2025-12-16 — [GitHub](https://github.com/Sunbird-Ed/SunbirdEd-portal)
- **Open Agri Network / Beckn:**
  - UKI ("Open Agri Network") calls itself a Beckn-based, community-led network, "not a single application or service" — [UKI site](https://uki.becknprotocol.io/)
  - MahaVISTAAR is the first OpenAgriNet pilot (Maharashtra) — [YourStory](https://yourstory.com/2026/03/digital-public-infrastructure-open-networkai-next-phase-of-agritech); [AIM](https://analyticsindiamag.com/it-services/ai-open-network-vistaar-data-silos-unify-indian-farmers)
  - The Beckn spec repo `beckn/protocol-specifications` exists (LICENSE.md present, licence text not read). Last commit 2025-07-03 — [GitHub](https://github.com/beckn/protocol-specifications)
- **OpenTEAM / SurveyStack.** Described as an open-source ecosystem (Stonyfield, USDA LandPKS and partners). **No repo or licence confirmed**: two guessed GitHub paths do not exist — [Proofing Future interview](https://proofingfuture.eu/2022/02/22/openteam/); [OSE wiki](https://wiki.opensourceecology.org/wiki/OpenTEAM)
- **ICAR/KVK and "Kisan" apps.** ICAR's KISAAN app integrates 100+ ICAR apps and is built in 12 Indian languages. ICAR's gallery lists 338 apps. The KRISHI repository listing carries an "all rights reserved, unless otherwise indicated" notice. **No ICAR app source code was found** — [ICAR mobile app policy PDF](https://icar.org.in/sites/default/files/Circulars/Mobile_App_Final_REVISED_pdf%20%281%29.pdf); [KRISHI](https://krishi.icar.gov.in/jspui/handle/123456789/23478). mKisan publishes APK downloads only — [mKisan](https://mkisan.gov.in/Home/Downloads)

### Inferences
- **Must not copy code** from farmOS, Field Kit, LiteFarm (GPL), Ekylibre (AGPL) or Harvestify (GPL) into an MIT repo. Reading them for UX ideas is fine.
- **Can reuse (permissive):** OpenFarm (MIT, archived) for crop-page schema ideas and growing-guide structure. Its servers are down, though, so any data must come from the repo itself, and much of it was user-contributed and temperate-garden oriented. FarmBot Web App (MIT) for icon-per-crop patterns. JB-Manager and Gooey (Apache-2.0) if we ever add a WhatsApp or voice channel. Sunbird portal (MIT) for i18n patterns, though it is Angular, so only patterns transfer to our no-build ES modules. Keep Apache-2.0 NOTICE files if any code is vendored.
- **OpenAgri-WeatherService** licence is ambiguous (LICENSE Apache-2.0 vs README EUPL-1.2). Treat it as "check before vendoring". Its weather → agricultural-indicator → calendar-alert pattern is directly relevant to an agromet card.
- **FarmStack and Jugalbandi** have no top-level licence file. Without an explicit licence, default copyright applies, so do not vendor their code. "Digital Public Good" status is not a licence grant.
- The Digital Green Q&A datasets (if Apache-2.0 as tagged) are the most valuable advisory **content** source for testing our explanations against real farmer questions, Hindi included. They are LLM-generated answers, though, not validated advice, so they are good for coverage tests, not as ground truth.
- AgStack asset-registry GeoIDs could later identify farmer plots without storing names. There is no licence, and it needs a login to agstack.org, so wait.

### Gaps
- Star counts and the formal GitHub "archived" flag could not be read (API blocked). OpenFarm's archive is stated in its README.
- No public Farmer.Chat source repo was found. Whether Digital Green has published it under another name remains unknown.
- The Beckn spec licence text and the OpenTEAM/SurveyStack repos were not confirmed.
- No open-source "Plantix-like" Indian app codebase was found in this pass.

## 3. Soil Health Card, pest/disease identification models and datasets

### Takeaway
No open Soil Health Card parser repo was found. SHC data exists as aggregated open datasets (data.gov.in, India Data Portal, AIKosh). For disease ID, PlantDoc (CC BY 4.0) is commercially safe with attribution. PlantVillage's own metadata says CC BY-SA 3.0 (ShareAlike), and its lab-background images generalise poorly to field photos. KissanAI's Dhenu models carry Llama or Qwen community licences, not OSI licences.

### Cited Findings
- **Soil Health Card.** The portal (soilhealth.dac.gov.in) is built by NIC. Open SHC data appears on the India Data Portal (CKAN) and AIKosh (a dataset from about 5 crore samples). data.gov.in has a State/UT-wise count of cards issued for 2019-20 to 2023-24. **No GitHub SHC scraper or parser was found** — [India Data Portal](https://ckandev.indiadataportal.com/dataset/soil-health-card); [AIKosh SHC](https://aikosh.indiaai.gov.in/home/datasets/details/shc_dataset.html); [data.gov.in](https://data.gov.in/resource/stateut-wise-number-soil-health-cards-issued-farmers-country-under-soil-health-card-shc); [informaticsweb NIC PDF](https://informaticsweb.nic.in/sites/default/files/soilhealthcard.pdf)
- **spMohanty/PlantVillage-Dataset.** Last commit 2026-02-05 (recently refreshed, with an HF loader). 54,306 images, 14 crops, 26 diseases. **No LICENSE file.** `README_HF.md` metadata says `license: cc-by-sa-3.0`. The README recommends `huggingface.co/datasets/mohanty/PlantVillage` — [GitHub](https://github.com/spMohanty/PlantVillage-Dataset)
- **pratikkayal/PlantDoc-Dataset** (field images for classification). `CC-BY-4.0` (LICENSE.txt "Attribution 4.0 International"). Last commit 2021-05-02 — [GitHub](https://github.com/pratikkayal/PlantDoc-Dataset)
- **pratikkayal/PlantDoc-Object-Detection-Dataset.** `CC-BY-4.0`, last commit 2022-02-21 — [GitHub](https://github.com/pratikkayal/PlantDoc-Object-Detection-Dataset)
- **KissanAI Dhenu (Hugging Face).** Licences follow the base model: Llama 3 / Llama 3.2 Community licences for the Dhenu/Dhenu2 LLMs. Dhenu-vision-lora is tagged apache-2.0, but its card names the Qwen-VL-chat licence, a conflict. AIKosh lists a different (Llama 2) licence for Dhenu2-8B. **UNVERIFIED directly** (HF unreachable) — [HF Dhenu2 1B](https://huggingface.co/KissanAI/Dhenu2-In-Llama3.2-1B-Instruct); [HF Dhenu-vision-lora](https://huggingface.co/KissanAI/Dhenu-vision-lora-0.1); [AIKosh Dhenu2](https://aikosh.indiaai.gov.in/home/models/details/dhenu2_in_llama3_8b_instruct.html)

### Inferences
- An SHC feature should be **manual entry of the card values** (pH, EC, OC, N, P, K, S, Zn, Fe, Cu, Mn, B), with icons, rather than scraping the portal. Check the portal's terms first. The aggregated SHC datasets can supply district default ranges, with attribution under the dataset's stated licence (likely GODL-India; confirm per record).
- For any future photo-diagnosis feature, PlantDoc (CC BY 4.0) is the safe training and eval set for an MIT app with attribution. PlantVillage's CC BY-SA 3.0 means redistributing the images or derived datasets must be ShareAlike. Whether trained weights are "adaptations" is legally unsettled, so keep PlantVillage-trained weights out of the MIT repo or license them separately. Either way, field accuracy from lab images is a known weakness, so it does not fit our "honest, not validated" stance without a clear warning.
- Dhenu models are not OSI-licensed and are large. They are not suitable for an offline PWA.

### Gaps
- Exact licence tag of the data.gov.in / India Data Portal SHC records not read (pages not fetched).
- No open, India-trained, field-validated pest/disease model with a clear licence was found.

## 4. Mandi (market) price repos using Agmarknet / data.gov.in

### Takeaway
Use the official data.gov.in "Current Daily Price of Various Commodities from Various Markets (Mandi)" API under GODL-India (commercial use allowed, attribution required). The MIT `datagovindia` Python client is the cleanest reusable code. The old Agmarknet scrape repos are frozen snapshots. Ashoka CEDA offers a cleaned Agmarknet dataset.

### Cited Findings
- **data.gov.in mandi resource** — [data.gov.in](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi). GODL-India "allows users to consume datasets… for commercial as well as non-commercial purposes". The licence on each dataset record governs, and attribution is required — [Wikipedia: NDSAP/GODL](https://en.wikipedia.org/wiki/National_Data_Sharing_and_Accessibility_Policy); [OSM wiki](https://wiki.openstreetmap.org/wiki/Open_Geospatial_Data_from_Government_of_India)
- **addypy/datagovindia** (Python client for the OGD API). `MIT`, last commit 2024-09-20. Needs a data.gov.in API key — [GitHub](https://github.com/addypy/datagovindia)
- **iancovert/Agmarknet.** CSVs for 12 commodities, about 4 million rows, 2008–June 2017. Scraped with Mechanize/BeautifulSoup. "not being continually updated". **No licence file.** Last commit 2017-07-07 — [GitHub](https://github.com/iancovert/Agmarknet)
- **amitkaps/onions-dataset.** `MIT`, last commit 2022-07-29. Notes that Agmarknet's market-wise report sits behind a multipage ASP.NET form — [GitHub](https://github.com/amitkaps/onions-dataset)
- **Ashoka CEDA Agmarknet dataset** (344 commodities, 650+ districts) — [CEDA README](https://agmarknet.ceda.ashoka.edu.in/README.html). The Ministry now points users to the Agmarknet 2.0 dashboard — [PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=2204750)

### Inferences
- Put the mandi-price fetch **on the FastAPI server**, using `datagovindia` or a plain `requests` call, so the API key stays off the client. Cache the last-good prices in the PWA's offline store with an "as of date" label and the GODL attribution line.
- Do not redistribute the iancovert CSVs (no licence). Use them, if at all, only for offline experiments.
- Agmarknet scraping is fragile (ASP.NET forms, the 2.0 redesign). The OGD API is the maintainable path.

### Gaps
- Exact current resource ID, rate limits and field names of the mandi API not re-verified in this pass (page not fetched).
- The CEDA dataset licence is not confirmed.

## 5. Agromet advisory and weather (IMD and open weather)

### Takeaway
IMD district and block Agromet Advisory Service (AAS) bulletins are public HTML/PDF pages, updated Tuesdays and Fridays. There is no documented open API for them. `imdlib` (MIT) is the maintained Python way to fetch IMD gridded rainfall and temperature. Open-Meteo's server is AGPL-3.0 and its free API is **non-commercial only**, so if the app may become commercial it needs a paid plan or self-hosting.

### Cited Findings
- AAS bulletins are prepared by 130 AMFUs (SAUs, ICAR, IITs) and 199 DAMUs at KVKs from 5-day forecasts, and "updated on Tuesday and Friday only". Pages are on mausam.imd.gov.in and imdagrimet.gov.in. No public API is documented — [MoES Lok Sabha answer PDF](https://moes.gov.in/sites/default/files/LS-in-English-5575-06042022.pdf); [imdagrimet crop advisory](https://imdagrimet.gov.in/cropAdvisory_3.php); [IMD district bulletins](https://mausam.imd.gov.in/imd_latest/contents/agromet/advisory/district_past_en.php); [GKMS SOP](https://mausam.imd.gov.in/imd_latest/contents/pdf/gkms_sop.pdf)
- **iamsaswata/imdlib.** `MIT`, last commit 2026-10-19. "A python package to download and handle binary gridded data from" IMD. On PyPI and conda-forge — [GitHub](https://github.com/iamsaswata/imdlib)
- **open-meteo/open-meteo.** Server code `AGPL-3.0`, last commit 2026-12-07 (very active). The README says the API offers "free access for non-commercial use", data is "under Attribution 4.0 International (CC BY 4.0)", and it is CORS-enabled with no API key — [GitHub](https://github.com/open-meteo/open-meteo)
- **agstack/OpenAgri-WeatherService.** Weather → agricultural indicators (THI alerts, spray and UAV windows). Licence ambiguous, as noted in section 2 — [GitHub](https://github.com/agstack/OpenAgri-WeatherService)

### Inferences
- **Calling** Open-Meteo's HTTP API from our MIT code does not trigger AGPL; only modifying or hosting their server would. The binding constraint is the **non-commercial** term of the free API, plus CC BY 4.0 attribution on the data. Record this in the app's data-sources page.
- For "this week's IMD advisory for your district", link out to the official bulletin with the district preselected, rather than parsing PDFs. That is honest, cheap and needs no licence. Parsing is fragile and the bulletins are in mixed languages.
- `imdlib` suits server-side climatology (long-term rainfall and temperature normals per district) to feed our EcoCrop precipitation and temperature checks.

### Gaps
- IMD's "IMD API" / Data Service Portal terms were not fetched, so whether agromet bulletins have any machine-readable feed is unconfirmed.
- No open repo that parses IMD AAS bulletins was found.

## 6. Cross-cutting: Indian-language translation, TTS and speech (supports our 12-language read-aloud)

### Takeaway
AI4Bharat's IndicTrans2, Indic-TTS and IndicXlit code are MIT, and the IndicTrans2 checkpoints are MIT too. They are the best permissively licensed tools for **authoring and checking** our 12 locale files and for server-side TTS audio for languages where the browser's Web Speech voices are missing. Vakyansh (EkStep) is MIT but dormant since 2022.

### Cited Findings
- **AI4Bharat/IndicTrans2.** Code `MIT`. README licence table: "Model checkpoints — MIT". The data is CC0, apart from some seed corpora and the IN-22 test set, which are CC-BY-4.0. Last commit 2025-10-03 — [GitHub](https://github.com/AI4Bharat/IndicTrans2)
- **AI4Bharat/Indic-TTS.** `MIT`. TTS for 13 languages: "Assamese, Bengali, Bodo, Gujarati, Hindi, Kannada, Malayalam, Manipuri, Marathi, Odia, Rajasthani, Tamil and Telugu". Models are also on the Bhashini platform. Last commit 2024-11-08 — [GitHub](https://github.com/AI4Bharat/Indic-TTS)
- **AI4Bharat/IndicF5** (11-language TTS). **No LICENSE file in the GitHub repo**, and the model is on Hugging Face (licence not checked). Last commit 2025-09-24 — [GitHub](https://github.com/AI4Bharat/IndicF5)
- **AI4Bharat/IndicXlit** (transliteration). `MIT`, last commit 2023-10-13 — [GitHub](https://github.com/AI4Bharat/IndicXlit)
- **Open-Speech-EkStep/vakyansh-models** (`MIT`, last commit 2022-09-16) and **vakyansh-tts** (`MIT`, last commit 2022-03-23) — [vakyansh-models](https://github.com/Open-Speech-EkStep/vakyansh-models); [vakyansh-tts](https://github.com/Open-Speech-EkStep/vakyansh-tts)

### Inferences
- Use IndicTrans2 offline to draft or check the crop names, reasons and UI strings in our 12 locales. A native speaker must still review them, especially agronomic terms. Pre-generate read-aloud audio with Indic-TTS for strings where the device has no Web Speech voice (Manipuri is the likely case, since Indic-TTS covers it), cache it in the service worker, and credit AI4Bharat.
- Do not rely on IndicF5 until its model licence is confirmed.

### Gaps
- Bhashini API terms for production TTS/ASR use were not checked.
- Hugging Face model-card licences for AI4Bharat TTS weights were not read (host blocked).
