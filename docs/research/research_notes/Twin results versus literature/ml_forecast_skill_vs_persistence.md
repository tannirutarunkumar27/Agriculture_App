# Published short-horizon soil moisture forecasting skill: ML models versus persistence and climatology baselines

Scope and method note (read first)
- Reachable sources in this sandbox: OpenAlex API, Crossref API, export.arxiv.org API and WebSearch result snippets. WebFetch and curl to arxiv.org (HTML/PDF), pmc.ncbi.nlm.nih.gov, ar5iv, hess.copernicus.org, mdpi.com, nature.com, semanticscholar and publisher sites were blocked by the agent proxy. So NO full text could be read.
- Verification labels used below: **abstract-verified** = number or statement read in the abstract as returned by OpenAlex for the DOI given. **snippet-level, unverified** = seen only in a WebSearch snippet/summary, not in an abstract I read. **title-level** = I saw only the title and abstract-level gist. There is **no "full-text-verified" item** in this file.
- "Persistence mentioned" means the abstract explicitly names persistence / naive / last-value baseline. Many papers may include a persistence baseline in the full text that the abstract does not mention, so the counts below are lower bounds.
- Several 2026 items are preprints (Research Square, arXiv, EGUsphere, ESS Open Archive, SSRN) and are not peer reviewed. They are flagged.
- "pp" = percentage points of volumetric water content (0.01 m3/m3 = 1 pp).

---

## Q1. What forecast errors and horizons do LSTM/GRU/ConvLSTM/transformer/GB/RF soil moisture forecasting papers report, and what is the persistence baseline situation?

### Takeaway
Most published ML soil-moisture forecasting papers report R2 or relative-improvement-over-another-ML-model, and do not report a persistence baseline in the abstract (about 8 of roughly 36 abstracts read name one, and all 8 are from 2026). The studies that do test persistence on in-situ data report a mixed picture: ML (with the last observed value as an input) beats persistence modestly at some sites and horizons, loses to persistence at others, and the "ML only wins beyond about a day" pattern is common. No study I found reports a *physics-model-without-state-update* result like the twin's, so the twin's 1.6-2.1x MAE ratio is not directly comparable to any published number.

### Cited Findings

#### A. Studies WITH an explicit persistence (or naive) baseline on in-situ / sensor data

