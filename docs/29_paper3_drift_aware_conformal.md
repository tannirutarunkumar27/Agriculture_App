# 29 — Paper 3 on real sensor data: drift-aware conformal beats ACI's width at the same coverage

Run record: `results/sensor_drift_s0_f64a7d51_e3feb1a6/` (clean tree, git `1fbd8e4`, 5 repeats). Code `cropdss/exp_sensor_drift.py`, config `configs/paper3/sensor_drift_kolkata.yaml`, tests `tests/test_sensor_drift.py`. Same data, splits, protocols and simulated dropout as docs/28 (EcoIrrigate Kolkata; train < Mar 1, calibrate March, test April stream; 6-h horizon; alpha = 0.1). The true label of a forecast is available only 6 h later (24 steps) in every online method.
Motivation: the research report `docs/research/reports/Beating baselines and sharpening novelty.md` (literature evidence there is search-snippet level, marked UNVERIFIED) pointed out that our ACI draws its quantile from March scores only and is capped at their maximum, so its width may be a property of our implementation, not of online conformal in general. The run confirms it.

## Methods
`static` (March, MCAR-0.2 masks) · `aci` (docs/28 implementation) · `decay_h{3,7,14}` recency-weighted conformal: pool = March scores + April scores whose labels have arrived, weight `0.5^(age/half-life)`, test point weight 1 at +inf (in the spirit of non-exchangeable conformal prediction, Barber et al. 2023) · `decay_bucket_h*` the same per missing-count bucket (pooled fallback below ESS 30) · `track_c{0.02,0.05,0.1}` / `track_bucket_*` quantile tracker (the proportional term of conformal PID, Angelopoulos et al. 2023), step = c x March 90 % score quantile, no cap · `oracle` smallest constant half-width that covers 90 % of April (hindsight yardstick; adaptive methods can be narrower than it at lower coverage).

## Results (mean over 4 protocols x 3 mask types; coverage / mean total width in moisture pp; nominal 0.90)
| `aug` model | coverage | width | width / oracle | worst missing-count bucket | worst week |
|---|---|---|---|---|---|
| static (docs/28 baseline) | 0.78 | 1.52 | 0.53 | 0.73 | 0.69 |
| ACI | **0.90** | 5.65 | 1.91 | 0.87 | 0.88 |
| decay, half-life 3 d | 0.87 | 2.76 | 0.91 | 0.82 | 0.85 |
| decay + bucket, 3 d | 0.88 | 2.97 | 0.98 | 0.87 | 0.86 |
| quantile tracker c = 0.05 | 0.89 | 3.09 | 1.02 | 0.84 | 0.87 |
| quantile tracker c = 0.1 | **0.89** | 3.51 | 1.16 | 0.85 | 0.88 |
| oracle (hindsight constant) | 0.90 | 3.06 | 1.00 | 0.85 | 0.86 |

`base_only` (persistence) shows the same ordering: ACI 0.90 / 5.74, tracker c = 0.1 0.89 / 3.68, decay 3 d 0.88 / 3.04, static 0.80 / 1.25. Per protocol (`aug`, MCAR 0.2) ACI width is 4.6 / 5.8 / 6.0 / 5.7 against 2.6 / 3.2 / 3.2 / 3.4 for the tracker at coverage 0.89–0.90.

## Reading (honest)
1. **At matched coverage the quantile tracker is 38 % narrower than our ACI** (3.51 vs 5.65 at coverage 0.89 vs 0.90; 36 % narrower for the persistence forecaster). Recency-weighted calibration is about half the width of ACI (2.76 vs 5.65) but under-covers by 2–3 pp (0.87–0.88). Neither recovers a guarantee; they restore approximate validity at a width close to the hindsight constant.
2. **Why ACI was so wide:** its working quantile sits at the largest March calibration residual (the cap) in 45 % of April steps. Methods that learn from April's own delayed errors do not have that ceiling. The "4–6x wider than typical error" of docs/28 is therefore mostly a statement about calibration source and cap; against the hindsight constant, ACI is 1.8–1.9x wide and the tracker 1.0–1.2x.
3. **Mask-conditional versions help the worst bucket, not the average:** bucketed decay raises the worst-bucket coverage from 0.82 to 0.87 at +8 % width; bucketed trackers did not beat pooled trackers at equal width.
4. **A half-life chosen on March alone (`decay_selected_on_march`, picks 3–14 d, mean 7.2) gives coverage 0.85–0.87:** March has no drift, so validation there cannot choose the half-life April needs; the shortest grid value was best in April. No half-life is claimed optimal.
5. The persistence forecaster is still no worse than the learned one for intervals (docs/28 reading 4 stands).
6. **Limits.** Simulated dropout; one farm pair, one city, one shift event (April); the "oracle" uses April's own labels; no finite-sample guarantee is claimed for the delayed-feedback tracker or for decay weights chosen after seeing the grid; the weights of Barber et al. are meant to be fixed in advance. The difference between methods per protocol is larger than most gaps between tracker settings; use the CIs in the record.

## Novelty consequence
Recency weights for conformal with missing covariates already exist (a 2025 arXiv paper on conformal for incomplete covariates reports decaying weights; a TMLR 2026 paper claims conformal on incomplete time series; both UNVERIFIED, snippet-level — read them before claiming anything). What this run supports is narrower and defensible: (a) a real-sensor, mask-conditional **failure under drift** with a mechanism (exchangeability broken by April's heavier tail), (b) an implementation detail that matters more than the method name (calibration source and cap: width 5.65 vs 3.51 at equal coverage), (c) width reported against a hindsight oracle and per-week and per-bucket coverage, not marginal coverage alone.
