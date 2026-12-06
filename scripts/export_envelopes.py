"""Write app/server/data/envelopes.csv from FAO EcoCrop (ecocrop.rds). The CSV is gitignored: the redistribution licence of the EcoCrop table is unresolved
(cropdss/ecocrop.py LICENCE), so each deployment builds its own copy. Usage: python scripts/export_envelopes.py [path/to/ecocrop.rds]   (downloads it if absent)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.server.crops import ENVELOPES_CSV, build_app_kb  # noqa: E402
from cropdss import ecocrop  # noqa: E402

if __name__ == "__main__":
    rds = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "external" / "ecocrop.rds"
    if not rds.exists():
        ecocrop.fetch(rds)
    kb = build_app_kb(ecocrop.read_table(rds))
    ENVELOPES_CSV.parent.mkdir(parents=True, exist_ok=True)
    kb.to_csv(ENVELOPES_CSV)
    print(f"wrote {ENVELOPES_CSV.relative_to(ROOT)}: {len(kb.crops)} crops, {kb.covered_cells()} envelopes")
