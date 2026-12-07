#!/usr/bin/env python3
"""Validate a multi-site field-observation CSV and print its coverage and readiness.

    python scripts/validate_field_data.py my_observations.csv
    python scripts/validate_field_data.py --template docs/templates/field_observations_template.csv      # write an empty template

Exit status 1 if there are validation errors. See docs/49_field_data_collection_protocol.md.
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cropdss import field_data as fd  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--template", metavar="OUT", help="write an empty template CSV and exit")
    ap.add_argument("--min-states", type=int, default=3)
    ap.add_argument("--min-sites", type=int, default=30)
    ap.add_argument("--min-complete-rows", type=int, default=200)
    a = ap.parse_args(argv)
    if a.template:
        fd.template().to_csv(a.template, index=False)
        print("wrote", a.template)
        return 0
    if not a.csv:
        ap.error("give a CSV or --template")
    df = pd.read_csv(a.csv)
    issues = fd.validate(df)
    for i in issues[:50]:
        print(f"{i['severity'].upper():7s} row {i['row']} [{i['column']}] {i['problem']}")
    if len(issues) > 50:
        print(f"... and {len(issues) - 50} more")
    if any(i["severity"] == "error" and i["row"] is None and "required column" in i["problem"] for i in issues):
        return 1
    rep = fd.readiness(df, a.min_states, a.min_sites, a.min_complete_rows)
    print(json.dumps({k: rep[k] for k in ("ready", "checks", "n_errors")}, indent=1))
    print(json.dumps({k: v for k, v in rep["coverage"].items() if k != "per_state"}, indent=1))
    return 0 if rep["n_errors"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
