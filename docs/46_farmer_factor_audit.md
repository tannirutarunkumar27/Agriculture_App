# 46. Farmer-factor audit of Paper 7 and the app: what was missed, what was wrong, what was added

Scope: after the Paper 7 digital shadow (docs/43, docs/45) and the farmer app (docs/44) were finished, we asked two questions. Which real-world factors for a farmer are still missing, and did we make mistakes? This note answers both, says what was implemented, and says what cannot be done without data or people. Nothing here has been validated on a farm.

## A. Mistakes found and fixed

| # | Mistake | Where | Fix |
|---|---|---|---|
| 1 | Paper 7 and the docs still called the prototype "replay-validated" after the robustness study showed it loses to persistence and that no actuation record exists to validate against. "Validated" overstated it. | `paper7/main.tex`, `scripts/build_paper_guides.py`, `docs/43`, `docs/README.md` | Reworded to "replay-evaluated digital shadow". |
| 2 | A discussion sentence said "learned baselines lose" after the median-regression learner was shown to win at 6 h. The two statements contradicted each other. | `paper7/main.tex` ("What we did not do") | Rewritten: the squared-loss learners lose in every cell, the median-regression learner wins only at 6 h. |
| 3 | The soil-moisture data diagnosis and the improved forecaster were reported in separate places, so a reader could miss that the twin adds nothing to the 6-h gain. | `paper7/main.tex` Sec. 5.7, discussion | Added "What the positive result means" paragraph. |
| 4 | The app asked about pH, rain and temperature but ignored soil texture, drainage and salinity, although EcoCrop has tolerance classes for all three. Crops for waterlogged or salty fields could be shown as "suits well". | `cropdss/advisor.py`, API, UI | Added (Section C). |
| 5 | `verify_refs.py paper7` overwrote the shared reference report with one paper's results. | repo hygiene | Restored the file; run with no arguments. |
| 6 | The NASA POWER parser test failed in CI because `requests` was imported at module top. | `scripts/download_nasa_power_kolkata.py` | Lazy import (commit 33dbe38). |

No result number in any manuscript changed in this audit; all still trace to the committed `results/*/metrics.json`.

## B. Real-world factors for a farmer: covered and missed

| Factor | Status | Notes |
|---|---|---|
| Soil pH, rainfall, temperature, season, irrigation, previous crop | Covered (app v1) | Published EcoCrop ranges; not validated on farms. |
| Soil texture, drainage, salinity | **Added now** | Class-level only (see caveats). |
| When to irrigate and how much | **Added now** (`cropdss/irrigation.py`, `POST /api/v1/irrigation`) | FAO-56 allowable-depletion rule with an uncertainty band and an optional rain credit. |
| Rain and irrigation records (the missing input behind the twin's failure) | **Tool added** (`cropdss/events.py`, `scripts/make_event_log_template.py`) | Detects candidate wetting events from the sensor, writes a labelling sheet, reads back a log the twin can use. A person must label the events; unlabelled rows are never used. |
| Sensor health (stuck values, spikes, gaps, out-of-range) | **Added now** | Same script, `health` command. |
| Soil N-P-K (Soil Health Card) | **Status only (added in `advisor-0.3`, see `docs/48`)** | Typed values are classed low/medium/high with unverified cut points and do not change a crop's tier; EcoCrop has no fertility ranges, so crop-specific suitability and doses still need a licensed, citable source. |
| Prices, MSP, profit | Missed | Only synthetic prices exist. Needs real mandi/MSP data. |
| Pests and disease | Missed | Needs a pest-pressure data source and local expertise. |
| Crop duration against season length, frost, heat spells | Missed | Needs crop-calendar and forecast data. |
| Weather forecast ingestion (rain credit uses a number the user types) | Missed | Needs a forecast source and a decision on trust. |
| Water cost, fuel/electricity, labour, insurance, market distance | Missed | Farm-specific; needs user input design. |
| Second season or site for the twin, Penman-Monteith, rain/irrigation ablations | Not possible | No such data exist in this repository. |
| Extension-officer review and farmer trial | Not done | Required before any real use. |
| Native-speaker translation review | Not done | All 11 non-English locales are machine drafts and flagged as such. |

## C. What was implemented

**Soil classes in the advisor (`advisor-0.2`).** The farmer can optionally answer three picture questions: soil type (light/medium/heavy), what water does after heavy rain (stands / drains in a day / sinks fast) and visible salt (none/some/many). Each crop has an optimal and a tolerated set per feature, parsed from the EcoCrop letter codes (`TEXT/TEXTR`, `DRA/DRAR`, `SAL/SALR`) by `app/server/crops.py::build_soil_rules`. The tier is *unfit* outside the tolerated set, *marginal* inside it but outside the optimal set, and unchanged otherwise. Reasons are returned as codes (`texture_off`, `drainage_marginal`, ...) with the crop's best classes, and the app translates them in all 12 languages. Unanswered soil questions never penalise a crop.

Assumptions, none verified against the EcoCrop documentation: letter `W` is read as "wide" for texture only; drainage code `I` is mapped to "poor"; EcoCrop salinity has class letters but we attach no dS/m values, so the app asks the farmer for a visual class. Because the intervals are wide, results are often *marginal* rather than clearly good. The derived `soil_rules.json` is gitignored like the other EcoCrop-derived files (licence unresolved); rebuild with `scripts/export_envelopes.py`.

**Irrigation helper (`cropdss/irrigation.py`).** Trigger level = FC - p (FC - WP); the dose is the deficit times root depth / efficiency. The decision is three-state (*irrigate now*, *check soon*, *ok*) using a half-width taken from the farm's own sensor history (`halfwidth_from_history`) so that an uncertain reading does not silently decide. A rain credit can turn *irrigate now* into *wait for rain*. Defaults (p = 0.5, application efficiency 0.7, effective rain 0.7) are unverified placeholders; crop-specific FAO-56 values are not included. The half-width comes from the farm's own past, which breaks when the regime changes (as it did between March and April in the Kolkata data).

**Event log (`cropdss/events.py`).**
```bash
python scripts/make_event_log_template.py template data/external/kolkata_unified_dataset.csv --farm Kolkata_Farm_1 --zr-mm 300 --out event_template_farm1.csv
# a person fills `kind` (rain / irrigation / other / none) and `mm_applied` where known
python scripts/make_event_log_template.py log event_template_farm1.csv --farm Kolkata_Farm_1 --out irrigation_log.csv
python scripts/make_event_log_template.py health data/external/kolkata_unified_dataset.csv --farm Kolkata_Farm_1
```
Put the log path in `input_log_csv` of `configs/paper7/twin_robust.yaml`. A detected rise is a candidate, not a fact.

## D. Tests

`tests/test_irrigation.py`, `tests/test_events.py`, `tests/test_soil_rules.py`, and additions to `tests/test_advisor.py`, `tests/test_app_api.py` and `tests/test_locales.py` (soil reason codes in all 12 locales). The new screens were also walked in headless Chromium at 360x640 in Hindi and Odia: texture/drainage questions render, glyphs render, no raw keys or unresolved placeholders.

## E. What still blocks real use

Extension-officer review of the class mappings and irrigation defaults; native-speaker translation review; a pilot with farmers and consent (docs/43 stage 7); real price and forecast sources; a recorded rain/irrigation log for a second season before any twin claim beyond a 6-h learned nowcast; and a resolution of the EcoCrop licence before any derived table is shipped.
