# 51. Modelled soil covariates, a yield-data artefact, expert acceptance criteria, and what still cannot be done here

Status: written after the SoilGrids runs (`77603bc`) and the literature audit in `docs/research/reports/India yield data and validation audit.md`. Every number below is read from a committed, clean-tree `results/*/metrics.json`; nothing here is a new claim beyond those records.

## 1. What was added

| Item | Where | Notes |
|---|---|---|
| SoilGrids 2.0 topsoil (0-15 cm) pH, **total** N, organic C, clay, sand for 55 districts (Kerala 14, Tamil Nadu 32, Manipur 9) | `data/soil/soilgrids_districts.csv`, `scripts/download_soilgrids_districts.py` | CC BY 4.0 (ISRIC). Modelled 250 m map at the district-headquarters pixel (coordinates approximate, unverified); 41 of 55 pixels were masked and use ring medians. Static per district. **No P or K exists in SoilGrids**, and its N is total nitrogen (g/kg), not the plant-available N a Soil Health Card reports. Not laboratory measurements. |
| Four-arm yield experiment: lags / + weather / + soil / + weather + soil | `cropdss/exp_apy_forecast.py`, `configs/real/apy_*.yaml` | Paper 2 Section "Real multi-state yield panels". |
| Outcome-independent screen of implausible yields | `cropdss.real_apy.screen_implausible`, `configs/real/apy_*_screened.yaml` | Drops rows with yield < 2 % or > 50x the crop median. Tamil Nadu cotton (lint) 2017 is about 0 t/ha, a data artefact. |
| Federated arm with weather/soil (Manipur) | `cropdss/exp_federated.py`, `configs/real/federated_manipur_agro.yaml` | Paper 6 new section. |
| Attribution audit with weather/soil columns (Manipur) | `cropdss/exp_explain_real.py` (`yield_model_agro`), `configs/paper5/explain_agro.yaml` | Paper 5. |
| Pre-declared expert acceptance criteria and sensitivities | `cropdss/expert.py` (`acceptance`, `leave_one_expert_out`, `unsure_worst_case`) | See section 4 and `docs/50`. |

## 2. Results (honest reading)

Fresh-row log-MAE, recent calibration, 20 repeats (Paper 2 table 5):

| State | Persistence | Lags only | + weather | + soil | + weather + soil |
|---|---|---|---|---|---|
| Kerala | 0.191 | 0.202 | 0.197 | 0.202 | 0.197 |
| Tamil Nadu | 0.642 | 0.463 | 0.458 | 0.461 | 0.456 |
| Manipur | 0.056 | 0.077 | 0.079 | 0.076 | 0.077 |

* **Soil adds nothing measurable.** This is expected: a district-level value that is constant across years can only help tell districts apart, which lagged yields already do. It is a statement about this modelled, static covariate, not about soil in general.
* **Weather helps slightly in Kerala (-0.005) and Tamil Nadu (-0.005), and hurts in Manipur (up to +0.026 under stale calibration).** The intervals summarise repeats of the model fit, not row-level uncertainty, so no inference is drawn on the sign.
* **Persistence beats every model in Kerala and Manipur; every model beats it in Tamil Nadu.** The Tamil Nadu result **survives** the cotton screen (persistence 0.393 versus 0.290 for lags only; ordering unchanged in every cell).
* **But the Tamil Nadu win is a win over a weak baseline.** On all test rows the model scores 0.456 against 0.463 for the district-crop's own history mean (0.626 for persistence); after the screen 0.286 against 0.322. Persistence is poor there because year-to-year values are noisy, not because the model is good. Do not describe it as "a model that forecasts Tamil Nadu yields well".
* **Two rescue attempts failed and are reported as negatives.** A forest on the year-to-year change with a shrink factor chosen on calibration years only ties persistence (Kerala 0.190 versus 0.191). A calibration-year selector among persistence / direct / shrunk picks persistence in 100 % of Tamil Nadu repeats, forfeiting the gain.
* **Federated (Manipur):** persistence 0.055 beats every learned arm; FedAvg moves from 0.137 (lags) to 0.162 with weather, 0.141 with soil, 0.164 with both. More columns hurt a small linear model.
* **Explanations (Paper 5, Manipur):** with weather and soil columns added, weather takes 14 % of the mean |Shapley| mass (10 % on rainy days alone), soil 0.6 %, last year's yield 33 %; test RMSE 0.176 is still above persistence's 0.095. Attribution mass shows where the model looks, not that the columns are informative.
* The temporal-regime intervals use 5 repeats (`n_repeats // 4` by design), the random-row and leave-district ones 20.

