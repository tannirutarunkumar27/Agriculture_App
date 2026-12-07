# Paper 7: robustness study of the twin result

Code: `cropdss/exp_twin_robust.py` (experiment `twin_robust`, config `configs/paper7/twin_robust.yaml`), tests `tests/test_exp_twin_robust.py`. Official record: `results/twin_robust_s0_02c5ea53_e3feb1a6/metrics.json` (clean tree, git sha `bac7430`). Every number in `paper7/` comes from this record or from `twin_s0_143c9012_e3feb1a6`; `paper7/make_assets.py` refuses dirty records and stops if a quoted claim stops being true.

Reproduce: `python -m cropdss.run configs/paper7/twin_robust.yaml` (needs the EcoIrrigate CSV, not committed; see `docs/28`).

## What was added and why
| Request | What was done | Result |
|---|---|---|
| Intervals on the twin/persistence ratio | Paired moving-block bootstrap on the MAE ratio (same origins for both methods; block length max(8, 2·ceil(h/stride)), capped at n/4), plus a Diebold–Mariano test with a Newey–West variance and a t reference | The twin's interval lies above 1 in 6 of 6 farm-horizon cells; the adaptive-Kc twin in 4 of 6 |
| More baselines | Training-mean climatology, persistence + diurnal climatology shift, persistence + constant dry-down rate (the drift baseline), persistence + ET0-proportional drift, linear AR on moisture lags, ridge and gradient boosting (same features as Paper 3's model), and a non-causal oracle-input twin | No fitted baseline beats persistence at 24 or 72 h. Only the diurnal climatology shift beats it, at 6 h (0.72 and 0.87 of persistence's MAE). The constant-drift baseline does not help, which agrees with the water-input diagnosis below |
| Conformal cap and coverage reconciliation | ACI with cap `max`/`none`/`2x` and gamma 0.02/0.05/0.1, a quantile tracker, effective sample size, dense (origin every step) versus sparse (every 24 steps) streams, and a table against Paper 3's committed record | The 72 h farm-2 collapse (0.55 fixed, 0.64 adaptive) is a cap artefact: 41% of April errors exceed the largest March error, so a capped interval cannot cover them. Uncapped ACI covers 0.77 and the tracker 0.86. The two papers' coverage numbers differ because of stream length and sampling (see below) |
| Sensitivity | One-at-a-time changes of every fixed constant, and a (Kc × redistribution-loss) grid tuned on the test month as an optimistic bound | 24-h ratio stays between 1.52 and 3.06; the test-tuned best is 1.00, reached by switching evaporation off, i.e. by becoming persistence |
| Sensor-artefact checks | Persistent-rise detector on a median-filtered series, noise-only expectation of positive increments, circular-shift tests against temperature and hour of day | See the correction below |
| Penman–Monteith, gridded-rain, second season | **Code only** (see "Not run") | Not run |

## Coverage reconciliation (6 h persistence, nominal 0.90)
| stream | farm 1 static | farm 1 ACI | farm 2 static | farm 2 ACI |
|---|---|---|---|---|
| Paper 3 record, whole April stream (about 2 800 rows) | 0.85 | 0.90 | 0.82 | 0.90 |
| this study, an origin every step (about 2 400) | 0.85 | 0.90 | 0.77 | 0.90 |
| this study, an origin every 6 h (99 origins) | 0.88 | 0.87 | 0.71 | 0.87 |

The 0.85 and 0.82 for Paper 3 are its stream with missing-completely-at-random readings (`stream_marginal_mcar`), not the clean marginal row (0.78 and 0.73). The dense numbers do not match Paper 3's exactly (farm 2 static: 0.77 against 0.82); the streams are not identical and I did not isolate the cause of the 0.05 gap, but the direction is the same. On 99 sparse origins that are strongly autocorrelated, the effective sample size of a coverage series is at most 16 at 72 h, so 0.83 and 0.87 cannot be told apart.

## Self-correction of the earlier diagnosis
The first version of Paper 7 (and `docs/43`, the Paper 7 README, and the input to the literature report) said the sensor shows "1.0–1.6 pp/day of unrecorded water inputs". That figure was the sum of positive 15-minute increments, and it is a noise floor: for noise of standard deviation σ per step, 96·σ/√(2π) per day is expected with no input at all, and that is about 1.1 pp/day on farm 1, matching the observed 1.09. The statement is withdrawn. What survives: persistent rises (still above the pre-rise level a day later) are 0.16–0.44 pp/day, of 0.30–1.01 pp each; they cannot be told apart as rain or irrigation with the data at hand (no rain or irrigation record; circular-shift tests against temperature and hour of day do not separate them). The oracle-input twin, told those future rises, recovers about 29–66% of the excess error but stays above persistence, so unrecorded water is part of the explanation, not all of it. The oracle inputs are inferred from the same series they are scored on, so this is an upper bound and not an independent test.

## Not run, and what is needed
The record states `"status": "not run"` for these, with the reason.
* **Penman–Monteith ET0** (FAO-56 eq. 6, `cropdss/twin.py: penman_monteith_et0`, unit-tested against the FAO worked example). Needs a daily weather CSV with columns `date,tmin,tmax,rh_mean,wind_ms,rs_mj,precip_mm`. `scripts/download_nasa_power_kolkata.py` writes it from NASA POWER; it has not been run against the live host (blocked in the build environment; the parser is unit-tested). Put the path in `weather_csv` of `configs/paper7/twin_robust.yaml`.
* **Rain/irrigation inputs.** Needs a log with a timestamp and mm per farm (`input_log_csv`, or `precip_mm` of the weather file). Gridded rain is a poor stand-in for irrigation and for point rain; a farmer log is the real fix.
* **Second season or site.** No second dataset exists in the repository. Nothing was simulated in its place.

## Limits that stay
One season, two farms, one city; soil moisture only; air temperature only (no humidity, wind, radiation, rain); extended not ensemble Kalman filter; conformal guarantees do not hold under the shift seen here; the what-if interface is consistency-tested, not validated against interventions; the SWIM2 and persistence-paper comparisons rest on abstract-level reading (`docs/research/reports/Twin results versus literature.md`).
