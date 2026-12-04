# First real-data results: the Manipur district x crop panel (DES / UPAg)

> **Correction (see docs/26 A1):** "fresh rows" in this document means rows whose yield differs from last year's — a subset selected on the OUTCOME, which penalises persistence by construction. Conclusions about persistence being hard to beat are unaffected in direction, but any "model beats persistence on fresh rows" statement should be read as a sensitivity result. Current headline metrics (all rows and ex-ante rows) are in docs/23.

*Run: `python -m cropdss.run configs/real/apy_manipur.yaml` → `results/apy_forecast_s0_0887283f_4e8c1c0b/metrics.json` (clean SHA `4c188ef`, 20 repeats).
Inputs: the DES crop-wise area-production-yield export (1997-98..2022-23, 3 813 Manipur rows, nine legacy districts, 49 crops), the UPAg export
(2013-14..2024-25, cross-checked, not modelled) and two Manipur Agriculture Department tables (2018-19, 2019-20, PDF). The CSVs are **not committed**
(`data/external/` is gitignored; licence terms unconfirmed): download them from the UPAg/DES portals and place them there. Code: `cropdss/real_apy.py`,
`cropdss/exp_apy_forecast.py`, 5 tests.*

**What these data are, and are not.** Observed-practice statistics: what was reported as grown and harvested. **No weather, soil or price columns**, so this
is not yet a crop recommender and not yet a Paper 4 dataset (what is still needed, with download steps: `docs/research/reports/Manipur covariates and price download recipes.md`,
all steps unverified because the hosts are unreachable from the assistant's environment).

## Data audit (what decides how far the panel can be trusted)
1. **Usable years.** 2008-09..2018-19 is a near-complete panel (21-22 crops per year; 187 of 201 district-crop-season series complete over the 11 years; 2 000 rows with a last-year lag).
   1997-2007 is sparse and irregular (11-36 crops per year) and **2019-20 onward has only 2-8 crops**.
2. **Cross-source check.** 2018-19 totals in the DES panel **equal** the Department's PDF exactly (paddy 233.5 / 602.4 thousand ha / t, maize 26.4 / 58.2, wheat 2.3 / 5.7): the two are the same source, not independent confirmation.
   For **2019-20 the panel is incomplete**: paddy area −7.5 % and production −25.7 % against the Department's table, maize −89 %, wheat missing entirely (the panel holds 4 crops that year).
3. **Yield is derived.** `yield = production / area` to within 0.1 % (median 6e-5), so it is not an independent measurement; errors in area or production propagate one-for-one.
4. **Carry-forward.** Before 2014 under 1-2 % of district-crop yields equal last year's value exactly (areas 0-11 %). From 2014: yields identical to the previous year in **18 % (2014), 15 % (2016), 16 % (2017), 17 % (2018)** of series and areas in **42 %, 52 %, 38 %, 31 %**: administrative copy-forward. This flatters "last year's yield" forecasts and must be handled in any claim about year-to-year skill.

## Conformal yield intervals under shift (log yield, α = 0.10, random forest on lag features)
Coverage [95 % interval over repeats]; multiplicative half-width exp(q); the same table for fresh (not carried-forward) rows is in the record.

| condition | coverage | half-width factor | note |
|---|---|---|---|
| random rows (exchangeable reference) | 0.901 [0.894, 0.907] | ×1.18 | valid, as theory says |
| leave one district out (9 folds) | 0.899 [0.876, 0.921] | ×1.18 | worst district 0.861 (Chandel); Ukhrul 0.866, Tamenglong 0.878 |
| temporal, calibration drawn from the training period (stale) | 0.924 [0.903, 0.945] | ×1.21 | test 2017-18 / 2018-19: 0.924 / 0.925 |
| temporal, calibration on the two years before the test (recent) | **0.835** [0.828, 0.841] | ×1.13 | 2017-18 / 2018-19: 0.853 / 0.816 |

**Reading (and what not to over-read).**
* Spatial shift (a whole district unseen) is benign here: coverage 0.899 on average; only the two or three most distinctive districts dip to 0.86-0.88.
* Temporal shift behaves **opposite to the simulated panel**: calibrating on the training period *over*-covers (0.924, wider intervals), while calibrating on the two most recent years *under*-covers (0.835).
  So on real data "calibrate on recent data" is not automatically safer. The recent years (2015-16) are heavily carry-forward (52 % of areas identical), which makes their residuals smaller than those of the test years, so the threshold is too tight. n_test = 382 rows from only two years; rows of the same district-crop are correlated, so the effective sample is smaller and the interval over repeats reflects only model randomness, not the choice of calibration years.
* **Forecasting skill is not established.** On random rows the model beats persistence on fresh rows (log-MAE 0.076 vs 0.132), but in the temporal test years persistence is better (0.056 vs 0.075): the forest is not a better yield forecaster than "last year's value" once a year is held out.

## Consequences
* Paper 3 now has a **real-data check of interval validity under spatial and temporal shift** (regression, not set-valued classification, and without covariates). It supports "coverage is guaranteed only under exchangeability, and the failure direction depends on the data", but it does not make Paper 3 research-level: the classification-with-missing-inputs claims still need real sensor data.
* A Paper-4 net-return label needs prices and costs; Manipur costs very probably do not exist (proxy ladder), prices only for some crops. See the download-recipes report.
* Next, with the owner's downloads: join district-year weather (NASA POWER / IMD / CHIRPS), soil and elevation, then re-run with covariates and a crop-choice (area-share) target; add the prices to start Paper 4 on real data.
