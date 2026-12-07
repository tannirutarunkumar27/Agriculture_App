# 47. Project status and next steps (current, 2026-12-07)

Supersedes `16_status_and_next_steps.md` (which is out of date: it predates Papers 6-7, the app and the CI runs). Everything here is on `main`, authored by the owner only. Evidence for every number is in `results/*/metrics.json` (git SHA, data hash, config, seed); the paper generators stop if a quoted claim stops being true.

**Test and CI status:** `scripts/ci_local.sh` passes on `c9a4724` (461 passed, 4 skipped); GitHub CI is green on that commit. CI lints `cropdss tests app` only. Running `ruff check .` over the whole repository reports about 550 findings in `KG-Hybrid`, paper directories and scripts; that is known and outside the CI scope.

## 1. Where each deliverable stands

| Deliverable | Where | State | Honest headline |
|---|---|---|---|
| Paper 1: KG-Hybrid | `paper/kg_hybrid/` | Source only; builds in the owner's Overleaf (figures and bibliography live there) | Legacy model; Paper 2 shows its benchmark is saturated. |
| Paper 2: audit | `paper/` | Manuscript, zip, guide | Kaggle crop labels behave like independent draws; independent agronomic knowledge does not help. A negative result. |
| Paper 3: conformal soil moisture | `paper3/` | Manuscript, zip, real-sensor run (EcoIrrigate Kolkata) | Needs sensor exports with real gaps for a stronger claim. |
| Paper 4: bandits / OPE | `paper4/` | Manuscript, zip | Simulation only; needs real prices and logged advice data. |
| Paper 5: verifiable explanations | `paper5/` | Manuscript, zip | The user study is a protocol (`docs/25`); no ethics-approved study has run. |
| Paper 6: federated DP yield | `paper6/` | Manuscript, zip | Needs covariates and a real federation. |
| Paper 7: digital shadow | `paper7/`, `docs/43`, `45`, `46` | Manuscript compiles (23 pages), zip, three run records | The FAO-56 + Kalman twin does **not** beat persistence (MAE ratio 1.6 / 2.1 / 2.0 at 6 / 24 / 72 h; 1.4 / 1.7 / 1.5 with adaptive Kc). A learned median-regression forecaster beats persistence at 6 h on both farms (0.74 [0.58, 0.85] and 0.74 [0.62, 0.83]); not at 24 h, and the 72 h gain is not significant. The twin adds nothing to it. |
| Farmer app | `app/`, `cropdss/advisor.py`, `docs/44` | Installable PWA + API, 12 languages, read-aloud, offline cache; soil classes and N-P-K status added (`advisor-0.3`) | Guidance only, `validated: false`; translations are machine drafts; not deployed. |
| Farmer tools | `cropdss/irrigation.py`, `cropdss/events.py`, `scripts/make_event_log_template.py` | Built and tested | Defaults are unverified placeholders; event labels need a person. |

None of the papers or the app may be described as field-validated. Submission packages are in `submission/` (see its README); author blocks, CRediT, funding, competing-interest and generative-AI statements are placeholders for the authors.

## 2. Caveats that must travel with any claim

* Paper 7's 6-h gain is a statistical nowcast on the sensor stream, not soil physics. It rests on two farms in one city and one season, with a test month whose regime differs from the training months. An exploratory look at April preceded the official run (disclosed in the paper).
* The EcoCrop letter-code readings (drainage `I` as "poor", texture `W` as "wide") and the class-to-range mappings in the app are my assumptions. Irrigation defaults (p = 0.5, efficiency 0.7, effective rain 0.7) are unverified; the irrigation half-width comes from the farm's own history and breaks under regime shift.
* Journal facts (fees, limits, indexing) are snippet-level; no Guide for Authors page could be opened. Novelty claims are provisional and "to our knowledge". References were checked against Crossref/OpenAlex/DataCite on 2026-12-06 (`docs/42`); arXiv-only entries are not checkable that way. The Paper 7 FAO-56 and Kritzinger et al. entries are flagged unverified.
* The EcoCrop licence for redistributing derived tables is unresolved, so derived CSV/JSON stay gitignored.

## 3. Next steps

### A. Needs the owner, other people, or outside data (cannot be done in this container)

