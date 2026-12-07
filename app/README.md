# Crop Advisor: installable farmer app (PWA + small API)

Guidance on which crops suit a field, in 12 languages (English, हिन्दी, తెలుగు, தமிழ், ಕನ್ನಡ, മലയാളം, বাংলা, मराठी, ગુજરાતી, ਪੰਜਾਬੀ, ଓଡ଼ିଆ, অসমীয়া), with picture buttons and read-aloud. **It is guidance, not validated advice**: see "What it is and is not".

## Run it
```bash
pip install -e '.[app]' pyreadr
python scripts/export_envelopes.py          # builds app/server/data/envelopes.csv from FAO EcoCrop (downloads the 77 KB table if absent)
uvicorn app.server.main:app --no-access-log # open http://localhost:8000 ; "Add to Home screen" installs it
```
Farmers install it by opening your HTTPS link in Chrome and choosing "Add to Home screen" (or "Install app"). It needs HTTPS in production. `docker build -f app/Dockerfile -t crop-advisor .` builds a deployable image (hosting is your choice; I could not deploy it from here).

## What it is and is not
* **Engine:** `cropdss/advisor.py`. For each of 36 crops it checks the farmer's answers (season, irrigation, soil pH, annual rainfall, growing-season temperature, last crop) and, if given, soil type, drainage and visible salt (and Soil Health Card N, P, K as status only), against published tolerance ranges (FAO EcoCrop trapezoids and soil classes, `cropdss/knowledge.py`) and returns *Suits well / Possible with care / Does not suit* with the reason for each. Picture buttons are numeric intervals (`app/web/classes.json`); a crop is "suits well" only if it suits the whole interval.
* **It abstains** ("not enough information") when fewer than two of soil, rain, temperature are answered, and always lists the 15+ factors it did **not** consider (prices, pests, crop-specific nutrient needs, market distance, insurance, farm size...).
* **Not used on purpose:** the machine-learning crop classifier (our audit found its training labels behave like independent draws), prices (only synthetic ones exist) and the soil-moisture twin (it lost to persistence). No claim is made that following the advice improves yield or income, and the app says so in every language.
* Season and rotation tables (`app/server/data/crop_tables.json`) and the picture-to-number mappings (`classes.json`) are **my assumptions**, flagged in those files; an agronomist must check them.
* **Privacy:** no account, no analytics, no location, no cookies. Only the language and the last advice are kept in the phone's own storage. The server stores and logs nothing (run uvicorn with `--no-access-log`, as the Dockerfile does). The request holds only the anonymous field answers.

## Translations (important)
All 11 non-English locale files are **machine drafts written by an AI model** (`"_status": "machine-draft"`); each shows a "translation under review" badge. A native speaker (ideally an agriculture extension worker) must review each language before real use: `python scripts/locale_review_sheet.py hi te` writes `review_<lang>.csv` side by side with English; after sign-off change `_status` to `reviewed:<name>, <date>` (this hides the badge). Digits stay Latin in inserted numbers. Voice read-aloud uses the phone's installed text-to-speech voice; if the phone has none for the language the app says so (likely for Odia, Assamese and Punjabi on some phones).

## Layout
`app/server` (FastAPI: `/api/v1/advice`, `/crops`, `/health`, serves `app/web`), `app/web` (vanilla ES modules, no build step; `sw.js` makes it work offline), `cropdss/advisor.py` (engine), tests `tests/test_advisor.py`, `test_app_api.py`, `test_locales.py`, `test_app_pwa.py`.

## Known limits
Offline, the app opens and shows the last advice, but cannot compute new advice without the server (a JavaScript port of the engine is the next step if you need that). EcoCrop's redistribution licence is unresolved, so `envelopes.csv` is generated at build time and gitignored. Crops are those of the Kaggle table plus 14 common Indian crops; regional varieties, vegetables beyond potato/onion/brinjal/okra, and tea/rubber/spices are not included.
