# paper7/ — A prototype digital shadow with a replay evaluation: soil moisture on two farms

The paper builds an open prototype digital shadow of root-zone soil moisture (FAO-56 water balance, Hargreaves ET0, extended Kalman filter with an optional online crop coefficient, split and adaptive conformal intervals, an irrigation what-if interface) and replays it on two farms of the EcoIrrigate Kolkata sensor data (15-minute readings, January–April 2025; one season, two farms, stated in the abstract). It is compared with SWIM2, the closest prior twin, in the related-work section. **The main finding is negative:** the twin does not beat persistence at 6, 24 or 72 h (paired block-bootstrap intervals lie above 1 in 6 of 6 cells), no fitted baseline (climatology, constant or ET0-proportional drift, linear AR, ridge, gradient boosting) beats persistence at 24 or 72 h, and in simulated sensor outages carrying the last reading forward beats the twin. The 72 h adaptive-conformal collapse on farm 2 is an artefact of capping the interval at the largest calibration error. The data diagnosis was **corrected**: the "1–1.6 pp/day of unrecorded water inputs" first reported was a sensor-noise floor; persistent rises are 0.16–0.44 pp/day, cannot be called rain or irrigation, and explain only part of the excess error. A learned model that does not use the twin does beat persistence at 6 h on both farms (median-regression boosting on the hour of day and recent sensor changes, MAE 0.74 times persistence's, intervals below 1), not at 24 h, and not significantly at 72 h; offering it the twin's forecast makes it worse. A valid twin of this field needs the irrigation and rain record. Details: `docs/45_twin_robustness.md`.

## Scope and honest limits
* A **prototype digital shadow with a replay evaluation** (with a what-if interface), not a validated twin: there is no actuation or feedback path and the what-if behaviour is consistency-tested only (no irrigation records exist to validate it).
* One city, two farms, one season; soil moisture only. No crop growth, yield or profit is modelled, and the paper supports no claim about crop choice.
* The air temperature is an interpolated airport report; humidity, wind, radiation, rainfall, irrigation, soil texture and crop labels are absent.
* Extended (not ensemble) Kalman filter; the diurnal split of ET0, the drainage form and the fixed root-zone depth are assumptions.
* `refs.bib` was run through `scripts/verify_refs.py`: the FAO-56 entry is a report (the checker matched a different record, so it is marked unverified), Hargreaves was matched in Crossref by title and authors, and the digital-twin, ensemble-filter and conformal entries were matched; `arxiv2609_13864` is an arXiv-only preprint. See `docs/42_reference_verification_report.md`.

## Files
* `main.tex`: Elsevier `elsarticle` `[preprint,12pt,authoryear]`, highlights, keywords, line numbers, `elsarticle-harv` references, declarations.
* `GUIDE.md`: every formula, figure and table with its purpose (written by `scripts/build_paper_guides.py`, checked by `tests/test_paper_guides.py`).
* `make_assets.py`: run `python3 paper7/make_assets.py` from the repo root. It reads the run records `twin_s0_143c9012_e3feb1a6` (git sha 29bba99) and `twin_robust_s0_02c5ea53_e3feb1a6` (git sha bac7430) and `twin_improved_s0_792e1564_e3feb1a6` (git sha 9d451eb), refuses dirty records, writes 13 tables, 1 figure and `macros.tex`, and stops if any of its quoted claims stops being true. One claim ("mean moisture is held constant") failed when first checked against the record and was replaced by what the data show (mean moisture is higher in April).
* `refs.bib`: 22 entries, checked with `scripts/verify_refs.py` (SWIM2, the persistence paper and the peanut-twin entries were matched in Crossref; claims about them rest on abstracts only; the wording of the Kritzinger definition is unchecked against the full text).
* Code: `cropdss/twin.py`, `cropdss/exp_twin.py`, `cropdss/exp_twin_robust.py`, `cropdss/exp_twin_improved.py`, configs `configs/paper7/twin_kolkata.yaml`, `twin_robust.yaml` and `twin_improved.yaml`, tests `tests/test_twin.py`, `tests/test_exp_twin.py`, `tests/test_exp_twin_robust.py`, `tests/test_exp_twin_improved.py`, and `scripts/download_nasa_power_kolkata.py` (daily weather for the Penman–Monteith check).
* Reproduce: `python -m cropdss.run configs/paper7/twin_kolkata.yaml` then `python -m cropdss.run configs/paper7/twin_robust.yaml` and `configs/paper7/twin_improved.yaml` (needs the EcoIrrigate CSV, not committed; see `docs/28`).

## Novelty (provisional, "to our knowledge")
1. An open, tested twin prototype that couples a water balance, a causal filter that carries the state through outages, and conformal intervals.
2. A twin-versus-persistence protocol with no look-ahead in the evaporative demand, hindsight strata always shown beside the unstratified numbers, simulated outages with a non-causal baseline, and structure checks.
3. A documented negative result with a data-based diagnosis, and a precise statement of the missing input (the actuation and rain record).

## Implementation status
Done and in the manuscript: everything above, including the paired bootstrap, extra baselines, conformal cap diagnostics, the reconciliation with Paper 3's coverage numbers, sensitivity and sensor-artefact checks.
**Coded and unit-tested but NOT run on real data** (the record says `"status": "not run"`): the Penman–Monteith ET0 ablation (needs a weather CSV; run `scripts/download_nasa_power_kolkata.py` where NASA POWER is reachable, then set `weather_csv`), and the rain/irrigation-input ablation (needs a log, `input_log_csv`). **Not possible without your input:** a second season or site, a second depth or independent soil-water measurement, soil texture and crop labels, an ensemble filter comparison, a live data link.

## Target journals (to verify against each Guide for Authors; none was checked in this session)
Smart Agricultural Technology; Computers and Electronics in Agriculture; Agricultural Water Management (fit to be checked, a negative result may be a hard sell); Artificial Intelligence in Agriculture; Biosystems Engineering. See `docs/research/reports/Journal formats for crop AI papers.md` for the format research done for Papers 2–6. A methods or negative-result track, if the journal offers one, fits best.

## Before submission
* Fill the author block (`authors.tex`), journal, competing-interest statement, repository URL or DOI, and the EcoIrrigate access date.
* Verify the FAO-56 equation numbers against the original publication.
* Check the AI-use statement matches your actual use and the journal's policy.
* `SUBMIT_FIRST.md` in the zip lists every placeholder.