| # | Study (year, venue, DOI) | Data | Horizon | Models | Reported result vs persistence | Verification |
|---|---|---|---|---|---|---|
| 1 | "A Modular Orchestrated Pipeline for Soil Moisture Forecasting and Irrigation Decision Support" (2026, Research Square preprint, 10.21203/rs.3.rs-10595730/v1) | USDA Cook Farm WA (dryland wheat, 3,346 instances) and SCAN Bushland TX (irrigated wheat, 2,192 instances), gridMET P and ET0 inputs | Not stated in abstract (holdout, step size not given) | Gradient Boosting vs persistence, Diebold-Mariano test | Cook Farm: GB holdout RMSE 0.00222 vs persistence 0.00244 (GB 9% lower; weather features cut GB RMSE from 0.00260 to 0.00222, -14.6%). Bushland (irrigation-driven, noisier): persistence RMSE 0.01083 vs GB 0.01978 (GB 1.83x worse). DM test p=0.29 (Cook) and p=0.08 (Bushland): neither difference significant; authors call GB "competitive with persistence rather than decisively better"; advantage "site-dependent". Units of RMSE not stated in abstract. | abstract-verified (preprint) |
| 2 | "Depth-dependent predictive information in monitored soil moisture profiles: persistence, forcing, HYDRUS-derived states" (2026, Agricultural Water Management, 10.1016/j.agwat.2026.110798) | Tea plantation and grassland soil profiles, northern China, 10 depths 10-100 cm, daily | 1 day | LightGBM (+/- HYDRUS-1D states) vs persistence (previous-day observed SWC) | Tea plantation: persistence had lower RMSE than both direct LightGBM models at all ten depths; HYDRUS states gave no bootstrap-supported gain. Grassland: HYDRUS gains only at 50-80 cm; at 90-100 cm persistence "markedly more accurate". | abstract-verified |
| 3 | "Zero-Shot Forecasting of In-Situ Soil Moisture and Temperature with a Time-Series Foundation Model" (2026, arXiv 2610.30971, doi 10.48550/arxiv.2610.30971; also listed as NeurIPS 2026 item) | 15-min telemetry, 27 sensor stations, semi-arid restoration site, 5 cm and 30 cm VWC | 1 h to 168 h (7 lead times) | TimesFM 1 (zero-shot) vs persistence, seasonal-naive, 7-day climatology, and CatBoost trained walk-forward with weather covariates | TimesFM beats the best rule-based baseline (persistence, seasonal-naive or 7-day climatology) by 21-76% at sub-daily leads but LOSES by 6-79% beyond one day; authors attribute it to a diurnal-alignment mechanism (holds for both depths). CatBoost "never wins overall"; weakness "partly a cold-start effect specific to short deployments". Absolute errors not in abstract. | abstract-verified (preprint) |
| 4 | "Iot and machine learning for multi-horizon soil moisture forecasting using leakage-free reconstructed sensor data" (2026, Discover Sensors, 10.1007/s44397-026-00099-1) | Raspberry Pi 5 IoT sensors, cassava farm | 1, 2, 5, 7 days | LR, RF, XGBoost, MLP vs Persistence and ARIMA | "Nonlinear ML models consistently outperformed the benchmark approaches"; XGBoost/MLP best, R2 up to 0.94. Top features: time-of-day cycle, historical SM, engineered temporal features. Leakage-free reconstruction improved accuracy vs non-reconstructed data. No RMSE/MAE or skill ratio in abstract. Note R2 on levels is a weak yardstick because persistence also gets high R2. | abstract-verified |
| 5 | "Low-cost IoT real-time environmental monitoring and one-hour LSTM forecasting for small-scale agricultural applications" (2026, Scientific Reports, 10.1038/s41598-026-69489-0) | Arduino/ESP8266 garden, Nile Delta, 21 days, ~1-min data, uncalibrated raw sensor output | 1 h | 7 univariate LSTMs vs persistence and seasonal-naive | LSTM held "a modest edge over persistence" only for methane (MAPE 0.81%) and air quality (0.31%); "a simple persistence forecast matched or outperformed the LSTM for the remaining five channels" (soil moisture is among the remaining five by elimination from the abstract). A WebSearch summary of the full text gave soil-moisture MAE 9.854 in raw sensor units (snippet-level, unverified; not volumetric). | abstract-verified for the channel statement; MAE snippet-level, unverified |
| 6 | "Skillful Data-Driven Subseasonal Soil Moisture Forecasting: Prospects and Limits for Flash Drought Prediction" (2026; arXiv 2610.07060; Research Square 10.21203/rs.3.rs-10229614/v1) | ERA5/ECMWF-type gridded root-zone SM over Europe (NOT in situ), pentad leads | Pentads (5-day) up to subseasonal | Vision Transformer, residual vs direct formulation, vs persistence, ECMWF S2S | Abstract: "residual learning is essential to outperform persistence", only when forecasting in physical units not standardised anomalies. WebSearch snippets: direct variant "struggles to beat persistence during the first three pentads"; residual model best especially in first two pentads; skill-score percentages quoted in snippets (+62.6% model, +52.0% persistence, +48.9% direct, +45.0% bias-corrected S2S) with the reference baseline unclear; Supplement Table S1 snippet: MAE 0.1712 (normalised), SS_pers +0.1409, SS_clim +0.4701 for the default variant. | abstract-verified (persistence statement); numbers snippet-level, unverified |
| 7 | "High-resolution soil moisture forecasts for drought early warning in Germany" (2026, Environ. Res. Lett., 10.1088/1748-9326/aeb369) | mHM model SMI, 1-2 weeks, 2025 drought; model-consistent verification (not in situ) | Lead weeks 1 and 2 | HS2S ensemble vs initialised two-state Markov persistence benchmark and mHM climatology | Positive Brier skill vs Markov persistence and positive continuous skill vs climatology; CSI +15.0 and +15.5 pp at weeks 1 and 2; POD 95% and 89%. Authors state verification is model-consistent and not absolute soil-moisture accuracy. | abstract-verified |
| 8 | "Euler-Net: A Tendency Learning Framework for Robust Long-Term Soil Moisture Forecasting" (2026, ESS Open Archive preprint, 10.22541/essoar.15003487/v1) | 15 USCRN stations (in situ), recursive long-horizon forecasts up to monthly | Up to ~30 d (recursive) | Euler-Net vs LSTM and Transformer | Median R2 0.74. SHAP: Euler-Net gives ~40% importance to precipitation, "whereas baselines over-rely on antecedent states (SMt-1) for naive persistence forecasting". No explicit persistence score. | abstract-verified (preprint) |

Tangential, same-physics warning from another variable: "Machine Learning Forecasting of Pavement Temperature ... Benchmarked Against Persistence" (2026, Transportation Infrastructure Geotechnology, 10.1007/s40515-026-01026-y; hourly multi-depth temperature, Astana): at 24 h persistence RMSE 0.23-4.37 C (R2 0.94-0.999) and "is not exceeded by any ML model"; ML earns value only at longer horizons (30-day, deepest layers); authors note ML papers "frequently report near-perfect R2 ... yet rarely benchmark against trivial baselines" (abstract-verified). Not soil moisture, but it is the most explicit statement of the same meta-problem.

