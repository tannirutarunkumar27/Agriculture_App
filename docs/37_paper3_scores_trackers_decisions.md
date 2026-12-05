# 37 — Paper 3 on real sensor data: normalised / CQR scores with mask features, bounded and aggregated trackers, and a decision layer

Run record: `results/sensor_scores_s0_f3d561e4_e3feb1a6/` (clean tree, git `4fef219`, 5 repeats, 4 protocols x 3 dropout masks x 2 forecasters, April stream with 6-h label delay, alpha = 0.1). Code `cropdss/exp_sensor_scores.py`, config `configs/paper3/sensor_scores_kolkata.yaml`, tests `tests/test_sensor_scores.py`. Dropout is **simulated** on a real series (docs/28). All cells below are means over protocols and masks of the per-cell means; the per-cell 95 % intervals are in the record. Closely spaced methods are not ranked.

## Questions and methods
Starting point (docs/29): a quantile tracker reaches coverage 0.89 at about 15 % more width than the best constant half-width in hindsight. (1) Can a score that knows the mask make intervals adapt per row (`norm_*`: |y - pred| / sigma(x, mask) with sigma a boosted model of out-of-fold training residuals of masked inputs; `cqr_*`: boosted 5 %/95 % quantiles of the change, scores max(lo - y, y - hi))? (2) Can the tracker be bounded and made robust to its step (`track_bounded`, `ewa_trackers` = fixed-share weighted aggregation of trackers, in the spirit of DtACI/AgACI and **not** a faithful port; `sf_ogd` = scale-free online gradient descent, in the spirit of Bhatnagar et al. 2023, **not checked against the reference code**)? (3) What do intervals buy a decision (`decision`: irrigate when the lower bound is below theta = the 10 % quantile of April moisture; a design choice because the data contain no agronomic threshold)?
A first SF-OGD version started its gradient-sum at 1e-12, which makes the first steps enormous (widths 6-19 pp in a smoke run); the initial sum was set to 1 and the step grid to D = 0.1 / 0.25 / 0.5 x the March q99 before the official run. Nothing else was tuned on April.

## Intervals (coverage / mean width in moisture percentage points / worst missing-count-bucket coverage; target 0.90)
| method | forecaster `aug` | forecaster `base_only` |
|---|---|---|
| static (March quantile) | 0.78 / 1.51 / 0.73 | 0.79 / 1.24 / 0.73 |
| ACI | 0.90 / 5.54 / 0.87 | 0.90 / 5.74 / 0.85 |
| tracker, step 0.05 | 0.89 / 3.07 / 0.84 | 0.88 / 3.08 / 0.81 |
| tracker, step 0.1 | 0.89 / 3.52 / 0.85 | 0.89 / 3.65 / 0.82 |
| tracker clipped at 2 x March q99 | identical to the tracker (the clip never binds) | 0.89 / 3.62 / 0.82 |
| aggregated trackers (eta 5) | 0.86 / 2.80 / 0.81 | 0.85 / 2.71 / 0.79 |
| SF-OGD, D = 0.1 / 0.25 | 0.88 / 2.97 / 0.84 ; 0.90 / 3.96 / 0.86 | 0.88 / 3.09 / 0.81 ; 0.90 / 4.50 / 0.84 |
| normalised score + tracker 0.05 | 0.89 / 3.32 / 0.86 | 0.89 / 3.57 / 0.86 |
| CQR + tracker 0.1 | 0.89 / 3.57 / 0.85 | 0.89 / 3.46 / 0.85 |
| oracle constant width | 0.90 / 3.06 / 0.85 | 0.90 / 3.73 / 0.84 |

## Reading (honest)
1. **Mask-aware scores help the unlearned forecaster, not the learned one.** For `base_only`, whose error scale depends strongly on which channels are down, the normalised score reaches 0.894 at 3.57 pp with worst-bucket coverage 0.857, against the plain tracker's 0.888 at 3.65 and 0.824; CQR gives 0.889 at 3.46 pp and 0.850. That is 2-5 % narrower and about 3 points better in the worst mask bucket. For `aug` there is no gain: the plain tracker at step 0.05 already has 0.887 at 3.07, narrower than the normalised score at the same coverage (3.32).
2. **The aggregated trackers are not better than a single tracker**: eta 5 gives 0.860 at 2.80 pp, below the frontier of the plain tracker (step 0.02: 0.871 at 2.57). They under-cover because the fixed-share mass drifts to small-step experts. **SF-OGD** is on the same frontier as the tracker (D = 0.25: 0.898 at 3.96, about 6 % narrower than the tracker would need at that coverage) and is parameter-light, but we only call this indicative.
3. **Bounding costs nothing**: the clipped tracker equals the unclipped one (the bound never binds), so a finite-width guarantee is free here.
4. **No method closes the gap to the hindsight constant width** (3.06 / 3.73 pp) at coverage 0.90; the best online methods sit 8-15 % above it. The static intervals remain invalid (0.78-0.79) and ACI remains 1.5-1.8x wider than the best online method.

## Decisions (theta = April 10 % quantile; stress events realised in 10 % of steps; false alarm cost = 1; costs per step, `aug`)
| rule | sensitivity | false-alarm rate | cost, miss:false = 2 | 5 | 10 |
|---|---|---|---|---|---|
| point forecast, no interval | 0.30 | 0.01 | 0.149 | 0.356 | 0.702 |
| static interval | 0.88 | 0.16 | 0.164 | 0.199 | 0.258 |
| ACI | 0.92 | 0.39 | 0.369 | 0.394 | 0.435 |
| tracker, step 0.1 (90 % two-sided) | 0.91 | 0.25 | 0.241 | 0.268 | 0.312 |
| normalised + tracker 0.05 | 0.95 | 0.23 | 0.220 | 0.235 | 0.262 |
| CQR + tracker 0.05 | 0.95 | 0.21 | 0.196 | 0.211 | 0.236 |
| decision-calibrated one-sided tracker (level r/(1+r)) | 0.75 / 0.88 / 0.91 | | **0.151** | **0.196** | **0.244** |

1. **Intervals pay off when misses are costly.** The point forecast catches 30 % of stress events and its cost grows with the miss penalty (0.70 at ratio 10); any interval rule cuts that to 0.24-0.44. At ratio 2 the point forecast (0.149) is as good as the best interval rule: no interval is needed when a miss costs only twice a false alarm.
2. **A 90 % two-sided interval is the wrong tool for this decision.** Its lower bound over-covers (false alarm 0.25-0.39); the one-sided tracker at level r/(1+r) has about the cost of the best rule at each ratio (0.151 / 0.196 / 0.244) and is the only rule built for the stated costs. Under-covering static intervals also score well at ratios 2-5 (0.164, 0.199), because the stress threshold sits in the lower tail and the optimism costs few misses; they are not recommended (they are invalid and their cost would change with the event rate).
3. At theta = the 25 % quantile (in the record) sensitivity is near 1.0 for all interval rules and costs are lower; the conclusions are the same.
4. Caveats: simulated dropout, two farms, one April; theta is a design choice and the decision costs are illustrative, not agronomic; the one-sided bound's coverage is tracked (0.83 at target 0.833, 0.91 at 0.909 in the smoke run) but its rows are not part of the interval table.
