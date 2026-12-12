#!/usr/bin/env python3
"""Copy plan.json into site/plan.js so the static site works from file:// too."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent
plan = json.loads((here / "plan.json").read_text())
(here / "site" / "plan.js").write_text("window.PLAN = " + json.dumps(plan, indent=1) + ";\n")
print("wrote site/plan.js with", len(plan["days"]), "days")
