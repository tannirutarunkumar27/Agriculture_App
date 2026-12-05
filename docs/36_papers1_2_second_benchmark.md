# 36 — Papers 1-2: a second benchmark (Ethiopian soil + seasonal-weather table)

Run record: `results/second_benchmark_s0_223ad546_16f4abb3/` (clean tree, git `1f85e1c`). Code `cropdss/exp_second_benchmark.py`, config `configs/paper1/second_benchmark.yaml`, tests `tests/test_second_benchmark.py`. Data: `KG-Hybrid/data/raw/Crop Recommendation using Soil Properties and Weather Prediction (1).csv` (owner-supplied; **source and licence not yet verified**, the crop names point to Ethiopia but the file has no documentation, so describe it as "an owner-supplied soil + weather table of apparently Ethiopian fields" until the provenance is confirmed).

## Why
Every audit claim so far rests on one table (Kaggle Crop_recommendation, 22 crops x 100 rows, generator-like, RF 99.5 %). A reviewer will ask whether the conclusions (saturation, leakage-like structure, knowledge gives nothing) are properties of that one table. This table is structurally different: 3 867 field samples, 12 crops, strongly imbalanced (Teff 1 260 ... Fallow 26), numeric soil (pH, K, P, N, Zn, S) + soil colour + 21 seasonal weather columns.

## Structure (from the data)
The 21 weather columns take only **16 distinct vectors** and each vector maps to a block of rows: they identify the SITE (8 to 693 rows each, 7.4 crops per site on average), not the field. Always predicting the majority crop gives 32.6 % accuracy; predicting each site's majority crop gives 45.3 % in sample. So a model with the weather columns can reach about 45 % by re-identifying the site, without learning anything agronomic.

## Results (accuracy / macro-F1; 5 repeats of stratified 5-fold, leave-site-out = GroupKFold over the 16 sites, one pooled out-of-fold score)
| arm | random 5-fold acc | random macro-F1 | leave-site-out acc | leave-site-out macro-F1 |
|---|---|---|---|---|
| majority crop | 0.326 | 0.041 | 0.326 | 0.041 |
| site majority (train sites only) | 0.451 | 0.145 | 0.326 (unseen site -> global majority) | 0.041 |
| RF, weather only | 0.451 | 0.145 | 0.325 | 0.086 |
| RF, soil numeric + colour | 0.450 | 0.195 | 0.369 | 0.136 |
| RF, all features | **0.508** [0.506, 0.510] | 0.226 | **0.396** | 0.141 |
| XGBoost, all features | 0.504 | 0.235 | 0.396 | 0.153 |

Within-site permutation null (labels permuted within each site, soil-only RF, 20 permutations): real accuracy 0.446 vs null mean 0.347 (95th percentile 0.360), macro-F1 0.205 vs 0.111; all 20 nulls fall below the real value, so p = 1/21 = 0.048, **the smallest p-value 20 permutations can give**, not a precise estimate.

## Reading (honest)
1. **Nothing here is saturated.** The best model reaches 50.8 % (random split) and 39.6 % (new site), against 99.5 % on the Kaggle table. The "near-perfect accuracy" of the Kaggle crop table is a property of that table, not of crop recommendation from soil and weather; this strengthens the audit paper's central claim and answers the single-table objection.
2. **Weather-only models just re-identify the site:** random-split accuracy equals the site-majority baseline (0.451 = 0.451) and falls to chance when the site is unseen (0.325 vs 0.326). Any random-split accuracy for models with such columns overstates generalisation; leave-site-out removes 11 points (0.508 → 0.396).
3. **Soil carries a small real signal:** soil-only RF beats the within-site permutation null and beats the majority baseline on unseen sites (0.369 vs 0.326, macro-F1 0.136 vs 0.041). The gain is modest, and part of it can be a site proxy (soil properties differ by site), so do not read it as agronomic causation.
4. The leave-site-out pooled score is a single partition, so its intervals are degenerate; the honest uncertainty is across sites: per-site accuracy of RF (all features) is 0.366 with a 95 % interval [0.278, 0.454] over 16 sites, against 0.269 [0.146, 0.392] for the majority crop.
5. Limits: provenance and licence unverified; one table, two model families; class labels are what was recorded in the file (a "Fallow" class is not a crop); the 16 sites are not geo-referenced, so no spatial analysis; the knowledge-layer experiments (docs/35) cannot be repeated here because no independent crop-requirement source maps onto these crop names (Teff, Dagussa, Niger seed) in our files.