#### B. Studies reporting errors/horizons but with NO persistence baseline named in the abstract

| Study (year, venue, DOI) | Data | Horizon | Reported error | Verification |
|---|---|---|---|---|
| Li et al.-type EDT-LSTM "Improving soil moisture prediction using a novel encoder-decoder model with residual learning" (2022, Comput. Electron. Agric., 10.1016/j.compag.2022.106816) | FLUXNET sites | 1, 3, 5, 7, 10 d | R2 improvement vs plain LSTM: 7.95%, 10.10%, 12.68%, 15.49%, 19.71% (baseline = LSTM, not persistence) | abstract-verified |
| "Improved daily SMAP satellite soil moisture prediction over China ... transfer learning" (2021, J. Hydrol., 10.1016/j.jhydrol.2021.126698) | SMAP L4 (satellite product, not in situ), China | 3, 5, 7 d | Transfer ConvLSTM R2 0.909-0.916, RMSE 0.0239-0.0247 (m3/m3); lagged SM listed as a key predictor | abstract-verified |
| "Deep Learning-Based Short- and Mid-Term ... Soil Moisture Projections" ConvLSTM (2025, Remote Sensing, 10.3390/rs17183219) | CONUS, validated vs SCAN/USCRN in situ | 1, 3, 7, 14, 30 d | Median ubRMSE 0.04 cm3/cm3, Pearson r 0.61 across all layers and leads; accuracy decreases with lead time, especially 0-10 and 10-40 cm | abstract-verified |
| Fang, Shen et al., "Prolongation of SMAP to spatiotemporally seamless coverage of CONUS" (2017, GRL, 10.1002/2017gl075619) | SMAP L3 (hindcast, not a true forecast) | n/a | test RMSE <0.035, r >0.87 over >75% of CONUS; robust to temporal and spatial extrapolation | abstract-verified |
| Fang and Shen, "Near-Real-Time Forecast of Satellite-Based Soil Moisture Using LSTM with an Adaptive Data Integration Kernel" (2020, J. Hydrometeorol., 10.1175/jhm-d-19-0169.1) | SMAP CONUS | NRT, latency 1+ d | Smaller error than NRT forecasts "reported in the literature", especially at longer latency; DI step "removed the autocorrelated effects of forcing errors" and errors from unmodelled processes (irrigation, inundation). Compared against a no-DI LSTM ("projection model"), not named as persistence in abstract. | abstract-verified |
| "Real-Time Forecast of SMAP L3 Soil Moisture ... DI_ConvGRU" (2023, Remote Sensing, 10.3390/rs15020366) | SMAP L3 | real-time | best: bias 0.0132, ubRMSE 0.022 m3/m3, R 0.977; beat interp-ConvGRU in 74.88% and DI_LSTM in 68.99% of regions | abstract-verified |
| Datta and Faroughi, "A multihead LSTM technique for prognostic prediction of soil moisture" (2023, Geoderma, 10.1016/j.geoderma.2023.116452) | multi-scale SM series | up to 1 month | R2 95.04% at one month; abstract states LSTM "accuracy sharply decreases for long time frames" | abstract-verified |
| "A comprehensive study of deep learning for soil moisture prediction" (2024, HESS, 10.5194/hess-28-917-2024) | 10 DL structures, different textures/depths | forecasting task | LSTM judged best basic extractor; FA-LSTM and GAN-LSTM more accurate; abstract gives no numbers or persistence | abstract-verified |
| REDF-LSTM (2024, Water, 10.3390/w16101376); CAEDLSTM (2024, Water, 10.3390/w16233481) | ERA5-Land/LandBench | daily gridded | relative gains vs LSTM: REDF +13.07% R2, -20.98% RMSE, +11.1% KGE; CAEDLSTM +5.01% R2, -12.89% RMSE | abstract-verified |
| "Hybrid LSTM Method for Multistep Soil Moisture Prediction Using Historical SM and Weather Data" (2025, AgriEngineering, 10.3390/agriengineering7080260) | ABAC Tifton GA research farm, Watermark sensors | 24, 72, 168 h | LSTM-XGBoost R2 98.67%, 98.54%, 98.56% (R2 on levels; no persistence) | abstract-verified |
| "Soil moisture forecasting in wireless sensor networks via spatiotemporal graph convolutional networks" (2025, Vadose Zone J., 10.1002/vzj2.70000) | WSN field sensors | 48, 144, 192 h | accuracy improvement vs "two baseline methods": 49.53%, 34.86%, 29.73%; r 0.94; baselines unnamed in abstract | abstract-verified |
| Pear orchard LSTM (2026, PLoS ONE, 10.1371/journal.pone.0353268) | FDR sensors 20/40/60 cm, hourly rainfall, 2023-24, Asian pear orchard | t+1, +3, +6, +12 (hourly steps) | MAE/RMSE/nRMSE all increase with horizon; event-based rainfall inputs "significantly" lower error than hourly rainfall; numbers not in abstract | abstract-verified |
| RNN/GRU/LSTM on soil matric potential (2024, IEEE CAFE, 10.1109/cafe63183.2024.11069355) | apple orchard, 10-min data, -20/-40 cm | 10 min and 3 h | R2 0.9947 at 10 min vs 0.7922 at 3 h (-20 cm) | abstract-verified |
| Dynamic NN for predictive irrigation (2018, Sensors, 10.3390/s18103408) | 3 field sites | 1 d | R2 >0.94 at all sites; transfers to unseen sites | abstract-verified |
| Informer (2025, Front. Sustain. Food Syst., 10.3389/fsufs.2025.1636499) | Beijing SWC | short-term | beats RF, SVR, LSTM, Transformer; no numbers/persistence in abstract | abstract-verified |
| NRBO-TCN-GRU (2026, Intell. Syst. Appl., 10.1016/j.iswa.2026.200666) | not stated in abstract | 1, 7, 15, 30 d | RMSE 0.831, 1.852, 2.211, 3.191 and R2 0.989, 0.921, 0.864, 0.757 (units unstated) | abstract-verified |
| Hybrid DL + S2S (2023, Remote Sensing, 10.3390/rs15133410) | Yangtze basin, Europe, 1-46 d | 1-46 d | beats SVR, RF, ConvLSTM, S2S; "data-driven soil moisture memory modeling" dominates short leads, S2S long leads | abstract-verified |
| Sub-seasonal ERA5-Land DL (2024, Agric. Water Manage., 10.1016/j.agwat.2024.108772) | Huai River basin | sub-seasonal | states SM has stronger persistence than other climate quantities; skill "not impaired" with lead | abstract-verified |
| Madrid sensor network LSTM/Transformer (2026, Phys. Chem. Earth, 10.1016/j.pce.2026.104766) | in-situ network, Valdebebas | medium-long | both "substantially outperform the baseline across medium- to long-term horizons" (baseline unspecified in abstract; implies not at short horizons) | abstract-verified |
| Global-regional nested ASM (2026, npj Clim. Atmos. Sci., 10.1038/s41612-026-01522-5) | ERA5 gridded | 14 d | ACC 0.612 at 14 d; antecedent SM = 61.2% of attribution; "soil-moisture-only autoregressive experiments ... external atmospheric forcing remains essential" | abstract-verified |
| Guangdong 73 sites (2026, EGUsphere preprint, 10.5194/egusphere-2026-5166) | in situ, 3 depths | 1-14 d | skill decays in two regimes (slow/fast); fast decay linked to silt >70% and extreme precipitation >28 mm/d; no numbers/persistence in abstract | abstract-verified (preprint) |
| Kang et al., LSTM+ATT multi-depth (2026, Water Resour. Res., 10.1029/2025wr043099) | 19 USCRN stations | simulation/prediction | median NSE 0.91 (50 cm), 0.93 (100 cm); baselines had "catastrophic failures (NSE<0)" | abstract-verified |
| SoMo.ml (2021, Sci. Data, 10.1038/s41597-021-00964-1) | >1000 in situ stations | daily dataset, not forecast | LSTM trained on in situ; evaluated by cross-validation | abstract-verified |