| # | Step | Why it matters | Done when |
|---|---|---|---|
| A1 | Fill the author block, CRediT, funding, competing interests and AI statement; port Paper 2 to the target template; build Paper 1 in Overleaf | Nothing can be submitted without them | Each `SUBMIT_FIRST.md` is empty |
| A2 | Check each target journal's Guide for Authors (fees, length, data policy, negative-result fit); re-run the novelty search on Scopus / Web of Science | Journal facts and novelty are snippet-level | Venue choice recorded per paper |
| A3 | Get a rain and irrigation record for the Kolkata farms, label the candidate events (`make_event_log_template.py`), and re-run `twin_robust` with `input_log_csv` | The missing water input is why the twin fails; this is the single most informative experiment | Twin vs persistence re-scored with a real input log |
| A4 | Obtain field-measured N, P, K, rainfall and humidity with crop labels from several states (`docs/49`), and a second season or site of sensor data | Both Paper 3 and 7 rest on one season | Re-run on held-out season/site; claims restated |
| A5 | Extension-officer / KVK review of soil class mappings, irrigation defaults and crop-specific FAO-56 values | They are my assumptions | Reviewer-signed mapping; defaults replaced or sourced |
| A6 | Native-speaker review of the 11 non-English locales (`scripts/locale_review_sheet.py`) | All are machine drafts | `_status` changed per language by a named reviewer |
| A7 | Ethics approval and DPDP consent, then a farmer pilot and the Paper 5 user study (`docs/25`) | No outcome evidence exists | Approved protocol; pilot data |
| A8 | Decide hosting (HTTPS needed for the PWA) and the EcoCrop licence question | App is not deployed; derived tables cannot be shipped | Host chosen; licence answer on file |
| A9 | Source real data: mandi prices/MSP, a weather-forecast feed, crop-specific Soil Health Card N-P-K thresholds, a pest-pressure source | These factors are still absent from advice | Each factor has a licensed, citable source |

### B. Can be done in this repository

| # | Step | Notes |
|---|---|---|
| B1 | Run the Penman-Monteith and recorded-rain ablations in the twin | Code exists; needs humidity, wind and radiation data (see A3/A4); blocked until then |
| B2 | Add an ensemble Kalman filter and a sequence-model (LSTM/GRU) baseline for the twin | Paper 7 lists both as not done; small data, so expect little change; report either way |
| B3 | Port the deterministic advisor to JavaScript for fully offline advice, with golden-vector parity tests against Python | Stage 2 of the app plan |
| B4 | Add the app's Playwright screenshot checks (per language, 360x640, offline flow) as an optional CI job | Currently run by hand |
| B5 | Add crop-specific allowable-depletion values to the irrigation helper once a verified source is chosen | Needs A5 or a citable table |
| B6 | Clean the out-of-scope lint (`KG-Hybrid`, paper dirs, scripts) or exclude it explicitly in `pyproject.toml` | Whole-repo ruff is noisy |
| B7 | Keep `docs/README.md` and `submission/README.md` current when anything above lands | Both list Paper 7, the app zip and docs 46-47 as of this commit |

### C. Suggested order
A3 and A4 first (they decide whether Paper 7 can claim more than a 6-h nowcast), then A1-A2 for the papers that are already complete (2, 3, 4, 6), A5-A6 before any farmer sees the app, and A7 before any claim about benefit.

## 4. How the project is run

* Commit first, run `scripts/ci_local.sh`, push to `main`, then confirm GitHub CI on the full SHA.
* One contributor (the owner); no co-author trailers or session links in commits.
* Numbers come only from committed clean-tree run records; negatives are reported as negatives; no invented citations.
* No pull requests unless asked.

## 5. Update 2026-12-07 (data and expert-validation audit, `docs/48`)
* Real NASA POWER rainfall, humidity and temperature now exist for the districts of Kerala, Tamil Nadu and Manipur and are joined to the DES yield panel (three committed run records; gridded, not gauge data). Weather did not reliably improve yield forecasts over lagged yields.
* Papers 2-7 now state plainly that they have no field-measured N, P, K, rainfall and humidity from several locations and no expert validation. Paper 2 has a new real multi-state subsection.
* New tooling: field-observation schema and validator (`docs/49`), blind expert-review package and analysis (`docs/50`), assumption register (`docs/templates/assumption_register.csv`). No field campaign and no expert review has been run; that is now the main blocker (A3-A5, A7).
* New B-items: re-run the federated and OPE experiments with the weather covariates; compare POWER rainfall with a gauge once a gauge record exists.
