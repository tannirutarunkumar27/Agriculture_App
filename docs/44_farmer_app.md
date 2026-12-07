# 44 — Farmer app (installable PWA, 12 languages)

Built after the owner asked for an app farmers can install and use in their own language. Decisions taken with the owner: installable web app (PWA) rather than a native APK; a small server API with an offline cache of the last advice; English plus eleven Indian languages; voice read-aloud and picture-first screens; an honest advisor (suitability and abstention) rather than a single "best crop".

## Why it does not show a classifier's "best crop"
Paper 2's audit found the Kaggle crop labels behave like independent draws, so a model trained on them cannot be presented as trustworthy; prices in this repository are synthetic; the soil-moisture twin lost to persistence (docs/43). What is defensible is a transparent check of the field against published crop tolerance ranges, with the reason shown and the unconsidered factors listed.

## What the engine does (`cropdss/advisor.py`)
* Input: any subset of temperature, soil pH, annual rainfall (each a number or an interval), plus season, irrigation and previous crop.
* Per crop (36: the Kaggle 22 plus 14 common Indian crops, each mapped to exactly one EcoCrop row): trapezoid margin per supplied feature (`knowledge.trapezoid`). *Suits well* = every margin at least 0.5 over the whole interval; *Does not suit* = the whole interval outside the crop's tolerance; otherwise *Possible with care*. Season off-window lowers "suits well" to "possible"; rotation adds a note only.
* Irrigated land ignores a rainfall shortfall (not an excess). Unsupplied features are never penalised. Fewer than two informative inputs: abstain.
* Output is reason codes plus numbers, translated in the browser; `validated` is always false; `factors_used` / `factors_missing` come from `recommend.FACTORS`.

## Evidence it works as built
* 50 tests: `test_advisor.py` (tiers, abstention, interval conservatism, irrigation, season/rotation, ordering, rejection of bad input), `test_app_api.py` (shape, 422 on 8 bad bodies, nothing persisted), `test_locales.py` (12 files: identical keys, placeholders, no empty or untranslated strings, every reason code, crop id and factor id translated, the KVK pointer survives), `test_app_pwa.py` (manifest, service-worker precache list, no `innerHTML`, only two storage keys).
* Headless Chromium at 360x720: the full flow completed in all 12 languages with no console errors; service worker activated and cached 24 files; with the network off the app reloads and shows the last advice with a banner; an all-skipped or one-answer path shows the abstain screen. Odia, Hindi, English screens read correctly. The Telugu screenshot rendered in a coarse fallback font of this sandbox; real phones use their own system fonts.

## What I could not do or verify
* **Deploy** (no hosting): `app/Dockerfile` is untested in this sandbox. The PWA needs HTTPS.
* **Translations are machine drafts by an AI model** and unreviewed; some crop and factor names may be wrong or unnatural. Review sheets: `scripts/locale_review_sheet.py`.
* **Voice** was not tested (headless Chromium has no voices); the code reports a missing voice instead of failing silently.
* **Agronomy is not validated:** global EcoCrop ranges, my picture-to-number mappings (`app/web/classes.json`) and season/family tables (`app/server/data/crop_tables.json`) need agronomist review; no farmer-outcome evidence exists. Run an extension-officer pilot (docs/43 stage 7: ethics, consent, DPDP) before public launch.
* **EcoCrop licence** for redistributing derived envelopes is unresolved (`cropdss/ecocrop.py`), so `envelopes.csv` is built at deploy time and gitignored.
* Soil texture, drainage and salinity are optional picture questions (advisor-0.2; EcoCrop letter-code classes, assumptions listed in `46_farmer_factor_audit.md`). `POST /api/v1/irrigation` gives a when-to-irrigate decision from a sensor reading.
* Soil Health Card N, P, K (kg/ha) can be typed in (advisor-0.3): they are shown as low / medium / high **status** using unverified cut points (`NUTRIENT_LIMITS`), and never change which crops suit, because no crop-specific nutrient range is available. Not enough on their own to produce advice.
* Not in v1: prices/profit, crop-specific fertiliser doses, pests, weather forecast. (Location-based climate and optional farmer accounts with several fields were added later: see `52_farmer_app_system_design.md`.)

## What the owner must supply
Hosting and a domain with HTTPS; native-speaker reviewers per language; an agronomist's review of the three assumption tables; an extension partner for a pilot; later, real price and sowing-window data (docs/43).