#### C. Count
- Abstracts read for soil-moisture forecasting/prediction: about 36. Persistence/naive baseline named in abstract: 8 (rows A1-A8), all published 2026. Pre-2026 landmark deep-learning soil-moisture papers (Fang 2017/2020, Datta 2023, Li 2022, Li 2021, HESS 2024) do not name a persistence baseline in the abstract. This is an abstract-level lower bound, not a full-text count.
- The "benchmark against something trivial" literature itself: Pappenberger et al. 2015 (J. Hydrol., 10.1016/j.jhydrol.2015.01.024): skill depends on the benchmark chosen; for EFAS the benchmark with most utility "is found to be meteorological persistency" (abstract-verified). Schaefli and Gupta 2007 "Do Nash values have value?" (Hydrol. Process., 10.1002/hyp.6825): quadratic error measures "can only be properly interpreted when viewed in the context of a reference value" (abstract-verified). Knoben et al. 2019 (HESS, 10.5194/hess-23-4323-2019) on NSE/KGE inherent benchmarks (title-level only; abstract not read).

### Inferences
- The explicit-persistence studies cluster in a coherent pattern: persistence wins or ties at (a) daily-or-shorter leads, (b) irrigation-driven or noisy series, and (c) deeper, damped layers (tea 10-100 cm, Bushland, 90-100 cm grassland). ML gains appear when the series has a strong exogenous, predictable component (diurnal cycle at 5 cm in TimesFM, rain in Cook Farm) and at multi-day leads.
- Bushland GB/persistence RMSE ratio is about 1.83 (0.01978/0.01083), inside the user's twin range (MAE 1.6-2.1x persistence). So "model worse than persistence by roughly 2x on a noisy irrigated in-situ series" has a published precedent, although for a different model class (GB with lagged inputs) and unstated horizon (inference; abstract does not state units or lead).
- A model that is not given the last observed value (or does not assimilate it) cannot beat persistence at short leads, by construction. Euler-Net's abstract and the Fang and Shen data-integration result both point at the same mechanism: antecedent state carries most of the short-lead information (ASM paper: 61.2% attribution). The twin's ratio therefore says more about state initialisation than about physics fidelity.
- Pre-2026 papers reporting high R2 (0.94-0.99) at 24-168 h (Tifton hybrid LSTM-XGBoost, Dynamic NN) are not evidence of skill over persistence; persistence would also score high R2 on a smooth level series.

