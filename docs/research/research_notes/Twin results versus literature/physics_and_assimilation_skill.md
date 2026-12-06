# Physics-based and data-assimilation soil moisture models: published skill, forecast persistence, and error sources (benchmark for a one-layer FAO-56 bucket + scalar EKF twin)

Method and evidence labels. Search used the OpenAlex API (works search, abstracts reconstructed from OpenAlex inverted indexes) and Crossref. Publisher full-text hosts (Copernicus/HESS, Wiley/AGU, etc.) were NOT reachable from this session (DNS failure), so no full text was read. Every number below is therefore **abstract-verified** (the figure appears in the abstract text returned by OpenAlex for that DOI) unless marked "metadata only" (title/venue/year only, abstract missing in OpenAlex, no numbers taken). Nothing is "full-text-verified". Where I infer something, it is in the Inferences subsection. Papers dated 2005-2026; many 2026 items are brand-new, have 0 citations and some are preprints (flagged). The user's own reference to Ines et al. 2013 in Agricultural and Forest Meteorology was not found; the Ines et al. 2013 paper I could retrieve is in Remote Sensing of Environment (cited below).

Quick framing for the report writer: the user's twin reports MAE 1.6-2.1x persistence at 6/24/72 h, with no rain/irrigation record, Hargreaves ET0, 15 cm capacitive sensors in Kolkata, Jan-Apr 2025, and 1.0-1.6 pp/day of positive increments (unrecorded wetting). The literature below says this is the typical, expected outcome, not an anomaly, but there is almost no published head-to-head "bucket+KF vs persistence at 6-72 h with unknown irrigation" comparison. That specific comparison is a genuine gap.

---

## 1. How well do FAO-56 / simple water-balance / crop-model simulations match in-situ soil moisture, and how much do missing irrigation/rain records degrade them?

### Takeaway
Calibrated process models with measured irrigation and rain typically report soil-water RMSE of about 0.02-0.06 m3/m3 (or 10-12% relative) for season-long simulation against sensors. The published evidence on missing irrigation is mostly indirect (satellite irrigation-retrieval studies and synthetic experiments), but it consistently shows that unknown irrigation timing is a dominant, first-order error source: in one synthetic assimilation study unknown timing raised annual irrigation-estimate bias from 0.45% to 23% and cut R2 from 0.97 to 0.36. I found no paper that reports a clean "same model, with versus without irrigation record" soil-moisture RMSE table for a point sensor.

### Cited Findings

Evidence table A: process-model skill against in-situ soil water (all abstract-verified; "known inputs" means measured irrigation/rain were used as forcing).

