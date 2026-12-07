"""Write app/server/data/envelopes.csv and soil_rules.json from FAO EcoCrop (ecocrop.rds). Both are gitignored: the redistribution licence of the EcoCrop table is unresolved
(cropdss/ecocrop.py LICENCE), so each deployment builds its own copy. Usage: python scripts/export_envelopes.py [path/to/ecocrop.rds]   (downloads it if absent)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import json  # noqa: E402

from app.server.crops import ENVELOPES_CSV, SOIL_JSON, build_app_kb, build_soil_rules  # noqa: E402
from cropdss import ecocrop  # noqa: E402

if __name__ == "__main__":
    rds = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "external" / "ecocrop.rds"
    if not rds.exists():
        ecocrop.fetch(rds)
    table = ecocrop.read_table(rds)
    kb = build_app_kb(table)
    ENVELOPES_CSV.parent.mkdir(parents=True, exist_ok=True)
    kb.to_csv(ENVELOPES_CSV)
    rules = build_soil_rules(table)
    SOIL_JSON.write_text(json.dumps(rules, indent=1))
    print(f"wrote {SOIL_JSON.relative_to(ROOT)}: soil rules for {len(rules)} crops")
    print(f"wrote {ENVELOPES_CSV.relative_to(ROOT)}: {len(kb.crops)} crops, {kb.covered_cells()} envelopes")