## 3. What cannot be done from this environment (needs the owner)

1. **Measured N, P, K, rain-gauge rainfall and field humidity.** The Soil Health Card data portal and the Kerala/Tamil Nadu agricultural-university data are not reachable from here, and the only hosts reachable are a short list of scholarly and NASA/ISRIC APIs. The schema, validator and protocol exist (`docs/49`, `cropdss/field_data.py`); the data do not.
2. **Real expert validation.** Needs recruited experts, an ethics determination, and a registered analysis plan (`docs/50`). No review has been run. The PWA's tiers are unvalidated and the app says so.
3. **Translations.** All 12 locales are machine drafts until a named native speaker signs off.
4. **N-P-K cut points.** `NUTRIENT_LIMITS` (N 280/560, P 10/25, K 108/280) are unverified placeholders. Sources disagree (an ICAR-hosted table uses K 120; TNAU uses N 240/480, P 11/22, K 110/280; Kerala and Tamil Nadu use their own classes). They must be confirmed against the Soil Health Card methods manual before any farmer-facing use; the advisor only reports N-P-K *status* and never changes a tier from it.
5. **Pass/fail thresholds.** Only alpha >= 0.667 has a literature source (Krippendorff's tentative convention, secondary-source level). The weighted-kappa (>= 0.4 lower bound) and harmful-share (<= 0.05 upper bound) limits are our own.

## 4. Expert acceptance criteria (pre-declared, replaceable)

`cropdss.expert.analyse(..., criteria=...)` now returns `acceptance`: at least 3 experts, ordinal alpha >= 0.667, lower 95 % bound of advisor-vs-consensus weighted kappa >= 0.4, upper 95 % bound of the harmful-disagreement share <= 0.05. Too few experts or too little expert agreement gives "not informative", not "fail". Always reported: leave-one-expert-out rates and a worst-case bound that treats "unsure" as the most adverse label. Register the plan before recruiting.

## 5. Corrections suggested by the literature audit and their status

| Suggestion | Status |
|---|---|
| Add yield baselines beyond persistence | District-crop history mean added and reported on all rows; **a trend baseline and CY-Bench-style baselines are not yet added** |
| Test whether soil helps by ablation | Done (four-arm design) |
| Outcome-independent data-artefact screen | Done, sensitivity reported |
| Multi-year rolling-origin selection instead of the calibration-year selector | **Not done**; the selector's failure is reported |
| Paper 3: log cap-binding share, oracle width | Already in Paper 3 (cap-binding share, hindsight width); bounded quantile tracking / AcMCP / CQR **not run** |
| Paper 7: seasonal-naive/climatology baselines, paired bootstrap | Already in Paper 7; Diebold-Mariano and a rolling-origin check of the March-tuned forecaster **not done** |
| Paper 4: Open Bandit anchor, 200-500 replicates | **Not done** |
| Paper 5: faithfulness anchors, power-justified user study | ROAR and sanity checks exist; user study **not run** |
| Paper 6: reconcile persistence 0.2527 versus 0.2702; CY-Bench baselines | **Not done** |
| Confirm SHC cut points; state-aware classes | **Not done** (cannot be verified here) |

None of the "not done" items changes the direction of a reported result; each is a reason a reviewer could ask for more.

## 6. Note on earlier numbers
`docs/48` quotes the earlier weather-only runs (`apy_forecast_s0_4fb90e50_89cba6d0`, `..._ea91a47a_90488a05`, `..._6fce586e_ecb78e2f`). Those records stay in `results/` as history; the manuscripts now read the four-arm runs listed in `paper/make_assets.py` (`RW_IDS`, `RWS_IDS`) and `paper6/make_assets.py` (`RUN_IDS["agro"]`).
