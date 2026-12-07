# 49. Field-data collection protocol (DRAFT for the owner; nothing here has been run)

Goal: a multi-location, multi-season table with **temperature, pH, N, P, K, rainfall and humidity measured at or near the field**, with the crop grown and its yield, so that the crop-recommendation papers can be tested on real fields and not on an augmented table. This protocol is a plan: the sizes below are our planning assumptions, not published standards. Check them with a statistician and with the lab and extension partners.

## 1. Design
* **Locations.** At least three states with different agro-climatic conditions (for example Kerala, Tamil Nadu and one more); several districts per state; stratify by soil type, irrigated / rain-fed and the main crops of each district. Planning minimum: 30 sites in total, at least 10 per state, at least two seasons (e.g. kharif and rabi).
* **Unit.** One row per site, date and crop (`docs/templates/field_observations_template.csv`); the same site is revisited each season.
* **Partners.** A KVK, state agriculture department or agricultural university for sampling and extension validation; an accredited soil laboratory. Existing Soil Health Card records can supply N, P, K, pH, EC and organic carbon if the owner of those records agrees to share them.

## 2. What to measure and how (confirm each with the lab)
| Column | Measure | Note |
|---|---|---|
| `ph`, `ec_dsm`, `oc_pct` | soil pH (1:2.5 water), electrical conductivity, organic carbon | one composite sample per field |
| `n_kg_ha`, `p_kg_ha`, `k_kg_ha` | available N, P, K in kg/ha as on the Soil Health Card | record the method used (e.g. which P extractant); the app's status cut points assume the commonly used Indian ratings and are unverified |
| `rain_mm` | season rainfall from an on-site rain gauge | keep the gauge record; later compare with NASA POWER |
| `rh_pct`, `temp_c` | mean relative humidity and mean air temperature from an on-site logger | state the sensor model and height |
| `texture`, `drainage`, `salinity_class`, `irrigation` | farmer or sampler description, classes as in the app | lets the soil questions be checked against measurement |
| `crop`, `sowing_date`, `harvest_date`, `yield_kg_ha` | what was grown and its yield (crop-cut or weighed) | yield units must be stated per crop |
Always record `source` (who measured), `consent_or_licence_id`, coordinates and date.

## 3. Quality control
* Duplicate samples on about 5% of fields and a lab blank per batch; keep the lab report.
* Run `python scripts/validate_field_data.py file.csv` before any analysis: it flags unit and typing errors, copied or defaulted columns, missing provenance and reports coverage and readiness. It never fills in a value.
* Do not impute N, P, K, rainfall or humidity. A row without them stays incomplete.

## 4. Ethics and data protection
* Written informed consent from the farmer in the local language: what is collected, why, who sees it, withdrawal. Follow the Indian Digital Personal Data Protection Act 2023 and the ICMR guidance cited in `docs/25`; get institutional ethics approval before collection.
* Share coordinates only rounded (for example to about 1 km) or at village level; keep names and exact plots out of any shared file. Record the licence under which Soil Health Card data are shared.

## 5. How the data would be used
| Paper | Use |
|---|---|
| 2 | A real crop-recommendation table with the seven standard features to test whether the saturation and the knowledge-prior null hold on real fields; cited EcoCrop and expert-reviewed envelopes as knowledge |
| 3, 7 | A second site or state for the moisture papers, if soil-moisture sensors are installed at the same fields; rain gauge to give the twin its missing input |
| 4 | Real outcomes (yield, cost, price) to replace the synthetic economy, if farmers' costs are recorded |
| 5 | Real scenarios for the user study and for the expert actionability review |
| 6 | Real covariates for the yield forecasts |
| App | Check of the soil-class and nutrient status mappings against measurement |

## 6. What the repository already gives
Schema and validator (`cropdss/field_data.py`), template, readiness report, and real NASA POWER weather for the districts of Kerala, Tamil Nadu and Manipur (a gridded reference, not a substitute for a gauge).
