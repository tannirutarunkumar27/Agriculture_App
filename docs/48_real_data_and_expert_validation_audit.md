# 48. Audit: real-world data and expert validation across the papers (2026-12-07)

Two criticisms were raised against Paper 2 and, we think, apply to the other papers too: (1) there is no real-world agricultural data from several locations (Kerala, Tamil Nadu, other states) covering temperature, pH **and N, P, K, rainfall and humidity**; (2) there is no real expert validation. This note checks every paper against both points, says what we did about each, and says what we could not do. It does not claim either gap is closed.

## 1. Check per paper

| Paper | Real data it uses | Locations | N, P, K | Rainfall, humidity | Expert validation | State of the manuscript text before this audit |
|---|---|---|---|---|---|---|
| 2 (audit) | Kaggle table (augmented, no farm behind it); AgriField (simulated); an owner-supplied 16-site soil+weather table (provenance unverified) | none verified | only inside the Kaggle table | only inside Kaggle / site-level in the second table | none; EcoCrop species mapping and rule table not reviewed | Limitations named the missing envelopes and the unreviewed mapping, but said nothing about multi-location field data and nothing about what a review would need |
| 3 (conformal moisture) | EcoIrrigate soil moisture, 2 farms | one city (Kolkata) | none | none (temperature only, interpolated) | none | Silent on both points |
| 4 (bandits / OPE) | District yield statistics for the replay; everything else synthetic | Manipur and national panel | none | none | none | Said the economy is synthetic; silent on expert review |
| 5 (explanations) | Kaggle table; Manipur district statistics | Manipur | Kaggle only | Kaggle only | none; user study not run | Mentioned a missing agronomist review in one line |
| 6 (federated DP yield) | DES district yield panel | national | none | none (stated: no weather covariates) | none | Stated no covariates; silent on expert review |
| 7 (digital shadow) | EcoIrrigate, 2 farms | one city | none | none on site | none | Scope stated (two farms, one season); no mention of the missing nutrient/rain/humidity data or of expert review |
| App | EcoCrop ranges (global, not local); no field data | none | status classes only | rainfall class only | none; class mappings, irrigation defaults, translations unreviewed | `docs/46` listed them as missing |

Verdict: the criticism is correct for every paper. Papers 3-7 did not say so plainly, and no paper says that no field campaign and no expert review were done.

## 2. What was done in this audit

**Text.** Every manuscript (2-7) now states, in its limitations, that it has no field-measured N, P, K, rainfall and humidity from several locations and no expert validation, specific to what that paper does use. Paper 2 also gets a new subsection with real multi-state data (Section 3 below) and a paragraph that separates what is missing from what we provide.

**Real rainfall, humidity and temperature for Kerala, Tamil Nadu and Manipur.** NASA POWER daily point data were downloaded for every district of the three states that appears in the DES panel (`scripts/download_nasa_power_states.py`, `scripts/download_nasa_power_manipur.py`) and joined to the district-crop-season yield panel. POWER is a gridded satellite/reanalysis product (about 0.5 x 0.625 degrees), **not** a rain gauge or a field humidity sensor. Districts in one grid cell share identical weather (Kerala 13 distinct series for 14 districts; Tamil Nadu 25 for 32; Manipur 4 for 9). The district coordinates are approximate headquarters positions from general knowledge, not boundary centroids and not checked against a gazetteer.

**Tooling for the two gaps we cannot close from here.**
* `cropdss/field_data.py`, `scripts/validate_field_data.py`, `docs/templates/field_observations_template.csv`, protocol `docs/49`: the multi-site observation schema for temperature, pH, N, P, K, rainfall and humidity, with plausibility checks, a copied-value check, per-state coverage and a readiness report.
* `cropdss/expert.py`, `scripts/expert_review.py`, protocol `docs/50`, `docs/templates/assumption_register.csv`: blind expert-review sheets, agreement statistics, and a register of the 18 assumptions that need a named reviewer.
* The advisor now accepts N, P and K (Soil Health Card values) and reports them as low/medium/high **status**. They do not change a crop's tier because we have no crop-specific nutrient ranges.

## 3. New real-data result (all three states, committed run records)

Task: forecast the log yield of a district-crop-season from last years' yields, with and without the target season's gridded weather (total rainfall, rainy days, longest dry spell, mean/max/min temperature, mean relative humidity). Random forest, split-conformal intervals, train to 2014, test 2017-2018; scores on *fresh* rows (yield differs from last year's). Run records: `apy_forecast_s0_4fb90e50_89cba6d0` (Kerala), `apy_forecast_s0_ea91a47a_90488a05` (Tamil Nadu), `apy_forecast_s0_6fce586e_ecb78e2f` (Manipur); each from a clean tree at `66033bd`.

| State (districts, rows) | Regime | Persistence | Lags only | Lags + weather |
|---|---|---|---|---|
| Kerala (14, 2,165) | recent calibration | 0.191 | 0.202 | 0.197 |
| Kerala | stale calibration | 0.191 | 0.208 | 0.208 |
| Tamil Nadu (31, 7,230) | recent | 0.642 | 0.463 | 0.458 |
| Tamil Nadu | stale | 0.642 | 0.456 | 0.454 |
| Manipur (9, 2,000) | recent | 0.056 | 0.077 | 0.079 |
| Manipur | stale | 0.056 | 0.075 | 0.101 |

(Fresh-row log-MAE, lower is better.) Reading, with its limits: gridded weather moved the error by at most 0.025 and in both directions (better in 2 of 6 cells, worse in 2, unchanged in 2); persistence beat both models in Kerala and Manipur on fresh rows; both models beat persistence in Tamil Nadu. The run-to-run intervals in the records cover model refits, not row-level uncertainty, so **no inference is drawn on the sign of the weather effect**. Yield units differ across crops in the raw panel (for example coconut is not reported in t/ha), so we use the log-scale error. This is a yield-forecasting check, not crop recommendation, and it contains no N, P, K.

## 4. What is still missing (and cannot be produced by us)

1. Field-measured N, P, K, pH, rainfall (gauge) and humidity (logger), with crop labels and yields, from several locations, over at least two seasons. This needs a field campaign or a data-sharing agreement (Soil Health Card records, KVK or state-department data) and consent: see `docs/49`.
2. Independent expert review of the advisor's tiers and of the 18 assumptions: see `docs/50`.
3. A gauge-based rainfall comparison to say how far POWER's gridded rainfall is from local rainfall in these districts.
4. Re-running the federated (Paper 6) and OPE (Paper 4) experiments with the new weather covariates; not done.

Until 1 and 2 exist, no paper may claim agronomic or field validity.