### Gaps
- No full texts readable, so persistence baselines that appear only in method sections or tables are missed. Cook Farm/Bushland units and horizon, TimesFM absolute errors, 2610.07060 Table S1 per-pentad values, Egypt IoT numbers all need full-text confirmation.
- No in-situ paper found that reports an explicit persistence skill score (1 - MAE_model/MAE_persistence or NSE-vs-persistence) in a volumetric unit at 6/24/72 h for an ML model. The closest are rows A1, A2 and A3.
- No study found on a mechanistic/physics twin (HYDRUS-type or bucket model) compared to persistence on field sensors at 6-72 h, other than row A2 (HYDRUS-derived states added to LightGBM, which did not beat persistence in the tea profile).
- Kratzert-style (CAMELS-like) soil-moisture benchmark with NSE-vs-persistence: none found in the sources reachable.

---

## Q2. Are there papers that explicitly say persistence is hard to beat at short lead times, or that ML only wins beyond N hours/days?

### Takeaway
Yes, but nearly all the explicit statements are 2026 preprints or papers, and they come from a small cluster. The most relevant: persistence unbeaten by LightGBM at all depths for daily SWC (tea plantation); zero-shot foundation model beats persistence only below ~24 h and loses beyond; ViT forecasting needs residual-learning formulation to beat persistence; Egypt IoT LSTM at 1 h loses to persistence for 5 of 7 channels.

