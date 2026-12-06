"""Write a side-by-side CSV (key, English, <language>) for native-speaker review of one language, or all languages in one sheet.
Usage: python scripts/locale_review_sheet.py [lang ...]  ->  app/web/locales/review_<lang>.csv  (columns: section, key, english, translation, reviewer_correction)"""

import csv
import json
import sys
from pathlib import Path

LOC = Path(__file__).resolve().parent.parent / "app" / "web" / "locales"

if __name__ == "__main__":
    en = json.loads((LOC / "en.json").read_text(encoding="utf-8"))
    langs = sys.argv[1:] or sorted(p.stem for p in LOC.glob("*.json") if p.stem != "en")
    for lang in langs:
        d = json.loads((LOC / f"{lang}.json").read_text(encoding="utf-8"))
        out = LOC / f"review_{lang}.csv"
        with open(out, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["section", "key", "english", f"{lang} ({d['_name']})", "reviewer_correction"])
            for sec in ("ui", "crops", "factors"):
                for k, v in en[sec].items():
                    w.writerow([sec, k, v, d[sec][k], ""])
        print("wrote", out.relative_to(LOC.parent.parent.parent))