| # | Model / setting | Reported skill (verbatim numbers) | Inputs known? | Source |
|---|---|---|---|---|
| A1 | SWAP, summer maize, saline region, Shaanxi China, calibration | RMSE < 0.05 cm3/cm3, MRE < 15% for soil water content | Irrigation scheduled/known (experiment) | [IJABE 2020](https://doi.org/10.25165/j.ijabe.20201303.5218) |
| A2 | AquaCrop v4, winter wheat, Birjand Iran, salinity x deficit irrigation, calibration+validation | Mean soil-water RMSE 11.8%, d=0.79, R2=0.61 (soil salinity RMSE 24.4%) | Known irrigation treatments | [Irrig. Drain. 2016](https://doi.org/10.1002/ird.1953) |
| A3 | AquaCrop, winter wheat, Central Anatolia Turkey, 4 irrigation regimes | Mean root-zone SWC RMSE 21.1 mm; EF 0.74, d 0.93 for SWC (moderate accuracy at 90 cm) | Known irrigation treatments | [Tarim Bilimleri Dergisi 2018](https://doi.org/10.15832/ankutbd.446438) |
| A4 | AquaCrop, cotton, Syria, drip deficit irrigation, validation | Canopy cover RMSE 6.5%, ETa RMSE 25 mm; soil water in 0.6 m "close in the general trend" (no SWC RMSE in abstract); overestimates WUE under deficit | Known irrigation treatments | [Span. J. Agric. Res. 2011](https://doi.org/10.5424/sjar/20110904-358-10) |
| A5 | HYDRUS-1D, 17 sites, Hetao irrigation district, multi-depth 0-80 cm, calibrated | RMSE 0.017-0.056 cm3/cm3 before assimilation | Calibrated against multi-depth field data | [Agriculture 2025](https://doi.org/10.3390/agriculture15121320) |
| A6 | HYDRUS-2D, maize, non-irrigated site, Hungary, 3 years | R2 0.65 (10 cm) and 0.81 (60 cm) in 2021, 0.51/0.50 in 2022, 0.38/0.72 in 2023 (RMSE reported but numbers not in abstract). Notably poor and year-variable at 10 cm | Rainfed, rain measured | [Agriculture 2024](https://doi.org/10.3390/agriculture14081340) |
| A7 | HYDRUS-1D, tea plantation and grassland, 10 layers 0-100 cm, northern China, 3 years | R2 0.739 (tea) and 0.878 (grassland) | Measured met + soil | [Agronomy 2025](https://doi.org/10.3390/agronomy15081973) |
| A8 | FAO (black-box, FAO-56 type) vs SWAP (Richards), wine grapes, 2005-2006 | Both "satisfactorily simulated soil water content", comparable cumulative ET; similar behaviour for scheduling irrigation | Irrigation known | [J. Irrig. Drain. Eng. 2011](https://doi.org/10.1061/(asce)ir.1943-4774.0000435) |
| A9 | Grid-to-Grid national hydrological model vs neutron-probe, 85 GB sites | Pearson r > 0.7 at 77% of sites but median bias -12 cm/m and over-predicted variability; "useful for relative wetness, not soil moisture content values" | No irrigation; gridded rainfall | [J. Hydrol. Reg. Stud. 2024](https://doi.org/10.1016/j.ejrh.2024.101735) |
| A10 | Bayesian linear water-balance model (simple, precipitation + humidity + satellite SWI), UK cosmic-ray sensors | Explains about 70% of daily variance, RMSE 0.05 m3/m3 | Gridded precip (radar), no irrigation | [HESS 2024](https://doi.org/10.5194/hess-28-4819-2024) |
| A11 | SWIM 2 (FAO-based soil water balance + DREAM(ZS) Bayesian inversion), 18 vegetable cycles, Flanders, with in-situ precipitation | "Robust soil moisture predictions for a 7-day horizon, with accuracies comparable to sensor measurements"; improves within first 20 calibration days; 12 parameters estimated; independent soil samples and known error covariance essential to correct sensor bias. No RMSE in abstract | Measured precipitation (explicitly "in situ precipitation data") | [WRR 2026](https://doi.org/10.1029/2025wr041324) |
| A12 | Benchmark-aware EnKF, layered soil-water-nutrient model, maize, Lawra Ghana, 2025, 10/30/60 cm | Open-loop soil-moisture RMSE 0.0902 m3/m3 (MAE 0.0801); validation-period open-loop RMSE 0.1038. Aggregate NSE stayed negative | Irrigation and fertilizer event logs and management records included | [Agric. Environ. Sustain. 2026](https://doi.org/10.1016/j.ages.2026.100029) |

Evidence about missing / unknown irrigation and rain (Table B):

| # | Finding | Source |
|---|---|---|
| B1 | Synthetic particle-batch-smoother study with 1 km SMAP-Sentinel-1 style observations: known irrigation timing gives mean annual irrigation-estimate bias 0.45% and R2 0.97; "Unknown irrigation timing can significantly deteriorate the model performance, resulting in an increased mean annual bias to 23% and decreased mean R2 to 0.36". Real-world run underestimates observed irrigation water use by 18.6% even when timing is known. Observation noise barely mattered except for sampling gaps > 12 days | [WRR 2023](https://doi.org/10.1029/2022wr033342) |
| B2 | Earlier synthetic study (same method family): noise-free daily observations give seasonal bias 0.66%, r 0.95; SMAP-like noise (0.04 cm3/cm3) plus irregular overpasses give bias < 1% but r only 0.69; imposed systematic model-observation biases "markedly degraded performance"; authors state broad applicability "is contingent upon identifying new method(s) of determining irrigation schedule" | [JAMES 2019](https://doi.org/10.1029/2019ms001797) |
| B3 | Sampling-resolution study: noise-free retrieval good (F-score > 0.8, r > 0.8) only with temporal sampling up to 3 days; irrigation amounts systematically underestimated for sampling > 1 day; random errors in the soil-moisture series had a stronger negative impact than coarse resolution (Pearson R always < 0.85) | [Int. J. Appl. Earth Obs. Geoinf. 2022](https://doi.org/10.1016/j.jag.2022.102979) |
| B4 | Sentinel-1 500 m irrigation detection against farmer-reported irrigation at 3 German sites: mean event-detection F-score 0.77, irrigation-amount correlation 0.64. The retrieval has to model ET and drainage losses explicitly because they "may significantly influence sub-daily soil moisture variations" | [Remote Sens. 2021](https://doi.org/10.3390/rs13091727) |
| B5 | Ebro basin SM_Delta and SM_Inversion irrigation estimates: Pearson R 0.67 and 0.71, bias -4.99 and -4.75 mm/15 days at district scale; both methods "erroneously retrieve irrigation over rainfed pixels" and pixel-scale consistency between methods is limited | [Agric. Water Manage. 2024](https://doi.org/10.1016/j.agwat.2024.108773) |
| B6 | FEST-EWB model in Doukkala Morocco, irrigation volumes: LST assimilation relative error 1.5%; FAO threshold scheduling overestimated by 15%; assimilating coarse SMAP-Sentinel-1 soil moisture gave relative error of -80% (coarse pixel, low revisit) | [WRR 2025](https://doi.org/10.1029/2024wr038926) |
| B7 | Noah-MP with an irrigation module plus Sentinel-1 backscatter assimilation, Po basin: irrigation modeling improves seasonal soil-moisture variation, but "cannot significantly improve short-term or interannual variations in soil moisture"; when both irrigation modelling and DA are on, soil-moisture updates are limited and simulated irrigation reduced | [JAMES 2024](https://doi.org/10.1029/2024ms004433) |
| B8 | Land-data-assimilation study: adding gauge/satellite precipitation corrections raises soil-moisture anomaly correlation by dR about 0.06; assimilating AMSR-E retrievals adds dR about 0.08; both together dR about 0.13 (baseline MERRA root-zone R = 0.47 vs SCAN). Shows forcing (rain) error and state updating contribute independent information | [J. Hydrometeorol. 2011](https://doi.org/10.1175/jhm-d-10-05000.1) |
| B9 | Rainfall-forcing vs model-error comparison (NASA Catchment LSM, Oklahoma): the stochastic perturbation method then used in GEOS-5 LDAS "poorly describes the uncertainty in the predicted soil moisture" even combined with rainfall perturbations (abstract truncated at the point where parameter perturbations are discussed) | [HESS 2012](https://doi.org/10.5194/hess-16-3499-2012) |
| B10 | USDA operational two-layer Palmer model driven by precipitation/temperature "suffers from well-known errors arising from uncertainty in model forcing data and highly simplified model physics"; EnKF assimilation of AMSR-E used to correct these | [IEEE JSTARS 2009](https://doi.org/10.1109/jstars.2009.2037163) |
| B11 | Crop-simulation counter-evidence that soil-moisture error may matter less for decisions: in a Nebraska maize case study, even very large errors in soil texture and in measured daily water fluxes changed water use by only 11 ha-mm and profit by 27 USD/ha; choice of irrigation strategy mattered far more | [Adv. Water Resour. 2021](https://doi.org/10.1016/j.advwatres.2021.103982) |
| B12 | Critical review of agricultural digital twins: lists "records of what was actually done in the field are often incomplete", sensor/model depth mismatch, hard-to-identify parameters and biased observations as the main practical obstacles; assimilation gains are shown for specific estimation tasks but "not necessarily for whole-farm outcomes". Preprint-like 2026 journal, 0 citations | [IJRAR 2026](https://doi.org/10.56975/ijrar.v13i4.341878) |
| B13 | Dynamic neural network trained to give 1-day-ahead soil moisture from past soil moisture, precipitation and climate gave R2 > 0.94 at three sites; used in AquaCrop-simulated predictive irrigation (20-46% water saving vs rule-based) | [Sensors 2018](https://doi.org/10.3390/s18103408) |

### Inferences
- Season-long RMSE for well-forced, calibrated process models clusters around 0.02-0.06 m3/m3 (A1, A5, A10). Errors of that size are comparable to the typical day-to-day change a sensor sees, so a model that is only this accurate in absolute terms cannot beat persistence at 6-72 h unless it captures event timing (rain/irrigation). That is the mechanism most consistent with the user's 1.6-2.1x persistence MAE ratio. This is my inference, not a statement made by any single paper.
- B1/B2 support the user's diagnosis: with unknown irrigation timing a water-balance model cannot reproduce wetting steps, and the filter must absorb them as innovations. The synthetic numbers are for irrigation-amount retrieval, not point soil-moisture RMSE, so they cannot be transferred as a direct error budget.
- B11 is the main caveat for any "irrigation record is essential" claim: a soil-moisture error that large may still not matter for scheduling decisions in a given setting. The user's metric (forecast MAE vs persistence) and the decision value of the twin are different things.
- A11 (SWIM 2) is the closest published analogue to the user's twin (FAO-based balance + real-time sensor fusion), but it used measured precipitation and a Bayesian multi-parameter inversion, and it reports "comparable to sensor accuracy" at 7 days in the abstract without (in the abstract) a persistence comparison. Full text would be needed to see whether persistence was benchmarked.

### Gaps
- No paper found that isolates "same FAO-56/bucket model, with versus without irrigation/rain forcing" and reports point-sensor RMSE for both. Full text of A11 (SWIM 2), A12 and the Hungarian HYDRUS paper may contain such comparisons but was unreachable.
- Quantitative RMSE for FAO-56 single-layer bucket (not dual Kc, not SWAP/HYDRUS) vs capacitive sensors at 10-20 cm was not found in abstracts; Paredes/Pereira "SIMDualKc"-type papers mostly report ET and yield, and the retrieved dual-Kc review (Agric. Water Manage. 2020, [DOI](https://doi.org/10.1016/j.agwat.2020.106357)) had no abstract in OpenAlex (metadata only).
- Studies on monsoon-region Indian farms with soil-moisture-model validation were not surfaced.

---

## 2. EnKF/EKF assimilation of in-situ or satellite soil moisture: RMSE gains, baselines used, and whether skill persists beyond the analysis time

### Takeaway
Sequential assimilation almost always beats open-loop, with headline gains from about 10% error reduction (global land reanalysis) to about 63% (single-farm EnKF with event logs, RMSE 0.0902 to 0.0336 m3/m3). But almost none of the retrieved studies benchmark against persistence of the observation, and the only forecast-lead-time numbers found show rapid error growth (0.0176 m3/m3 at 1 day to 0.0687 at 7 days in one 2026 field EnKF study). Several studies show the update can degrade skill when error assumptions, linearisation or bias are wrong, and surface-only updates propagate poorly into the root zone in simple bucket-type models.

### Cited Findings

Evidence table C: assimilation results.

| # | Study | Result (verbatim numbers) | Baseline compared | Source |
|---|---|---|---|---|
| C1 | EnKF, field maize Ghana 2026, 10/30/60 cm sensors + logs | Full-period RMSE 0.0902 to 0.0336 m3/m3, MAE 0.0801 to 0.0297; validation RMSE 0.1038 to 0.0386. **Forecast RMSE 0.0176 m3/m3 at 1 day rising to 0.0687 at 7 days.** Daily updating degraded more than hourly updating. NSE still negative; authors call it "drift correction and short-horizon diagnostic state estimation" | Open loop only (abstract mentions "benchmark-aware", but persistence is not stated in the abstract) | [Agric. Environ. Sustain. 2026](https://doi.org/10.1016/j.ages.2026.100029) |
| C2 | HYDRUS-1D + EnKF with satellite-derived surface SM and ground obs, Hetao | Errors reduced from 0.017-0.056 to 0.008-0.017 cm3/cm3; greatest gain at 0-20 cm; accuracy declines slightly with depth | Open-loop HYDRUS only | [Agriculture 2025](https://doi.org/10.3390/agriculture15121320) |
| C3 | SEKF vs EnSRF, Meteo-France ISBA, 12 SMOSMANIA sites, 5 cm obs assimilated, 30 cm evaluated | "The two methods perform similarly and improve on the open loop." Both degrade in water-stressed conditions: EnSRF by a dry bias, SEKF by over-sensitive Jacobian. Simple rainfall error model "not advantageous in our real experiments" (EnSRF might win only if rainfall uncertainty were accurately captured). Less severe at wetter sites | Open loop | [HESS 2015](https://doi.org/10.5194/hess-19-4811-2015) |
| C4 | EnKF, capacitance probes, corn field, CLM2.0 | Best assimilation frequency about 1-2 weeks if bias correction applied; bias correction "greatly improved" estimate; innovation propagation to other layers "insufficient"; zero-initialised persistent bias model could not estimate bias in unobserved layers | Bias-blind vs bias-aware | [WRR 2007](https://doi.org/10.1029/2006wr005100) |
| C5 | Synthetic identical-twin study of wrong model-error assumptions | "inappropriate model error assumptions can lead to circumstances in which the assimilation of surface soil moisture observations actually degrades the performance of a land surface model (relative to open-loop)" | Open loop | [J. Hydrometeorol. 2006](https://doi.org/10.1175/jhm499.1) |
| C6 | Hydrologic-model EnKF/PF comparison (HBV): EnKF best at low ensemble size; rainfall error could be estimated in synthetic runs "when the soil is not too dry and the measurement error on the discharge is not dominant" (streamflow application, not soil moisture) | None stated | [WRR 2006](https://doi.org/10.1029/2005wr004093) |
| C7 | LETKF, SMAP and ASCAT into JULES, CONUS warm seasons 2015-2019 | SMAP: temporal anomaly correlation gain dR about 0.05 (surface) and about 0.03 (root zone) vs model-only | Open loop | [Remote Sens. Environ. 2020](https://doi.org/10.1016/j.rse.2020.112222) |
| C8 | Norwegian climate model land reanalysis (CCI soil moisture, 30-member offline CLM) | SM error reduced by 10.5% vs independent observations; S2S hindcast error reduction by "up to 2.5-mo..." (truncated in OpenAlex; do not quote beyond that) | Non-assimilating land state | [Clim. Dyn. 2024](https://doi.org/10.1007/s00382-024-07444-3) |
| C9 | Coupled TOPLATS-WOFOST EnKF OSSE, Belgium | Under realistic conditions (biweekly obs, 5 vol% noise) "an improvement in the model results can be expected"; soil-moisture profile "does not necessarily improve through the assimilation of LAI"; need both observations | OSSE open loop | [WRR 2007](https://doi.org/10.1029/2006wr004942) |
| C10 | DSSAT-CSM EnKF with AMSR-E soil moisture + MODIS LAI, Iowa maize yield 2003-2009 | Yield R 0.47 (open loop) to 0.50 (SM), 0.51 (LAI), 0.65 (both); RMSE reduced by 1.1 Mg/ha (SM) and 1.8 (both). Authors note updating root zone from near-surface obs in very wet conditions "could increase the modeled percolation causing excessive N leaching"; rescaling AMSR-E to model climatology did not help because the model is itself biased. This is the Ines et al. 2013 RSE paper | Open loop | [RSE 2013](https://doi.org/10.1016/j.rse.2013.07.018) |
| C11 | DSSAT + ESA CCI soil moisture assimilation, drought monitoring | "soil moisture estimates were significantly improved", root zone agreed better with in-situ; drought index improved by at least one level (no RMSE in abstract) | Open loop | [Remote Sens. 2022](https://doi.org/10.3390/rs14133187) |
| C12 | SMAP into AquaCrop via EnKF, European croplands 2015-2023 (2026) | Direct surface assimilation improves topsoil (0-30 cm) only; AquaCrop's "cascading, threshold-based soil water balance exhibits much weaker short-term vertical coupling than in situ observations", limiting downward propagation. Best RZSM from exponentially filtered SMAP (0-60 cm target depth), gains expressed as "widespread increases in anomaly correlation". Effects on canopy cover/biomass "limited" | Open loop | [JAMES 2026](https://doi.org/10.1029/2026ms005919) |
| C13 | Sentinel-1 backscatter into AquaCrop (LIS) | "mixed results for RMSE and Pearson's correlation, with slight overall improvements in the (anomaly) correlations" | Open loop vs in-situ and SMAP | [JGR-Biogeosci. 2024](https://doi.org/10.1029/2024jg008231) |
| C14 | Tipstar potato digital twin, Dutch fields, soil-moisture assimilation | "data assimilation with soil moisture does not significantly improve predicted yield accuracy" (3 datasets) | Open loop | [Wageningen eBook 2025](https://doi.org/10.1163/9789004725232_165) |
| C15 | Simple exponential-filter (SWI) from surface to root zone, SW France 13 stations | Recursive filter with time constant T optimised via Nash-Sutcliffe; "in general... agree well with reference root-zone soil moisture" (numbers truncated). Method is the cheap baseline many EnKF papers use | In-situ profile | [HESS 2008](https://doi.org/10.5194/hess-12-1323-2008) |
| C16 | Soil moisture memory review | Mechanisms, drivers and depth dependence of SM memory (no numbers). Relevant because memory sets how long an analysis increment lasts | n/a | [Rev. Geophys. 2024](https://doi.org/10.1029/2023rg000828) |

Forecast skill beyond the assimilation time (the specific question about 1-7 days):
- Only C1 gives an explicit lead-time curve for an assimilation-based field twin (1 d 0.0176 to 7 d 0.0687 m3/m3, a 3.9-fold increase). Its abstract says forecast error "increased with lead time" and NSE stayed negative; it does not state a persistence comparison.
- Groundwater analogue (not soil moisture): daily EnKF assimilation of piezometric heads gave benefits still visible 10 days after the update, 1- and 10-day predictions better with parameter updating ([WRR 2011](https://doi.org/10.1029/2010wr009480)). Different physics (slow groundwater), only suggestive.
- SWIM 2 claims 7-day soil moisture predictions "with accuracies comparable to sensor measurements" ([WRR 2026](https://doi.org/10.1029/2025wr041324)); no numeric RMSE or persistence comparison in the abstract.
- Most other assimilation papers evaluate analysis (nowcast) skill against in-situ data, not forecast skill.

### Inferences
- The size of the user's EKF improvement relative to open loop cannot be judged "typical" from a persistence baseline, because the literature mostly benchmarks against open loop. Reported open-loop-to-analysis gains (about 10% up to about 63%) are all in settings where the observation itself is assimilated at or near evaluation time, so the analysis trivially tracks the sensor; they say little about forecast skill relative to persistence.
- C1 is the closest reported lead-time numbers. If its 1-day RMSE of 0.0176 m3/m3 is compared with typical day-to-day sensor change, it is still not clear it beats persistence; I cannot say, and the paper's abstract does not.
- C3/C5/C12 together suggest why a scalar EKF in a one-layer bucket can fail to add value over persistence at 6-72 h: the Jacobian (sensitivity) of a threshold-based bucket is state-dependent and can be wrong under dry conditions; a mis-specified process-noise Q lets the filter chase unrecorded wetting events rather than treat them as inputs.

### Gaps
- No retrieved paper reports persistence as the benchmark for a Kalman-filter-assisted bucket at 6/24/72 h. The closest persistence-aware papers are data-driven (Question 7).
- Lead-time curves for EKF/EnKF with real field sensors are essentially limited to C1 and SWIM 2; full texts were unreachable.
- Particle filter and variational (4D-Var) soil-moisture assimilation for field-scale bucket models: only synthetic irrigation-retrieval particle smoothers (B1, B2) and a thesis-level PF/EnKF/MLEF/VAR streamflow comparison (UConn dissertation, not read in detail) were found; no root-zone soil-moisture RMSE tables.

---

## 3. Online/joint state-parameter estimation (adapting Kc, hydraulic parameters; dual-state-parameter EnKF) and identifiability

### Takeaway
Joint state-parameter EnKF works well in identical-twin experiments with one or two parameters but degrades as the number of free parameters grows or when parameters are correlated, and needs constraints or wide initial spreads; real-data field studies report improved fit but with strong model-structure dependence. I found no published scalar-state EKF with an online FAO-56 Kc, so the user's "online crop coefficient" configuration has no direct published comparator in my results.

### Cited Findings
- Identical-twin EnKF, three hydraulic parameters (Ks, suction, texture parameter): single-parameter estimation converged, "increasing the number of imperfect parameters leads to a decline in the estimation performance", with three parameters "not all parameters were estimated successfully"; adding constraints between parameters made estimation succeed even with temporally sparse observations — [HESS 2011](https://doi.org/10.5194/hess-15-2437-2011).
- Flux-PIHM synthetic EnKF with 6 parameters and multivariate obs (discharge, water table, soil moisture, LST, fluxes): all parameters recovered, but "strong interaction between the van Genuchten parameters alpha and beta, and between land surface and subsurface parameters"; soil moisture alone was not sufficient, discharge, soil moisture and LST were the most critical observations — [WRR 2014](https://doi.org/10.1002/2013wr014070).
- Dual standard-unscented Kalman filter (DSUKF) vs dual EnKF for Richards equation (synthetic, near-surface observations): DSUKF reduces state uncertainty "for any initial wrong parameterization" at lower cost than a 25-member dual EnKF — [HESS 2014](https://doi.org/10.5194/hess-18-2521-2014).
- Real data, VIC-3L and CLM, 5-month SPADE sensor assimilation at 5/20/50 cm: EnKF with state augmentation or dual estimation performed best, "in close agreement with the PF using MCMC resampling"; differences between the two land models were "much larger than the discrepancies among the four data assimilation methods" (i.e., model structure dominates the choice of filter); VIC-3L showed large systematic underestimation of 50 cm storage — [HESS 2017](https://doi.org/10.5194/hess-21-4927-2017).
- SWIM 2 estimates 12 soil and crop parameters of an FAO-based balance with DREAM(ZS) and reports parameter correlations and probability distributions; predictive precision improved "substantially" within the first 20 calibration days; knowledge of the error covariance and independent soil samples were "essential to correct for sensor bias" — [WRR 2026](https://doi.org/10.1029/2025wr041324).
- Joint recharge/conductivity EnKF (groundwater analogue): wrong prior structural assumptions can produce a model that "meets the observations but has very poor predictive power" (recharge field resembling the conductivity field) — [HESS 2016](https://doi.org/10.5194/hess-20-555-2016). This is the standard equifinality warning for joint estimation.
- Bias-aware EnKF in corn field (capacitance probes): zero-initialised persistent bias model unable to estimate bias where no observations exist — [WRR 2007](https://doi.org/10.1029/2006wr005100).
- 2026 review: "parameters can be difficult to identify, observations may be biased, models may omit important processes" as barriers for digital twins — [IJRAR 2026](https://doi.org/10.56975/ijrar.v13i4.341878).
- Model-error assumptions can flip assimilation from helpful to harmful — [J. Hydrometeorol. 2006](https://doi.org/10.1175/jhm499.1).

### Inferences
- With a one-layer bucket, Kc, field capacity, wilting point, drainage coefficient and the unmodelled input (irrigation/rain) are all partly aliased in the same observable (the sensor trace). Adjusting Kc online when the real driver is unrecorded wetting can make Kc absorb input error and drift; this matches the user's observation that dry-down did not scale with ET0 on one farm. This is my inference, consistent with the identifiability warnings above, not a published finding about FAO-56 Kc.
- State augmentation with a random-walk Kc is the standard approach, and the literature (HESS 2011, WRR 2014) indicates it should be limited to one or two parameters and constrained, supporting a restricted online-Kc design.

### Gaps
- No paper found for online Kc estimation by Kalman filter against soil-moisture sensors (queries: "crop coefficient estimation Kalman filter soil moisture FAO-56 adaptive" returned unrelated items). Remote-sensing-based Kc (NDVI, SEBAL) is a different literature not explored here.
- No quantitative identifiability metric (e.g., Fisher information) for FAO-56 bucket parameters retrieved.

---

## 4. Hargreaves-Samani vs Penman-Monteith ET0: bias/RMSE, humid-subtropical/eastern India, and effect on the soil-water balance

### Takeaway
Published comparisons show Hargreaves-Samani (HS) is climate-dependent: it overestimates PM in some humid/SW China regions, underestimates in southern Malawi, and its performance is poor where humidity/wind/radiation depart from the arid-coast conditions of its calibration. I found no abstract-verified study for eastern India or Kolkata, and no paper that propagates HS ET0 error into simulated root-zone soil moisture error.

### Cited Findings
- Southwestern China, 90 stations, 50 years: "HS, PT, and Abt overestimated PET, while others underestimated"; in Sichuan basin Mak, Abt and HS gave similar estimates to PM — [Water 2017](https://doi.org/10.3390/w9100734).
- Southern Malawi (humid-ish subtropical, 1971-2007): lack of wind/vapour pressure data did not significantly affect PM ET0, but "the HAG and PT methods significantly underestimated the PM" and PM with estimated inputs still outperformed both — [Hydrol. Res. 2012](https://doi.org/10.2166/nh.2012.224).
- Southeast Brazil (HS calibration study): mean absolute error vs PM in mm/day: PM with limited data 1.46, original HS 0.68, linear-regression-adjusted 0.53 — [Res. Soc. Dev. 2020](https://doi.org/10.33448/rsd-v9i8.4811).
- West Africa (tropical, temperature-only): HS "which cannot respond to varying daily u2" had MBE 0.02-0.63 mm/day and modified efficiency E1 0.14-0.95 depending on wind speed assumed, whereas a wind-calibrated HS had MBE -0.05 to 0.01 mm/day and E1 0.83-0.98 — [Int. J. Agron. 2014](https://doi.org/10.1155/2014/402809).
- Portugal (Mediterranean): calibrating the HS radiation coefficient kRs per site is recommended; standard value less appropriate — [Agriculture 2021](https://doi.org/10.3390/agriculture11020124).
- Sudan: HS (HAR-85) error can be expressed as a function of latitude, longitude, altitude and monthly rainfall; seasonal adjustment models proposed — [Hydrol. Process. 2023](https://doi.org/10.1002/hyp.14790).
- India/humid, single low-quality source: a 2025 IJISRT note for Annamalai Nagar (humid, southern India) reports Hargreaves ET0 of 12.08 mm/day vs PM 4.7 mm/day. **This Hargreaves value is physically implausible for a daily mean (above any plausible ET0 anywhere) and the source is a low-visibility venue (3 citations); do not use it as evidence** other than to note that its qualitative claim (HS insensitive to humidity and wind, poor in humid regions) agrees with FAO guidance — [IJISRT 2025](https://doi.org/10.38124/ijisrt/25mar129).
- Bangladesh (adjacent to West Bengal), 15 empirical models vs PM, 1981-2018: monthly PM peaks in April and is lowest in January; Abtew model gave R2 above 0.85 as best alternative; abstract does not report HS-specific numbers — [Heliyon 2021](https://doi.org/10.1016/j.heliyon.2021.e07487).
- Iran HS vs FAO-PM temperature methods, wide range of climates ([Agric. Water Manage. 2013](https://doi.org/10.1016/j.agwat.2012.12.019)) and a multi-climate HS parameterisation paper ([Agric. Water Manage. 2020](https://doi.org/10.1016/j.agwat.2020.106210)): metadata only, no abstract in OpenAlex, no numbers taken.
- India-wide PM ET0 near-real-time product (IMD GFS + INSAT-3D insolation, 12.5 km): monthly mean ET0 across India 10-400 mm, peaking in May, falling in June with monsoon onset — [Earth Sci. Inform. 2023](https://doi.org/10.1007/s12145-023-01197-z). Relevant to the user's Jan-Apr window (rising ET0, pre-monsoon), but not an HS evaluation.
- Effect on soil-water balance: the only closely related finding is a Nebraska simulation where even "very large errors" in daily water flux measurements changed irrigation water use only slightly (11 ha-mm) — [Adv. Water Resour. 2021](https://doi.org/10.1016/j.advwatres.2021.103982). Not an ET0 error propagation study.
- A cosmic-ray-neutron / Bayesian model study notes dependence on precipitation and humidity but does not test ET0 methods — [HESS 2024](https://doi.org/10.5194/hess-28-4819-2024).

### Inferences
- In Kolkata (humid subtropical, coastal-influenced), January-April has dry winters turning to hot pre-monsoon, with humidity changes and sea-breeze wind. HS has no humidity/wind term, so day-to-day correlation with PM is likely modest even if the seasonal mean is acceptable. This follows from the structure of the equation (temperature range and extraterrestrial radiation only) and from the climate-dependence in the studies above; no Kolkata-specific number was found.
- The user's observation that dry-down did not scale with ET0 on one farm is plausible if HS ET0 is a poor day-to-day proxy, but also plausible from sensor/irrigation causes. These cannot be separated from the literature alone.

### Gaps
- No abstract-verified HS vs PM RMSE/MBE for West Bengal/Kolkata, Gangetic plain, or Bangladesh delta; the OpenAlex search returned irrelevant results for those queries.
- No study quantifying how a given ET0 RMSE (mm/day) translates into soil-moisture RMSE (m3/m3) for a bucket model. A back-of-envelope conversion would depend on root depth and is outside published evidence found here.

---

## 5. Capacitive sensor issues that affect model-sensor comparison

### Takeaway
Low-cost capacitive sensors can reach RMSE around 0.03-0.05 m3/m3 after soil-specific calibration but show sensor-to-sensor variability (CV 6.5-16%), texture dependence, temperature-induced diurnal artefacts and large field variability, all of which are comparable to or larger than the day-to-day signals a bucket model is asked to predict.

### Cited Findings
- SKU:SEN0193 low-cost capacitive sensor, lab calibration: RMSE of manufacturer function 0.09 cm3/cm3 over dry-to-saturated range vs 0.05 in the field-capacity range; SM-200 manufacturer function 0.07/0.08; soil-specific SM-200 calibration 0.06/0.03 — [Agriculture 2019](https://doi.org/10.3390/agriculture9070141).
- Same sensor family, 12 sensors, loamy silt: R2 0.85-0.87, RMSE 4.5-4.9% with a generalised function; sensor-to-sensor CV 10-16% above 30% moisture and 6.5-10.3% at lower moisture — [Sensors 2025](https://doi.org/10.3390/s25020343).
- 63 SKU:SEN0193 sensors: individual calibration plus two simplified methods (universal; single-point in dry soil); sensors captured daily and seasonal oscillations from solar radiation and precipitation in the field — [Sensors 2023](https://doi.org/10.3390/s23052451).
- Arduino-based SKU:SEN0193 across clay loam, sandy loam, silt loam: response "differs from each other" and "greatly influenced by different soil textures"; texture-specific calibration needed (R2 >= 0.89 polynomial) — [J. Hydrol. Hydromech. 2022](https://doi.org/10.2478/johh-2022-0014).
- Lab comparison of SMEC300, SM100 (capacitive) and YL100, YL69 (resistive): SM100 RMSE 2.36% and SMEC300 2.88% after soil-specific calibration; YL100 5.21%, YL69 5.54%; capacitive sensors "responded reasonably" to temperature and salinity changes — [Sensors 2020](https://doi.org/10.3390/s20020363).
- Temperature: soil dielectric permittivity is linearly related to temperature with a soil-specific slope; correction using diurnal temperature and water-content cycles "significantly improved the physical meaning" of the water-content time series, particularly the daily cycles of near-surface probes — [Sensors 2012](https://doi.org/10.3390/s120709773).
- Low-cost soil-stick sensor in Thailand: 14-day field run vs TDR; a linear temperature compensation "reduced the diurnal temperature effects" (numbers not in retrieved abstract) — [ETASR 2025](https://doi.org/10.48084/etasr.9677).
- 2026 review: FDR capacitive sensor accuracy "highly susceptible to environmental interferences such as temperature, salinity (electrical conductivity), and soil type" — [Sensors 2026](https://doi.org/10.3390/s26113366).
- Drip-irrigated orchard, 57 capacitance sensors: "large sensor-to-sensor differences, even when installed at equivalent depth and coordinates relative to the drippers" — [Sensors 2020](https://doi.org/10.3390/s20185100).
- EC5 and 5TE sensors in urban soils: sensor-to-sensor variability and texture effects examined; field calibration needed (numbers not in abstract) — [Sensors 2020](https://doi.org/10.3390/s20226510).
- The SMAP accuracy requirement the field uses as a yardstick for soil moisture products is unbiased RMSE < 0.04 m3/m3 — [IEEE JSTARS 2021](https://doi.org/10.1109/jstars.2021.3124743).

### Inferences
- Sensor-side errors (0.03-0.05 m3/m3 calibration RMSE; temperature-driven diurnal swings) are of the same order as the 1.0-1.6 pp/day positive increments the user reports. Some of those "unrecorded wetting events" may be temperature or calibration artefacts rather than irrigation. Applying a temperature correction (e.g., the diurnal-cycle approach, Sensors 2012) or checking whether increments coincide with daytime heating would discriminate between the two. This is a suggestion for the report, not a published result.
- Because persistence uses the sensor itself, persistence is immune to sensor calibration bias while the physics model's absolute level is not, favouring persistence at short horizons.

### Gaps
- No Indian-soil (Kolkata alluvial) capacitive sensor temperature coefficients found.
- Sensor model of the user's farms not specified in the task, so the best-matching correction cannot be selected.

---

## 6. Digital-twin / irrigation-scheduling systems (IoT + FAO-56 + Kalman) and reported accuracy

### Takeaway
Reported systems are mostly simulation-validated or without point-sensor forecast metrics. The two best-matching real-field systems (SWIM 2, 7-day predictions; the Ghana EnKF, 1-7 day RMSE curve) use measured precipitation/irrigation. The JalRakshak FAO-56 EnKF twin is validated only in a simulation study.

### Cited Findings
- SWIM 2 digital twin: FAO-based balance + DREAM(ZS), 12 parameters, 18 vegetable cycles in Flanders with in-situ precipitation; 7-day predictions "comparable to sensor measurements" — [WRR 2026](https://doi.org/10.1029/2025wr041324); conference precursor with weather-forecast integration for irrigation advice and water-use-efficiency quantification — [EGU 2025](https://doi.org/10.5194/egusphere-egu25-4273).
- JalRakshak (2026): gateway-level framework using a "field-commissioned FAO-56 ensemble Kalman filter twin" for root-zone depletion, with physics-consistency anomaly detection; evaluated on 14,250 simulated maize seasons where the "field was simulated with the Richards equation, Feddes uptake and Priestley-Taylor evapotranspiration, not with the twin's equations"; single-probe detection of abrupt spoofs 100%, stuck probes 89/90, replays 87/90; "no slow drift" detected by one probe; two probes reach 100%; "Field and hardware validation are the next step" — [Acta Innovations 2026](https://doi.org/10.62441/actainnovations.vi.2634). Simulation only, 0 citations.
- Ghana EnKF digital-twin-style workflow: see C1 above — [Agric. Environ. Sustain. 2026](https://doi.org/10.1016/j.ages.2026.100029).
- Kalman filter with irrigation-cycle segmentation for edge soil-moisture prediction (wavelet change-point detection splits the series into irrigation-cycle subsequences, then autocorrelation features feed a KF with sliding window): claims "competitive prediction accuracy with substantially reduced computational cost" (no numbers in abstract); note that it detects irrigation events from the sensor series itself — [Front. Plant Sci. 2026](https://doi.org/10.3389/fpls.2026.1853119).
- Modular forecasting + advisory pipeline using USDA Cook Farm (3,346 instances) and SCAN Bushland (2,192): adding gridMET weather features improved Gradient Boosting holdout RMSE from 0.00260 to 0.00222 (about 14.6%); "the relative value of the learned model depends on..." (truncated). Preprint (Research Square), not peer reviewed — [Res. Square 2026](https://doi.org/10.21203/rs.3.rs-10595730/v1).
- Sensor-triggered irrigation reviews: IoT soil-moisture review synthesises six case studies with water savings 18-40% while maintaining yield, and lists FAO-56 balance, MPC, RL and fuzzy logic as control strategies (Zenodo preprint, 0 citations) — [Zenodo 2026](https://doi.org/10.5281/zenodo.20604934).
- Digital-twin cropping-system review: advises tests that "isolate each component's contribution" and that a twin "earns its place only when its continuing feedback loop delivers reliable benefits over a credible, simpler alternative" — [IJRAR 2026](https://doi.org/10.56975/ijrar.v13i4.341878). This is directly relevant to the user's persistence-comparison finding.
- ML + digital twin smart irrigation review (Southeast Asia focus) — [Digital Twin 2025](https://doi.org/10.1080/27525783.2025.2562418): qualitative.
- AquaCrop-OSPy (Kelly & Foster): open-source Python AquaCrop with irrigation-schedule optimisation notebooks; a software paper, no soil-moisture accuracy claims in the abstract — [Agric. Water Manage. 2021](https://doi.org/10.1016/j.agwat.2021.106976). A 2026 AquaCrop-OSPy rice study compares rain-aware and depletion-threshold rules on climate data only — [Akta Agrosia 2026](https://doi.org/10.31186/aa.29.1.18-23).
- AquaCrop in NASA LISF v7.5: ensembles from perturbing meteorological forcings and soil moisture give RZSM uncertainties "often greater in water-limited regions than elsewhere" — [GMD 2026](https://doi.org/10.5194/gmd-19-2551-2026).
- Low-cost-sensor irrigation context: soil-moisture-uncertainty effect on irrigation water use was marginal in a Nebraska simulation (B11) — [Adv. Water Resour. 2021](https://doi.org/10.1016/j.advwatres.2021.103982).

### Inferences
- No retrieved IoT + FAO-56 + Kalman paper reports a persistence or naive baseline for sensor forecasts. The user's persistence benchmark appears stricter than what most published twins report, so a persistence-relative ratio of 1.6-2.1x cannot be placed in a published range of the same metric.
- JalRakshak shows the field is using the FAO-56 + EnKF design as a plausibility/integrity layer (innovation monitoring) rather than as a forecaster that beats persistence; the user's twin could be positioned the same way.

### Gaps
- Real-farm quantitative accuracy (RMSE at 1-7 days) of FAO-56 + KF twins is not available in abstracts except Ghana C1.
- SWIM 2 numeric accuracy/persistence comparison requires full text.

---

## 7. Physics models failing to beat persistence or data-driven baselines at short horizons

### Takeaway
Persistence is a very strong short-horizon baseline for soil moisture. Two 2026 papers explicitly benchmark it: at 1 h it is nearly perfect (R2 0.9918), at 24 h a machine-learning model beats it only modestly (R2 0.8033 vs 0.7589), and HYDRUS-derived states added no significant improvement over persistence-plus-ML in a tea plantation at any of ten depths. I found no paper where a calibrated physics model clearly beats persistence at 1-3 days with unknown rain/irrigation.

### Cited Findings
- Toronto Mississauga hourly record, 13 ML regressors, training 2009-2016 and hold-out Sept 2016-April 2018, horizons 1-168 h: persistence R2=0.9918 at 1 h ("machine learning adds nothing measurable"); advantage grows monotonically from 3 h, +0.044 at 24 h and +0.260 at one week where persistence collapses to R2=0.014. At 24 h XGBoost R2=0.8033, MAE=0.0152 m3/m3, RMSE=0.0252 m3/m3 against persistence R2=0.7589; XGBoost not statistically separable from ordinary linear regression (R2=0.7971). Soil-moisture history supplies "almost all of the predictive signal at short horizons"; atmospheric variables matter "only from twelve hours onwards". Random vs chronological split inflates R2 by median 8.2% with history features and 65.4% without — [Black Sea J. Agric. 2026](https://doi.org/10.47115/bsagriculture.1946130).
- Daily soil-water-state estimation at ten depths (10-100 cm), tea plantation and grassland, northern China, chronological holdouts: in the tea plantation "Persistence had lower RMSE than both Direct LightGBM models at all ten depths" and "Adding HYDRUS produced no bootstrap-supported improvement at any depth" (HYDRUS attribution 1.4-7.8%); in grassland, HYDRUS states helped only at 50-80 cm, with a 40 cm interval crossing zero, and at 90-100 cm persistence was "markedly more accurate" — [Agric. Water Manage. 2026](https://doi.org/10.1016/j.agwat.2026.110798).
- Sub-seasonal reanalysis soil-moisture forecasting: ASM model reaches ACC 0.612 at 14 days; antecedent soil moisture is the dominant predictor (61.2% of attribution); "soil-moisture-only autoregressive experiments further highlight that external atmospheric forcing remains essential" — [npj Clim. Atmos. Sci. 2026](https://doi.org/10.1038/s41612-026-01522-5).
- Residual-learning Vision Transformer for S2S soil moisture: "residual learning is essential to outperform persistence" and the advantage holds only in physical units rather than standardized anomalies (Research Square preprint) — [Res. Square 2026](https://doi.org/10.21203/rs.3.rs-10229614/v1).
- Ghana EnKF: forecast RMSE grows 0.0176 to 0.0687 m3/m3 from 1 to 7 days, NSE stays negative — [Agric. Environ. Sustain. 2026](https://doi.org/10.1016/j.ages.2026.100029).
- G2G national model: good correlation but bias -12 cm/m; "not necessarily the soil moisture content values themselves" — [J. Hydrol. Reg. Stud. 2024](https://doi.org/10.1016/j.ejrh.2024.101735).
- Po basin: irrigation modelling and Sentinel-1 DA "cannot significantly improve short-term... variations in soil moisture" — [JAMES 2024](https://doi.org/10.1029/2024ms004433).
- Counter-evidence (physics-informed/data-driven forcing helps beyond persistence at longer horizons): ML advantage of +0.260 R2 at one week over persistence (above) and 1-day-ahead NN models with R2 > 0.94 (B13) show data-driven models using weather inputs can beat naive baselines as horizon grows.

### Inferences
- The user's 1.6-2.1x persistence MAE at 6/24/72 h is consistent in direction with the 2026 evidence that persistence is hard to beat below about 3 h for ML and that process-derived states add little at daily scale in a monitored profile. The strongest support is the tea-plantation HYDRUS study (persistence beat ML-with-HYDRUS at all ten depths) and the Toronto study (persistence R2=0.7589 at 24 h).
- But a physics model that is 1.6-2.1x worse than persistence at 6 h is not "typical"; at very short horizons persistence is nearly perfect (R2 0.99 at 1 h), so a ratio above 1 there is expected, whereas at 72 h persistence deteriorates and some model should eventually win (Toronto: persistence R2=0.014 at one week). If the user's ratio stays above 1.6 at 72 h, that suggests the model is not capturing the main driver (rain/irrigation events), which fits their diagnosis.
- The cited evidence is for sites with many years of data (Toronto) or monitored profiles with rain and irrigation known in some cases; Jan-Apr 2025 at two Kolkata farms is far shorter, so lower statistical power must be acknowledged.

### Gaps
- No peer-reviewed paper found directly reporting MAE ratio (model/persistence) for a FAO-56 bucket at 6 h/24 h/72 h.
- Both 2026 persistence studies have 0 citations and (for Toronto) a low-visibility venue; the Agricultural Water Management 2026 paper is from a mainstream journal but also uncited as of the retrieval date. Treat as recent, not yet corroborated.
- Full-text access (hess.copernicus.org, agupubs.onlinelibrary.wiley.com) is blocked in this session; these hosts would need to be allowed to read tables/figures behind the abstracts, particularly SWIM 2, the Ghana EnKF and the HYDRUS persistence paper.
