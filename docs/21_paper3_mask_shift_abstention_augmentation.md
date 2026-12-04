# Paper 3 extras: mask shift, abstention, masked-training range

Run record: `results/missing_extras_s0_6ebe3058_4a7d3874/` (clean tree, git `e7a3e6c`, 10 repeats, Kaggle table, XGBoost with native masked-training, alpha 0.1).
Code: `cropdss/weighted_conformal.py`, `cropdss/selective.py`, `cropdss/exp_missing_extras.py`; config `configs/paper3/missing_extras_kaggle.yaml`; tests `tests/test_weighted_selective.py`.

## 1. Mask-shift: calibrate on MCAR 20 %, deploy on different masks
`weighted_marginal` is a classification ANALOGUE of the weighted idea attributed to Fan et al. (weighted conformal, Tibshirani et al. 2019, with the mask density ratio estimated by a logistic classifier of "deployment vs calibration" on the mask). I did not read their paper or code in full; do not describe it as their method.

| deployment masks | method | coverage | mean set size | worst missing-count bucket |
|---|---|---|---|---|
| MCAR 0.4 | unweighted marginal (calibrated at 0.2) | 0.849 | 1.00 | 0.653 |
| MCAR 0.4 | mask-weighted marginal | 0.894 | 1.18 | 0.754 |
| MCAR 0.4 | bucket calibration on shifted masks (needs labelled shifted calibration data) | 0.928 | 1.49 | 0.872 |
| MCAR 0.4 | CP-MDA-Exact-style (complete calibration rows, no calibration masks needed) | 0.933 | 1.50 | 0.897 |
| mixed <= 0.6 | unweighted marginal | 0.884 | 1.00 | 0.622 |
| mixed <= 0.6 | mask-weighted marginal | 0.885 | 1.00 | 0.626 |
| mixed <= 0.6 | bucket / CP-MDA-Exact-style | 0.944 / 0.948 | 1.38 / 1.47 | 0.854 / 0.884 |

Reading (honest):
* Weighting repairs MARGINAL coverage under a clean MCAR rate shift (0.849 -> 0.894, nominal 0.90) at the price of a very low effective sample size (ratio 0.26), but it does not repair the worst missing-count group (0.75): marginal validity is not mask-conditional validity.
* Under the mixed-mask shift the estimated ratio changed nothing (0.885 vs 0.884); the unweighted score was already near 0.88 there, so this scenario cannot show a benefit.
* Only the mask-conditional methods (bucket, CP-MDA-Exact-style) bring the worst group near 0.85-0.90, at roughly 40-50 % larger sets. The trade-off is not removed.
* Tests check the mechanism with a known synthetic shift (coverage 0.8 unweighted -> 0.9 weighted) and that unit weights reproduce the exact order statistic.

## 2. Abstention (selective prediction) under mixed <= 0.6 masks
Risk = top-1 error among answered rows; AURC lower is better; "random" is the null.

| uncertainty score | AURC | risk at 50 % answered | risk at 80 % answered |
|---|---|---|---|
| conformal set size | 0.020 | 0.001 | 0.046 |
| 1 - max probability | 0.020 | 0.001 | 0.045 |
| 1 - margin | 0.019 | 0.001 | 0.044 |
| entropy | 0.021 | 0.002 | 0.051 |
| 5-seed ensemble mutual information | 0.018 | 0.002 | 0.040 |
| missing-sensor count | 0.026 | 0.013 | 0.049 |
| random | 0.114 | 0.113 | 0.117 |
(full-coverage error 0.118.) All informative scores cut error to about 0.1 % at 50 % answered. The AURC confidence intervals of conformal set size, max-probability, margin and the ensemble overlap (e.g. ensemble 0.0180 [0.0147, 0.0214] vs max-prob 0.0195 [0.0151, 0.0240]): there is **no demonstrated advantage** of the conformal set size as an abstention score, and none of the ensemble over simple scores. The missing-sensor count alone is clearly worse. MC-dropout was not run (needs torch); the seed ensemble is the stand-in.

## 3. Masked-training range (`max_rate`)
Accuracy/size across 0.25 / 0.5 / 0.75 differ by at most about 0.02 accuracy and 0.05 set size with overlapping intervals (e.g. mixed 0.6: accuracy 0.863 / 0.883 / 0.879; size 1.093 / 1.077 / 1.075). The default 0.5 is not distinguishable from 0.75 here; 0.25 is slightly worse under mixed 0.6. No tuning claim is warranted.

## Status
Paper 3 buildable-now items are done: faithful CP-MDA analogues, calibration-size ablation, simulated spatial/temporal shift, mask-shift weighted baseline, abstention, range ablation. Still missing for a research-level paper: real sensor missingness / real regional-seasonal shift data (weather file from `scripts/download_nasa_power_manipur.py`), reading the CP-MDA and Fan et al. papers to replace "analogue" with faithful reproductions, a second tabular dataset beyond Kaggle + digits.