### Cited Findings
- Tea plantation, daily SWC, 10 depths: "Persistence had lower RMSE than both Direct LightGBM models at all ten depths"; grassland 90-100 cm persistence "markedly more accurate" — [Agric. Water Manage. 2026](https://doi.org/10.1016/j.agwat.2026.110798) (abstract-verified).
- 15-min in-situ sensors, 1-168 h: foundation model beats best rule-based baseline by 21-76% below a day, loses by 6-79% beyond a day (the crossover is the opposite direction to the common intuition; explained by diurnal alignment, i.e. the model learns the diurnal cycle that persistence ignores at 5 cm) — [arXiv 2610.30971](https://doi.org/10.48550/arxiv.2610.30971) (abstract-verified, preprint).
- ViT subseasonal: residual (delta-from-persistence) learning "is essential to outperform persistence"; direct model struggles to beat persistence in the first three pentads (snippet-level, unverified) — [Research Square 2026](https://doi.org/10.21203/rs.3.rs-10229614/v1); [arXiv 2610.07060](https://arxiv.org/pdf/2610.07060) (not fetched; blocked).
- Euler-Net: baselines "over-rely on antecedent states (SMt-1) for naive persistence forecasting" — [ESS Open Archive 2026](https://doi.org/10.22541/essoar.15003487/v1) (abstract-verified).
- Egypt IoT one-hour LSTM: persistence matched or beat LSTM on 5 of 7 channels including soil moisture — [Sci. Rep. 2026](https://doi.org/10.1038/s41598-026-69489-0) (abstract-verified by elimination).
- Madrid in-situ network: LSTM/Transformer beat baseline at "medium- to long-term horizons", implying no clear gain at short horizons — [Phys. Chem. Earth 2026](https://doi.org/10.1016/j.pce.2026.104766) (abstract-verified; baseline unspecified).
- Pavement temperature analog: persistence not beaten at 24 h by six ML models; ML earns value at 30 d for deepest layers — [Transp. Infrastruct. Geotech. 2026](https://doi.org/10.1007/s40515-026-01026-y) (abstract-verified).
- Sub-seasonal studies justify the premise from the memory side: "Soil moisture exhibits stronger persistence compared to other climate system quantities" — [Agric. Water Manage. 2024](https://doi.org/10.1016/j.agwat.2024.108772) (abstract-verified).
- Geoderma multihead LSTM abstract: LSTMs "can successfully forecast the soil moisture for a short time frame ... but their accuracy sharply decreases for long time frames" — [Geoderma 2023](https://doi.org/10.1016/j.geoderma.2023.116452) (abstract-verified). This is the common framing; it conflicts with the persistence-first evidence because it measures absolute error, not skill.
- Benchmark theory: Pappenberger 2015 found skill "can vary depending on the benchmark selected" and persistence-type benchmarks are the toughest — [J. Hydrol. 2015](https://doi.org/10.1016/j.jhydrol.2015.01.024).

### Inferences
- There is no single published crossover horizon N. Observed crossovers: ~24 h (TimesFM, but in the direction "ML wins below, persistence wins above"), first 2-3 pentads (ViT, persistence wins unless residual), none at 1 day (tea, Bushland). For the user's 6 h / 24 h / 72 h grid, the literature gives no support for expecting a non-assimilating model to beat persistence; supports at most a model that is initialised from the last observation and adds rain/ET/diurnal terms.
- The user's pattern (persistence MAE 0.35-0.5 pp at 6 h rising to 1.7-1.9 pp at 72 h; twin 1.6-2.1x persistence) is consistent with "persistence wins in a noisy, irrigated/rain-driven in-situ series" and is not an outlier relative to rows A1-A2, though the twin's ratio is larger than the 1.1x (Cook Farm, GB slightly better) and about equal to Bushland.

### Gaps
- Could not confirm TimesFM per-horizon absolute MAE (needed to compare directly with 0.35-0.5 pp at 6 h).
- No paper found stating a skill score vs persistence in NSE form for soil moisture; the closest quantitative skill (SS_pers +0.1409 for the default ViT variant) is snippet-level and in normalised pentad units.

---

## Q3. Typical error magnitudes at 15-min/hourly versus daily resolution, and effect of horizon

### Takeaway
Published daily-resolution errors are roughly 2-4 pp (ubRMSE/RMSE 0.02-0.04 m3/m3) for surface layers over satellite/gridded targets and in-situ validated forecasts, rising with horizon. Sub-daily in-situ values are rarely reported in volumetric units; the abstracts that give them express R2, not MAE. Direct MAE comparisons to the user's 0.35-0.5 pp at 6 h are not possible from these sources.

### Cited Findings
- Daily scale (surface): Fang 2017 SMAP-LSTM test RMSE <0.035 for >75% of CONUS [GRL](https://doi.org/10.1002/2017gl075619); multiscale in-situ+satellite DL median RMSE 0.034 m3/m3, r 0.901 at 9 km daily [GRL 2022](https://doi.org/10.1029/2021gl096847); transfer ConvLSTM RMSE 0.0239-0.0247 at 3-7 d [J. Hydrol. 2021](https://doi.org/10.1016/j.jhydrol.2021.126698); DI_ConvGRU ubRMSE 0.022 [Remote Sens. 2023](https://doi.org/10.3390/rs15020366); CONUS ConvLSTM median ubRMSE 0.04 for 1-30 d vs SCAN/USCRN [Remote Sens. 2025](https://doi.org/10.3390/rs17183219). All abstract-verified.
- Hourly/sub-hourly: matric-potential RNNs R2 0.9947 at 10 min and 0.7922 at 3 h (a 20% R2 drop within 3 h at -20 cm) [IEEE CAFE 2024](https://doi.org/10.1109/cafe63183.2024.11069355); pear orchard LSTM errors rise from t+1 to t+12 hourly steps, event-based rainfall inputs give "significantly lower" errors [PLoS ONE 2026](https://doi.org/10.1371/journal.pone.0353268). Abstract-verified; no volumetric MAE in abstracts.
- Horizon effect: 1 d to 10 d R2 gains from architecture grow with horizon (7.95% to 19.71% vs LSTM) [Comput. Electron. Agric. 2022](https://doi.org/10.1016/j.compag.2022.106816); NRBO-TCN-GRU R2 falls 0.989, 0.921, 0.864, 0.757 over 1, 7, 15, 30 d [Intell. Syst. Appl. 2026](https://doi.org/10.1016/j.iswa.2026.200666); Guangdong 73 sites show slow- vs fast-decay regimes of skill [EGUsphere 2026](https://doi.org/10.5194/egusphere-2026-5166).
- Cook Farm / Bushland: persistence RMSE 0.00244 vs 0.01083 respectively, a 4.4x difference between a dryland and an irrigated site; i.e. site noise dominates the absolute persistence error [Research Square 2026](https://doi.org/10.21203/rs.3.rs-10595730/v1) (units and horizon unstated).

### Inferences
- The user's persistence MAE of 1.7-1.9 pp at 72 h is within or below the 2-4 pp daily-scale errors that ML papers report against satellite/gridded targets, and 0.35-0.5 pp at 6 h is far smaller than any ML number found. That means the twin's absolute twin MAE (about 0.6-1.0 pp at 6 h if 1.6-2.1x persistence) would look excellent in a paper that reported only RMSE or R2 against a poor baseline, but is worse than the trivial baseline. This is exactly the failure mode the pavement-temperature paper warns about.
- Depth matters: 15 cm is damped relative to 5 cm; the TimesFM diurnal advantage is described for both 5 cm and 30 cm in the abstract, but its size at 15 cm is unknown.

### Gaps
- No source found that gives hourly volumetric MAE/RMSE plus persistence for a field IoT deployment in India/South Asia. No India/Kolkata farm-sensor forecasting paper with a persistence baseline surfaced in OpenAlex searches (the India search returned a Frontiers Soil Sci 2025 paper, 10.3389/fsoil.2025.1612908, which reports RMSE/MAE for RFR/XGBoost/LSTM on gravimetric maize data without persistence in its abstract; location of that study not stated in its abstract).

---

## Q4. Do gains come mainly from exogenous inputs (rain/forecast weather), i.e. is missing exogenous input the bottleneck?

### Takeaway
Yes, consistently, though evidence is mostly abstract-level. Where ML adds anything over persistence, it comes with rainfall/ET/time-of-day inputs. Rain-event representation matters more than architecture in several studies.

### Cited Findings
- Cook Farm: adding gridMET weather features cut GB RMSE 14.6% (0.00260 to 0.00222) and was what made GB marginally better than persistence; at irrigation-dominated Bushland, weather features did not help against persistence — [Research Square 2026](https://doi.org/10.21203/rs.3.rs-10595730/v1) (abstract-verified, preprint).
- Pear orchard: event-based cumulative rainfall (12 h inter-event threshold) beats hourly rainfall as an LSTM input — [PLoS ONE 2026](https://doi.org/10.1371/journal.pone.0353268) (abstract-verified).
- Cassava IoT: most influential predictors were cyclical time-of-day and historical SM — [Discover Sensors 2026](https://doi.org/10.1007/s44397-026-00099-1) (abstract-verified).
- Frontiers Soil Science 2025: solar radiation and precipitation were most influential predictors across RFR, XGBoost and LSTM — [DOI](https://doi.org/10.3389/fsoil.2025.1612908) (abstract-verified).
- ASM: autoregressive-only soil-moisture experiments show "external atmospheric forcing remains essential" — [npj Clim. Atmos. Sci. 2026](https://doi.org/10.1038/s41612-026-01522-5) (abstract-verified).
- Euler-Net: ~40% SHAP importance on precipitation when predicting tendency — [ESS Open Archive 2026](https://doi.org/10.22541/essoar.15003487/v1).
- Weather-forecast inputs: transformer for streamflow/stage/salinity (not soil moisture) "increasingly use weather forecast information as prediction windows increased", NSE 0.78-0.99 for 1-14 d — [Water Resour. Res. 2024](https://doi.org/10.1029/2023wr036337) (abstract-verified; analog only).
- Hybrid DL+S2S: dynamical forecast supplies long-lead skill, data-driven memory the short leads — [Remote Sens. 2023](https://doi.org/10.3390/rs15133410).
- Fang and Shen: data integration of latest observation removed autocorrelated effects of forcing errors and unmodelled processes such as irrigation — [J. Hydrometeorol. 2020](https://doi.org/10.1175/jhm-d-19-0169.1).
- Extreme precipitation can erode memory (fast-decay sites) — [EGUsphere 2026](https://doi.org/10.5194/egusphere-2026-5166).

### Inferences
- For a physics twin with in-situ forcing but no forecast rainfall and no irrigation record, the unpredictable parts at 6-72 h (rain onset, irrigation events) fall entirely into error, whereas persistence carries zero forcing error until the event happens. This predicts twin/persistence ratios above 1 until the horizon is long enough that persistence's drift error exceeds the twin's forcing error, which the 1.6-2.1x range holds at 72 h too. Weather-forecast inputs (e.g., NWP rainfall) and irrigation logs are the published route to beat persistence.

### Gaps
- No paper found that isolates "ML with forecast rainfall vs ML with observed-only vs persistence" for in-situ soil moisture at 6-72 h with numbers.
- The SSRN paper "Information requirements for short-term root-zone soil moisture forecasting" (10.2139/ssrn.7536648, winter-wheat northern China, 2026) is directly on this question but OpenAlex returned no abstract and the host was blocked; title-level only.

---

## Q5. Failure under regime shift or season change (train winter, test hot season)

### Takeaway
I found no paper that reports a winter-trained, hot-season-tested soil moisture forecast with numbers. The nearest evidence concerns cold-start with short records, out-of-distribution uncertainty and training-domain mismatch.

### Cited Findings
- TimesFM study: CatBoost's weakness is "partly a cold-start effect specific to short deployments" (short training history on new sites) — [arXiv 2610.30971](https://doi.org/10.48550/arxiv.2610.30971) (abstract-verified).
- Fang 2017: LSTM "robust for both temporal and spatial extrapolation tests" on SMAP over multi-year records — [GRL 2017](https://doi.org/10.1002/2017gl075619) (abstract-verified). Counterpoint, not a failure.
- MCD+N uncertainty: "when the training and test data were characteristically different, the input-dependent term could be misled, undermining its reliability" — [Water Resour. Res. 2020](https://doi.org/10.1029/2020wr028095) (abstract-verified).
- Euler-Net: recursive deep-learning forecasts "suffer from error accumulation" — [ESS Open Archive 2026](https://doi.org/10.22541/essoar.15003487/v1).
- Kang 2026: baseline LSTMs showed "catastrophic failures (NSE < 0)" at some USCRN stations/layers — [Water Resour. Res. 2026](https://doi.org/10.1029/2025wr043099) (abstract-verified).
- Site dependence of the persistence advantage (Cook Farm vs Bushland, tea vs grassland): "the learned model's advantage over persistence is site-dependent" — [Research Square 2026](https://doi.org/10.21203/rs.3.rs-10595730/v1).
- Pavement analog: ML value emerges only at longer horizons and greater depths in a continental climate — [Transp. Infrastruct. Geotech. 2026](https://doi.org/10.1007/s40515-026-01026-y).

### Inferences
- A Jan-Apr 2025 record (about four months, with Kolkata moving from dry winter to hot pre-monsoon) is a short deployment with a regime change, so published cold-start caveats apply to any data-driven comparator and to twin calibration; persistence is immune to this. This is inference, not a cited result.

### Gaps
- No direct season-shift test (train winter, test hot/dry) located. Worth a targeted search for "temporal generalization", "drought year", "out-of-sample year" in USCRN LSTM papers; sources were blocked beyond abstracts.

---

## Overall judgement for the twin result (inference, not cited)
- Typical or outlier? Persistence beating a non-persistence-initialised model at 6-72 h on in-situ sensors at 15 cm during a dry/pre-monsoon period is typical of the few papers that actually test it (rows A1, A2, A5), and the 1.6-2.1x ratio sits near the Bushland GB/persistence ratio (about 1.8x). The twin is therefore not an outlier relative to the explicit-persistence literature. It would be an outlier only relative to the larger body of papers that report R2 or ML-vs-ML gains without a persistence baseline, which are not comparable.
- What would make the comparison credible: report skill = 1 - MAE_twin/MAE_persistence per horizon, add a persistence-plus-physics-increment ("residual") or data-assimilated variant (the published routes to beat persistence: ViT residual learning; Fang and Shen data integration), add forecast rainfall, and report a Diebold-Mariano test as the Cook Farm/Bushland preprint does.

## Source reachability log
- Worked: api.openalex.org, api.crossref.org, export.arxiv.org (API only), WebSearch.
- Blocked (proxy/DNS): arxiv.org (abs/pdf), ar5iv, pmc.ncbi.nlm.nih.gov, portalcientifico.upm.es, hess.copernicus.org, mdpi.com, nature.com, semanticscholar, europepmc. If these hosts were allowed, the first full-text checks should be arXiv 2610.30971 (per-horizon MAE), Research Square 10.21203/rs.3.rs-10595730/v1 (units/horizon), arXiv 2610.07060 Table S1, and PMC13578431 (Egypt IoT soil moisture MAE).
