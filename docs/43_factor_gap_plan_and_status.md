# 43 — Factor gaps in the crop recommendation, the staged plan and what is implemented

Source: `docs/research/reports/Crop advice factors and twin.md` (four research notes in `docs/research/research_notes/Crop advice factors and twin/`). All figures there are search-summary level; the report lists its unverified items and 21 source conflicts. This file only tracks the plan and its status in the code.

## The answer to "which crop should I grow?" today
The library has no trustworthy end-to-end answer. The only crop model uses the seven Kaggle features (N, P, K, temperature, humidity, pH, rainfall); our own audit (paper 2) found that table behaves like independent per-class draws, and no committed result shows that the advice is good on a real field. The audit lists about 34 decision factors; the code uses about 7. Missing entirely: soil texture/organic carbon/salinity, sowing window, previous crop and rotation, irrigation source, seasonal outlook, pests, extremes, real prices and MSP, real costs, labour, mandi distance, insurance, credit, farm size, farmer preferences.

## Stages (from the report) and status
| Stage | Deliverable | Status |
|---|---|---|
| 0. One pipeline | `cropdss/recommend.py`: `FieldDescription` -> `Recommender.recommend` (required-input abstention, conformal set, knowledge flags, season table, rotation heuristic, mean-CVaR ranking, explicit `missing_inputs` and caveats); `tests/test_recommend.py` | **Done** (mechanics only; defaults for rotation are placeholders; no committed model or price data is wired in) |
| 1. Feasibility layer | categorical rules, sowing windows, EcoCrop duration/texture/salinity columns | Not started. Needs the sowing-window table (DES Appendix II, CRIDA PDFs) and the EcoCrop licence decision |
| 2. Real covariates | run the existing weather join on the Manipur yield panel; SHC and irrigation features | Not started. Needs NASA POWER download (script exists), SHC and DES irrigation CSVs from the owner or an allowed network |
| 3. Real economics | Agmarknet/MSP/cost loaders, procurement probability | Not started. Needs data.gov.in or CEDA access |
| 4. Seasonal outlook | IMD tercile probabilities as scenario weights | Not started. No API; manual PDF extraction |
| 5. Twin prototype | `cropdss/twin.py`, `cropdss/exp_twin.py`, config `configs/paper7/twin_kolkata.yaml`, tests, run record, Paper 7 manuscript | **Done as a replay-validated prototype** (see below) |
| 6. Twin-to-recommendation coupling | crop-model yield distributions into the economics slot | Blocked: needs crop-labelled field data, rain and irrigation logs |
| 7. Human and field validation | extension-officer study, pilot, DPDP consent | Blocked: ethics, partners, legal |
| 8. Farmer app (added) | `app/` installable PWA + FastAPI, `cropdss/advisor.py` (knowledge-only suitability, abstention, unused-factor list), 12 locales, read-aloud; docs/44 | **Built and browser-tested locally**; translations are machine drafts needing native review; not deployed; advice not validated |

## Twin prototype: what it is and what it found
One-layer FAO-56 water balance (Hargreaves ET0, Ks stress, first-order drainage), scalar extended Kalman filter with an optional random-walk crop coefficient, conformal intervals, an irrigation what-if (`rollout`, `schedule_irrigation`). The research report prefers an ensemble Kalman filter; with a scalar state and a linear-in-state observation the EKF is an adequate first version, and the ensemble filter is left as a documented upgrade.
Result on EcoIrrigate (two farms, one season): **the twin does not beat persistence** at 6, 24 or 72 h, with or without the online crop coefficient, and even with oracle weather. Diagnosis from the data: on farm 1 the event-free dry-down is about 0.5 pp/day in both January-February and April although ET0 rises by about 60% (3.7 to 5.8 mm/day); on farm 2 it speeds up (0.44 to 0.74 pp/day). Both farms show 1.0-1.6 pp/day of positive increments (water inputs) that the dataset does not record, and mean moisture is higher in April. Manuscript: `paper7/` (compiles; `paper7/make_assets.py` checks its claims against the clean-tree record). A twin needs the actuation (irrigation/rain) record; without it the process model is structurally blind. Adaptive conformal intervals reach 0.83-0.87 coverage at 6-24 h, but not at 72 h on farm 2 (0.55 fixed twin, 0.64 adaptive). What-if behaviour is checked for consistency (mass balance, monotone in irrigation dose and in evaporative demand), not validated against real interventions.

## What the owner must supply for the next stages
Irrigation and rain logs for the twin farms; crop labels and yield for any farm used for recommendation; permission and a network route for NASA POWER, data.gov.in/Agmarknet, India Data Portal (Soil Health Card), DES land-use statistics; the EcoIrrigate licence text and DOI for the manuscript; a decision on whether Paper 7 targets a sensing/IoT venue (see its README).
