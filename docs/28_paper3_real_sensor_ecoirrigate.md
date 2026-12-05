# 28 — Paper 3 on real IoT sensor data: EcoIrrigate (Kolkata) soil-moisture forecasts under sensor dropout

Run record: `results/sensor_conformal_s0_315a895c_e3feb1a6/` (clean tree, git `7647afb`, 5 repeats). Code: `cropdss/exp_sensor_conformal.py`; config `configs/paper3/sensor_conformal_kolkata.yaml`; tests `tests/test_sensor_conformal.py`.
Data: `kolkata_unified_dataset.csv` (EcoIrrigate, CC BY 4.0; supplied by the owner with `DATA_DICTIONARY.md` and `QUALITY_REPORT.json`), 21 312 rows = 2 farms x 10 656 rows, 15-min, 2025-01-05 to 2025-04-25. Not committed (`data/external/`); attribute the dataset in any publication.

## What the dataset is and is not
Real capacitive-sensor soil moisture, board temperature, voltage, METAR air temperature and pressure, plus four derived `SM_*` columns, for two farms in one city. **No crop labels, no yield, no prices**, so it cannot feed the crop-recommendation papers (1, 2, 4, 5); it fits Paper 3 (real sensor channels, a regression analogue of the published mask-conditional work) and, weakly, Paper 6 (two clients).

## Independent audit of the files (and where it disagrees with `QUALITY_REPORT.json`)
| finding | evidence | consequence |
|---|---|---|
| The report's "PASS" and "0 % missing" hide that gaps were **filled by linear interpolation and not flagged** (data dictionary: 128 gaps, < 1.1 %). | Gaps cannot be recovered from the values (an exact-linear-run detector fires 177-188 times per farm, nearly all of length 4, which is what rounding to 0.01 produces). | Real dropout mechanism is unknowable from this release; dropout is **simulated** here. Ask the dataset authors for the raw ThingSpeak export with gaps if real missingness is wanted. |
| `Volumetric_Moisture_Pct` ("calibrated") is largely a function of the raw ADC: correlation -0.959 / -0.968; a quadratic fit explains R² 0.942 / 0.952 (RMSE 0.47 / 0.46 pp). | Report's `adc_moisture_corr` -0.9635 agrees. | Predicting moisture from ADC re-learns the calibration; the forecasting task is the informative one. |
| `Soil_Temperature_C` and `Atm_Temperature_C` are **identical** in both farms (100 % equal rows); soil temperature tracks lagged air temperature (corr 0.85, 0.92 at a 2-h lag). | Direct comparison. | Soil temperature is not an independent per-farm measurement (looks derived from the METAR series). Report's `temp_differentiation: PASS` does not flag this. |
| Atmospheric temperature has about 92 distinct values per day (a 15-min series from hourly METAR), pressure differs slightly per farm (corr 0.998). | Counted. | Weather channels are interpolated hourly reports, not on-site sensors. |
| Owner-supplied daily files (`daily_temperature_extracted.csv`: min/max 2025-01-01..04-25; `daily_pressure_extracted.csv`) agree with the unified file's daily min/max (corr 0.998 / 0.999, mean abs diff 0.20 / 0.32 °C) but the unified 15-min series is a smooth diurnal curve around them; the pressure file has 18 distinct values in 115 days (0.01 inHg grid, 69 % multiples of 0.02). | Direct comparison over 111 overlapping days (farm 1). | Same conclusion as above: weather channels are interpolated daily/hourly summaries. The daily files add no rainfall, so they cannot explain the April errors. |
| Strong **temporal shift**: monthly mean moisture 11.5-12.0 (Jan), 10.8 (Feb), 11.5 (Mar), **13.3 (farm 1) / 14.3 (farm 2) in April**; April forecast errors are larger. | Run record `audit`. | Train Jan-Feb / calibrate March / test April is a realistic stress test, and exchangeability is broken. |
| The two farms are only moderately alike (moisture corr 0.72, ADC corr 0.68). | Direct. | Cross-farm transfer is a real shift, with n = 2. |

