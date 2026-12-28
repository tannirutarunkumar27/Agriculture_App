# Reproducing the papers

Software used: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, scikit-learn 1.10.0, matplotlib 3.11.2; TeX Live 2023 (pdfTeX 3.141592653-2.6-1.40.25).
Random seeds: fold assignment `seed=0` (`evaluate_revision.py`, `evaluate_robustness.py`, `common.py`); placebo draws seeded by fold index; nested-K inner folds `seed=100`; random forests `random_state=0`; bootstrap seeds 1 and 2 with 1500 resamples.

## Inputs that are NOT in the repository (licences unresolved; do not commit them)
| Input | Where to get it | Where the scripts look |
|---|---|---|
| APY crop area, `crop_production` 1997-2015 | Directorate of Economics and Statistics via the Open Government Data platform (data.gov.in); the team used a public GitHub mirror of a Kaggle copy | `data_raw/crop_production_APY_1997_2015.csv` or env `APY_CSV` |
| ICRISAT District Level Database (replication) | ICRISAT Dataverse, doi 10.21421/D2/XFB1BZ | env `EXTRA_DATA` (see `knowledge/harness.py`) |
| NASA POWER monthly climate normals | already baked into `lovable-app/src/data/places.json` (district centroids, 2001-2025); record the POWER version and pull date before submission | in repo |

Inputs in the repository: `lovable-app/src/data/{places,engine-data,state-matrices,state-practice}.json`; the app's FAO-style table is `engine-data.json` -> `envelopes`.

## Order of scripts (each writes a JSON next to it)
1. `knowledge/build_state_matrices.py`  -> `evaluation.json`, state tables
2. `knowledge/evaluate_alternatives.py` -> `evaluation_alternatives.json` (data efficiency, unseen state, out of time, ICRISAT)
3. `knowledge/evaluate_method.py` -> `evaluation_method.json`;  `evaluate_extended.py`, `evaluate_features.py`, `evaluate_within_state.py`
4. `knowledge/evaluate_robustness.py` -> `evaluation_robustness.json` (random forest, spatial blocks)
5. `knowledge/evaluate_revision.py` -> `evaluation_revision.json` and `knowledge/data_manifest/*.csv` (about 35 s)
6. `python3 papers/make_figs.py` then `python3 papers/latex/render.py`; compile each folder in `papers/latex/` with `pdflatex main.tex` twice.

## Mapping of tables to scripts
- Paper 1 Tables 1, 2, 3, 5: `evaluation_revision.json` (+ `evaluation_robustness.json` for classifiers); Table 4: `evaluation_alternatives.json`, `evaluation_method.json`.
- Paper 2 Table 1, Figures 3-5: `evaluation_revision.json`, `evaluation_alternatives.json`.

## District matching
APY district names are normalised (accents, punctuation, "and"/"&") and matched inside the state, then fuzzily (difflib ratio >= 0.85) to the app's district table (`common.match_district`). Result: 602 of 735 app districts matched; the list is `knowledge/data_manifest/analysed_districts.csv` and the unmatched APY names are `unmatched_apy_district_names.csv`. Boundary changes are not modelled.

## Licence status of inputs (what has and has not been verified)
See `reports/State crop papers literature check.md` (local) - APY original licence, ICRISAT's own terms, NASA POWER licence and Ecocrop terms are unverified; the SHC repository and Zenodo record are CC BY 4.0. Publish derived tables and scripts only.
