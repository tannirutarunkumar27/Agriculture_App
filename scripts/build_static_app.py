"""Build the data file that lets the PWA compute advice in the browser (app/web/engine.js), and optionally a self-contained static copy of the app.

    python scripts/build_static_app.py                 # writes app/web/engine-data.json (gitignored: EcoCrop-derived numbers, redistribution licence unresolved)
    python scripts/build_static_app.py --dist dist/app # also copies app/web + the data file into dist/app, ready for any static HTTPS host

Needs app/server/data/envelopes.csv and soil_rules.json (python scripts/export_envelopes.py). Nothing here calls the network.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.server.crops import APP_CROPS, APP_FEATURES, load_kb, load_soil, load_tables  # noqa: E402
from cropdss.recommend import FACTORS  # noqa: E402

WEB = ROOT / "app" / "web"


def engine_data(kb, soil: dict, tables: dict) -> dict:
    env: dict = {}
    for (crop, feat), e in kb.env.items():
        env.setdefault(crop, {})[feat] = [e.vmin, e.opt_lo, e.opt_hi, e.vmax]
    return {"_source": "FAO EcoCrop via Recocrop (expert-opinion parameters); season/rotation tables are author assumptions. Licence for redistribution UNRESOLVED. Not validated.",
            "crops": list(kb.crops), "features": list(kb.features), "envelopes": env, "soil_rules": soil,
            "seasons": tables.get("seasons", {}), "family": tables.get("family", {}), "legumes": list(tables.get("legumes", [])), "factors": list(FACTORS)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dist", type=Path, help="also write a static copy of the app here")
    a = ap.parse_args(argv)
    kb = load_kb()
    assert list(kb.crops) == APP_CROPS and list(kb.features) == APP_FEATURES
    data = engine_data(kb, load_soil(), load_tables())
    out = WEB / "engine-data.json"
    out.write_text(json.dumps(data, separators=(",", ":")))
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size} bytes, {len(data['crops'])} crops)")
    if a.dist:
        if a.dist.exists():
            shutil.rmtree(a.dist)
        shutil.copytree(WEB, a.dist)
        print(f"wrote static app to {a.dist}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
