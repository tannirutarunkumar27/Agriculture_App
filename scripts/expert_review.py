#!/usr/bin/env python3
"""Run the blind expert review of the crop advisor (see cropdss/expert.py and docs/50_expert_validation_protocol.md).

  1. python scripts/expert_review.py make --scenarios scenarios.csv --n-raters 3 --out review/        # sheets for the experts + a PRIVATE key
     (scenarios.csv: columns scenario_id and any of season, irrigation, temperature, ph, rainfall, texture, drainage, salinity, previous_crop;
      or build it from real observations with --field-data observations.csv)
  2. Send review/rater_1.csv ... to the experts; they fill `rating` (unfit / marginal / good / unsure) and optionally `comment`.
  3. python scripts/expert_review.py analyse --key review/KEY_PRIVATE.csv --ratings review/rater_1_done.csv review/rater_2_done.csv ... --out review/analysis.json

Needs the app's envelope table (scripts/export_envelopes.py). Keep KEY_PRIVATE.csv away from the raters: it holds the advisor's answers.
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from app.server.crops import load_kb, load_soil, load_tables  # noqa: E402
from cropdss import expert, field_data  # noqa: E402
from cropdss.advisor import Advisor  # noqa: E402


def _advisor() -> Advisor:
    t = load_tables()
    soil = load_soil()
    return Advisor(load_kb(), t.get("seasons"), t.get("family"), t.get("legumes", ()),
                   soil_rules={c: {f: (r["optimal"], r["tolerated"]) for f, r in fr.items()} for c, fr in soil.items()})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--scenarios")
    m.add_argument("--field-data")
    m.add_argument("--n-raters", type=int, default=3)
    m.add_argument("--per-tier", type=int, default=30)
    m.add_argument("--repeat-frac", type=float, default=0.1)
    m.add_argument("--seed", type=int, default=0)
    m.add_argument("--out", required=True)
    an = sub.add_parser("analyse")
    an.add_argument("--key", required=True)
    an.add_argument("--ratings", nargs="+", required=True, help="the filled sheets; the rater name is taken from the file name")
    an.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "make":
        if bool(a.scenarios) == bool(a.field_data):
            ap.error("give exactly one of --scenarios or --field-data")
        sc = pd.read_csv(a.scenarios) if a.scenarios else field_data.scenarios_from_field_data(pd.read_csv(a.field_data))
        tiers = expert.advisor_tiers(_advisor(), sc)
        if tiers.attrs["abstained"]:
            print(f"{len(tiers.attrs['abstained'])} scenario(s) dropped because the advisor abstained (too little information)")
        sheets, key = expert.make_review_package(sc, tiers, a.n_raters, a.per_tier, a.repeat_frac, a.seed)
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        for name, sh in sheets.items():
            sh.to_csv(out / f"{name}.csv", index=False)
        key.to_csv(out / "KEY_PRIVATE.csv", index=False)
        print(f"wrote {len(sheets)} sheets of {len(key)} items and KEY_PRIVATE.csv to {out}")
        return 0
    key = pd.read_csv(a.key).fillna({"repeat_of": ""})
    sheets = {Path(p).stem: pd.read_csv(p).fillna({"rating": ""}) for p in a.ratings}
    res = expert.analyse(key, expert.read_ratings(sheets))
    text = json.dumps(res, indent=1, default=float)
    if a.out:
        Path(a.out).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
