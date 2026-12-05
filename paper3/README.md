# paper3/

Manuscript for **Paper 3: prediction intervals for soil-moisture forecasts under sensor dropout and temporal drift** (EcoIrrigate Kolkata data; dropout simulated).

* `main.tex`, `refs.bib` -- neutral natbib article (venue not chosen). `refs.bib`: **every entry is UNVERIFIED** (written from memory, publisher hosts blocked); `fan2026cpmda` and `ecoirrigate2025` are missing author/venue fields and must be completed. Author names are placeholders.
* `make_assets.py` -- run `python3 paper3/make_assets.py` from the repo root. Reads the committed records `sensor_conformal`, `sensor_drift`, `sensor_scores`, **refuses dirty-tree records**, writes `generated/*.tex` and `figures/*.pdf`, and **stops if a quoted claim stops being true** (it already caught one wrong claim from docs/37: the one-sided tracker is not the cheapest coverage-tracking rule at cost ratio 10).
* Not compiled by the assistant (no TeX installation in the sandbox): compile in Overleaf, check every reference and fill the author block before submission.
* Scope: only the real-sensor study (docs/28, 29, 37). The Kaggle-table missing-data experiments (docs/10, 14, 21) are not in this manuscript; a combined paper would add a section from `missing_conformal_*` records.
* The data file is CC BY 4.0, not redistributed (`data/external/`); the dataset attribution must be completed.
