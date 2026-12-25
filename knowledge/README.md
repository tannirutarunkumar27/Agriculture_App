# State-wise knowledge matrices

The app's national matrix (FAO Ecocrop / ICAR) says what a crop tolerates in general. These files add one matrix **per state**,
learned from where each crop is actually grown in that state, and test whether that helps.

## How it is built (`build_state_matrices.py`)
1. Crop area by state, district, season and crop comes from the APY file (1997 to 2015, MIT-licensed GitHub mirror of Directorate
   of Economics and Statistics data). Only 2001 to 2014 is used, to overlap the climate normals. 604 of 651 districts match the app's 735 districts by name.
2. Each district-crop-season gets the season temperature range and the annual rainfall from the app's NASA POWER district normals.
3. For each state and crop, the area-weighted 5th, 25th, 75th and 95th percentiles become the envelope `[min, optimum low, optimum high, max]`
   for temperature and for rainfall. Temperature uses both ends of the season range, exactly as the app scores it.
4. Three tiers: the state value is blended with the pooled national observed envelope with weight `n / (n + 10)` (n = districts growing the crop),
   and that is blended with FAO where the crop has too few records. Crops grown in fewer than 5 districts of a state keep the national envelope.
5. Result: 32 states, 500 state-crop envelopes (`lovable-app/src/data/state-matrices.json`). Soil pH stays national, because no state soil data was reachable.

## Test (`evaluation.json`)
5-fold, **held-out districts within each state**; matrices are built without the test districts. For each held-out district, every crop is scored
with the same rule as the app and we measure how well the score separates crops that are grown there (above 0.5% of cropped area) from those that are not (AUC; 0.5 = chance).

| Matrix | Mean AUC (588 districts) | 95% interval |
|---|---|---|
| National FAO / ICAR | 0.550 | 0.537 to 0.562 |
| National observed (pooled over India) | 0.644 | 0.634 to 0.655 |
| Shuffled state (a different state's matrix) | 0.570 | 0.564 to 0.577 |
| **State matrix** | **0.664** | 0.652 to 0.676 |

State minus pooled national observed: +0.020 (0.010 to 0.029); better in 22 of 27 states. State minus shuffled state: +0.094 (0.086 to 0.101).

## What this does and does not show
- The state signal is real: a wrong state's matrix scores much lower than the right one.
- The gain over one pooled observed matrix is small (about 2 points of AUC).
- **Grown is not suited.** The test asks "does the matrix predict what farmers grow", which also reflects markets, subsidies, irrigation and habit. It is not a test of agronomic suitability or yield.
- Districts in one state are neighbours with similar climates, so held-out districts within a state are an optimistic test. A harder test (hold out a whole agro-climatic region) is not done yet.
- The area units and the upstream licence of the crop file are not verified. Several crops (watermelon, muskmelon, pomegranate) are not in it at all.
- Status in the app: opt-in "Knowledge used" switch on the result screen, labelled experimental. The default stays the national matrix.

Re-run: `APY_CSV=/path/to/crop_production_APY_1997_2015.csv python3 knowledge/build_state_matrices.py`
(source: github.com/surajs2005/-Crop-Production-in-India-project-, MIT).

## Extended tests (`evaluate_extended.py`, `evaluation_extended.json`) - read this before quoting the numbers above
Stricter protocol: one fixed season per crop for every method, a rank metric, leave-whole-region-out, a data-driven rival, and a sweep of the shrinkage constant K.

| Setting | FAO | Pooled observed | State matrix (K=10) | Shuffled state | Logistic regression (pooled / with state) |
|---|---|---|---|---|---|
| Same-state held-out districts, one national season | 0.564 | 0.648 | 0.629 | 0.571 | 0.854 / 0.914 |
| Same, matrices scored with the state's own season | 0.546 | 0.650 | 0.667 (K=20: 0.673) | 0.578 | 0.854 / 0.914 |
| Whole regions held out (no state matrix possible) | 0.566 | 0.623 | n/a | n/a | 0.831 |

What changes:
- The state matrix still beats FAO and the shuffled-state placebo everywhere.
- Its gain over one pooled matrix **depends on using the state's own typical season for each crop**. With one national season the state matrix is *below* the pooled one. The earlier "+0.020" is therefore fragile.
- A plain per-crop logistic regression on the same climate numbers beats every matrix by about 0.2 AUC, and still scores 0.83 on regions it has never seen. As a predictor of what is grown, the matrices are not competitive. Their case is that they are readable, editable and usable as a prior, not that they predict better.
- Both the matrices and the classifier are fitted to "what is grown", so none of this tests agronomic suitability.

## Which extra information helps? (`evaluate_features.py`, `evaluation_features.json`)
Per-crop logistic regression, AUC across crops in each held-out district, every comparison on the same districts.

| Subset (districts) | Climate only | + state | + soil | + soil + state | + irrigation | + matrix scores |
|---|---|---|---|---|---|---|
| Soil data (453) | 0.8816 | 0.9362 | 0.8919 | 0.9363 | - | 0.885 |
| Irrigation share (225) | 0.8725 | 0.9122 | - | - | 0.8847 | - |
| Soil and irrigation (159) | 0.8473 | - | 0.8594 | - | 0.8625 (both: 0.8706) | - |

- Knowing the **state** is by far the biggest gain (about +0.05 AUC). Soil and irrigation help a little on their own (+0.01) but add almost nothing once the state is known. Feeding the matrix scores to the classifier adds about +0.003.
- **Yield-weighted** envelopes were slightly worse than area-weighted ones (state matrix 0.6619 vs 0.668; difference -0.0061, 95% CI -0.0105 to -0.0022), so the app keeps area weights.
- Reading: most of what predicts "grown" is local practice (what the state already grows), not extra agronomy. That is why the app now shows, next to each crop in state mode, **what share of the state's cropped land it covers** (`state-practice.json`, straight from the records, not a model).
- Soil data: Soil Health Card district medians (CC BY 4.0 per the dataset repo, from an unreviewed manuscript; range-filtered; 483 of 735 districts). Irrigation: ICRISAT district database (CC BY 4.0 per the repo; 231 districts). Neither is verified against the original source.
- Shrinkage constant changed from K=10 to K=20 after the sweep (main protocol: state matrix 0.668 vs pooled 0.644, FAO 0.550). Choosing K on the same folds is mildly optimistic.

## Alternatives for a paper (`evaluate_alternatives.py`, `PAPER_PLAN.md`)
Data efficiency, yield validation, leave-one-state-out with a regional prior, out-of-time and an ICRISAT replication. Short version: learned envelopes beat FAO by about 0.15 AUC and
the state matrix beats one pooled matrix by about 0.02 to 0.03 (replicated), but a plain classifier beats every matrix by about 0.24 AUC at all data sizes and regional (neighbour) priors do not transfer.
`PAPER_PLAN.md` lists the claims the data support and the ones they do not.

## Method attempt and the within-state test (`evaluate_method.py`, `evaluate_within_state.py`, `PAPER_PLAN.md` v3)
A practice-weighted state envelope (crop's share of the state's land plus the climate fit) scores 0.925, but the share alone scores 0.921. Across-crop presence AUC mostly measures local prevalence, so the earlier "classifier beats matrices by 0.24" is mostly prevalence.
Within one state and one crop (which districts grow it), everything is weak (0.58 to 0.64): state matrix beats pooled by +0.024, FAO is no better than pooled, a climate-only classifier is 0.035 above the state matrix. Soil adds nothing there; irrigation adds about +0.026 (borderline).