## Task and protocol
Forecast moisture 6 h ahead (24 steps) from 11 sensor channels, the 1 h and 6 h old moisture/ADC readings and hour of day. The forecast is `base + change`: base = current moisture if observed, else a quadratic ADC calibration if the ADC is observed, else the training mean. (A first version that predicted the *level* directly was about 3x worse than persistence (MAE 0.93 vs 0.33 on a smoke run) because trees cannot extrapolate to April's higher moisture; changing the target fixed that and is documented because it was a design decision, not a tuned result.) Splits are temporal and no target crosses a split: train < 2025-03-01, calibrate in March, test from April 1. Protocols: `within_farm_1`, `within_farm_2`, `cross_farm` (train and calibrate on farm 1, test on farm 2), `cross_farm_cal_target` (train on farm 1, calibrate on farm 2's March). 500 random April rows per repeat for the static methods; the whole April stream, in time order, for the adaptive comparison. alpha = 0.1, absolute-residual score.
Dropout (simulated, channel level, a channel's lags drop with it): MCAR 0.2, MCAR 0.4, and `board_fail` (ADC + board temperature + voltage fail together with probability 0.3, others MCAR 0.1). Calibration masks: MCAR 0.2.
Models: `aug` (gradient boosting trained with random channel masks, native NaN), `clean_impute` (trained complete, mean-filled), `base_only` (no learning).

## Results (mean over the 4 protocols; cells are coverage / mean half-width x 2 in moisture percentage points / worst missing-count bucket; nominal coverage 0.90)
Full-sensor 6-h MAE (pp), farm 1 / farm 2 / cross-farm: persistence 0.345 / 0.449 / 0.482, `aug` 0.416 / 0.535 / 0.528, `clean_impute` 0.384 / 0.488 / 0.517. **No learned model beats persistence at this horizon**; the extra channels do not help a 6-h forecast on this data.

| model | dropout | marginal (cal. MCAR 0.2) | bucket | CP-MDA-exact-style | adaptive (ACI, whole stream) |
|---|---|---|---|---|---|
| aug | MCAR 0.2 | 0.80 / 1.51 / 0.75 | 0.80 / 1.53 / 0.75 | 0.78 / 1.49 / 0.71 | **0.90** / 5.45 / 0.87 |
| aug | MCAR 0.4 | 0.74 / 1.51 / 0.71 | 0.77 / 1.63 / 0.73 | 0.72 / 1.69 / 0.68 | **0.90** / 5.85 / 0.88 |
| aug | board fail | 0.81 / 1.51 / 0.72 | 0.80 / 1.56 / 0.71 | 0.79 / 1.58 / 0.72 | **0.90** / 5.69 / 0.84 |
| base only | MCAR 0.2 | 0.82 / 1.24 / 0.73 | 0.81 / 1.30 / 0.74 | 0.78 / 1.22 / 0.72 | **0.90** / 5.38 / 0.84 |
| base only | MCAR 0.4 | 0.72 / 1.24 / 0.68 | 0.78 / 1.78 / 0.75 | 0.75 / 1.84 / 0.72 | **0.90** / 6.83 / 0.88 |
| clean_impute | MCAR 0.4 | 0.75 / 1.56 / 0.72 | 0.79 / 1.93 / 0.76 | 0.70 / 1.88 / 0.67 | **0.90** / 6.72 / 0.88 |

Reading (honest):
1. **Every static method under-covers** (0.70-0.84 against 0.90), in every protocol (e.g. `aug`, MCAR 0.2, marginal: 0.86 / 0.70 / 0.80 / 0.83 across the four protocols; farm 2 is the worst because its April errors are about double March's: q90 of |error| 1.13 vs 0.48). The loss of validity is caused by **temporal drift**, not by the masks: mask-conditional calibration (bucket, CP-MDA-style) does not repair it. Published mask-conditional guarantees assume exchangeability between calibration and test rows; this real series breaks it.
2. Mask-conditional methods do what they did on the Kaggle table, only weaker: for the persistence-based forecaster at MCAR 0.4, bucket calibration lifts coverage 0.72 -> 0.78 and the worst bucket 0.68 -> 0.75 at 44 % wider intervals (1.24 -> 1.78 pp). The CP-MDA-style method is not better than buckets here (coverage 0.75 vs 0.78 for the persistence-based forecaster).
3. **Adaptive conformal (ACI) restores marginal coverage to 0.90 in every cell, but the intervals are 4-6 times wider** (about 5-7 pp against typical errors of 0.3-0.6 pp). The cause: April errors have a heavier tail than anything in the March calibration set, and our ACI is capped at the largest calibration residual (the original returns an infinite interval there). Coverage is therefore bought with intervals too wide to act on. Recent volatility does not predict the error (corr(|error|, recent change) between -0.04 and 0.36 across farms and splits, measured for the persistence forecast), so a scale-normalised score would not fix it either: the extra error comes from events (rain, irrigation) that the sensor history does not foreshadow. This is an open problem for this data, not a solved one.
4. The `aug` model is not better than `base_only` for intervals: at MCAR 0.2 the persistence-based forecaster has the same coverage (0.82 vs 0.80) with narrower intervals (1.24 vs 1.51). The earlier Kaggle finding that masked training shrinks sets (3.96 -> 1.16) does **not** transfer to this regression task, where the sensors add little beyond the last moisture reading.
5. Differences between protocols are as large as differences between methods; intervals over the five repeats are in the record and are wide (e.g. `aug`, MCAR 0.2, marginal, farm 2: coverage 0.70, 95 % interval [0.64, 0.77]). Do not rank methods on the pooled averages above.

## Limits
Simulated dropout (not real); two farms, one city, one season (Jan-Apr), so April is a single shift event; 6-h horizon only; the model class is one gradient-boosting regressor; the weather columns are interpolated hourly reports; the "calibrated" moisture is itself a sensor-derived quantity, not gravimetric ground truth. Nothing here is a claim about crop recommendation or about the dataset authors' deep-learning results.

## What this adds to Paper 3 and what is still missing
Adds: the first **real-sensor, regression** evidence in the same family as Zaffran et al. (2023) and Fan et al. (2026) (they report interval width and worst-mask coverage on UCI/synthetic data), a documented failure of mask-conditional validity under real temporal drift, and an honest negative on masked training for forecasting. Missing: raw data with real gaps; longer series covering at least a full season cycle; exogenous inputs (rain forecast, irrigation log) which may be what makes April predictable; a scale-aware and drift-aware conformal method (weighted/recency-weighted conformal, conformal PID control) compared properly; reading the published papers to align metrics.

## Paper 6 note
Two farms are two clients, so federated learning is not meaningful here beyond the `cross_farm` transfer shown above; client-level DP is impossible (docs/19 reached the same conclusion for nine districts).
