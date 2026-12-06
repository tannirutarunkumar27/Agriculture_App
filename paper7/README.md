# paper7/ — A replay-validated digital twin prototype for field soil moisture

The paper builds an open prototype twin of root-zone soil moisture (FAO-56 water balance, Hargreaves ET0, extended Kalman filter with an optional online crop coefficient, split and adaptive conformal intervals, an irrigation what-if interface) and replays it on two farms of the EcoIrrigate Kolkata sensor data (15-minute readings, January–April 2025). **The main finding is negative:** the twin does not beat persistence at 6, 24 or 72 h, online crop-coefficient adaptation narrows but does not close the gap, and in simulated sensor outages carrying the last reading forward beats the twin. The data explain why: the event-free dry-down of farm 1 did not speed up although evaporative demand rose by about 60%, and the sensor sees more than 1 pp/day of water inputs that no record explains. A valid twin of this field needs the irrigation and rain record.

## Scope and honest limits
* A **replay-validated prototype** (a digital shadow with a what-if interface), not a validated twin: there is no actuation or feedback path and the what-if behaviour is consistency-tested only (no irrigation records exist to validate it).
* One city, two farms, one season; soil moisture only. No crop growth, yield or profit is modelled, and the paper supports no claim about crop choice.
* The air temperature is an interpolated airport report; humidity, wind, radiation, rainfall, irrigation, soil texture and crop labels are absent.
* Extended (not ensemble) Kalman filter; the diurnal split of ET0, the drainage form and the fixed root-zone depth are assumptions.
* `refs.bib` was run through `scripts/verify_refs.py`: the FAO-56 entry is a report (the checker matched a different record, so it is marked unverified), Hargreaves was matched in Crossref by title and authors, and the digital-twin, ensemble-filter and conformal entries were matched; `arxiv2609_13864` is an arXiv-only preprint. See `docs/42_reference_verification_report.md`.

## Files
* `main.tex`: Elsevier `elsarticle` `[preprint,12pt,authoryear]`, highlights, keywords, line numbers, `elsarticle-harv` references, declarations.
* `GUIDE.md`: every formula, figure and table with its purpose (written by `scripts/build_paper_guides.py`, checked by `tests/test_paper_guides.py`).
* `make_assets.py`: run `python3 paper7/make_assets.py` from the repo root. It reads the run record `twin_s0_143c9012_e3feb1a6` (clean-tree, git sha 29bba99), refuses dirty records, writes 6 tables, 1 figure and `macros.tex`, and stops if any of its quoted claims stops being true. One claim ("mean moisture is held constant") failed when first checked against the record and was replaced by what the data show (mean moisture is higher in April).
* `refs.bib`: 12 entries.
* Code: `cropdss/twin.py`, `cropdss/exp_twin.py`, config `configs/paper7/twin_kolkata.yaml`, tests `tests/test_twin.py`, `tests/test_exp_twin.py`.
* Reproduce: `python -m cropdss.run configs/paper7/twin_kolkata.yaml` (needs the EcoIrrigate CSV, not committed; see `docs/28`).

## Novelty (provisional, "to our knowledge")
1. An open, tested twin prototype that couples a water balance, a causal filter that carries the state through outages, and conformal intervals.
2. A twin-versus-persistence protocol with no look-ahead in the evaporative demand, hindsight strata always shown beside the unstratified numbers, simulated outages with a non-causal baseline, and structure checks.
3. A documented negative result with a data-based diagnosis, and a precise statement of the missing input (the actuation and rain record).

## Implementation status
Done: everything in the manuscript. Not possible without your input: irrigation and rain logs, a second depth or independent soil-water measurement, on-site humidity/wind/radiation (Penman–Monteith), soil texture and crop label, more than one season, an ensemble filter comparison, a live data link.

## Target journals (to verify against each Guide for Authors; none was checked in this session)
Smart Agricultural Technology; Computers and Electronics in Agriculture; Agricultural Water Management (fit to be checked, a negative result may be a hard sell); Artificial Intelligence in Agriculture; Biosystems Engineering. See `docs/research/reports/Journal formats for crop AI papers.md` for the format research done for Papers 2–6. A methods or negative-result track, if the journal offers one, fits best.

## Before submission
* Fill the author block (`authors.tex`), journal, competing-interest statement, repository URL or DOI, and the EcoIrrigate access date.
* Verify the FAO-56 equation numbers against the original publication.
* Check the AI-use statement matches your actual use and the journal's policy.
* `SUBMIT_FIRST.md` in the zip lists every placeholder.
