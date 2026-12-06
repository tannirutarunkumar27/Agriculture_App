"""The crops the app can judge, how each maps to one EcoCrop row, and the (assumption) season and rotation tables.

The 22 Kaggle crops come from ``cropdss.ecocrop.CROP_TAXA``; the others are common Indian crops added for the app, each mapped to exactly one EcoCrop row by scientific-name prefix
(and exact NAME where the prefix is ambiguous). ``build_app_kb`` fails loudly if a mapping stops being unique.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from cropdss import ecocrop
from cropdss.knowledge import Envelope, KnowledgeBase

EXTRA_TAXA: dict[str, tuple[str, str | None]] = {
    "wheat": ("Triticum aestivum", "Wheat, common"), "sugarcane": ("Saccharum officinarum", None), "groundnut": ("Arachis hypogaea", None), "soybean": ("Glycine max", None),
    "sorghum": ("Sorghum bicolor", "Sorghum (low altitude)"), "pearlmillet": ("Pennisetum glaucum", None), "fingermillet": ("Eleusine coracana", None),
    "sunflower": ("Helianthus annuus", None), "potato": ("Solanum tuberosum", None), "sesame": ("Sesamum indicum", None), "castor": ("Ricinus communis", None),
    "eggplant": ("Solanum melongena", None), "okra": ("Abelmoschus esculentus", None), "onion": ("Allium cepa", "Onion"),
}
APP_TAXA = {**ecocrop.CROP_TAXA, **EXTRA_TAXA}
APP_CROPS = list(APP_TAXA)
APP_FEATURES = ["temperature", "ph", "rainfall"]                      # rainfall = annual mm
COLS = {"temperature": ("TMIN", "TOPMN", "TOPMX", "TMAX"), "ph": ("PHMIN", "PHOPMN", "PHOPMX", "PHMAX"), "rainfall": ("RMIN", "ROPMN", "ROPMX", "RMAX")}
DATA = Path(__file__).parent / "data"
ENVELOPES_CSV = DATA / "envelopes.csv"            # generated, gitignored: EcoCrop's redistribution licence is unresolved (cropdss/ecocrop.py)
TABLES_JSON = DATA / "crop_tables.json"


def build_app_kb(df: pd.DataFrame) -> KnowledgeBase:
    envs = []
    for crop, (prefix, name) in APP_TAXA.items():
        m = df[df["SCIENTNAME"].astype(str).str.startswith(prefix)]
        if name is not None:
            m = m[m["NAME"] == name]
        if len(m) != 1:
            raise ValueError(f"{crop}: expected exactly 1 EcoCrop row for {prefix!r}/{name!r}, found {len(m)}")
        idx = int(m.index[0])
        row = df.loc[idx]
        for feat, cols in COLS.items():
            vals = [pd.to_numeric(row[c], errors="coerce") for c in cols]
            if any(pd.isna(v) for v in vals):
                continue                                              # missing parameter: no envelope, never imputed
            envs.append(Envelope(crop, feat, *map(float, vals), source=f"{ecocrop.SOURCE}; row {idx} '{row['NAME']}' ({row['SCIENTNAME']})",
                                 source_version="Recocrop master (ecocrop.rds, 1710 taxa)", licence=ecocrop.LICENCE))
    return KnowledgeBase(envs, APP_CROPS, APP_FEATURES)


def load_kb(csv_path: Path | str | None = None, rds_path: Path | str | None = None) -> KnowledgeBase:
    """Envelopes from the generated CSV, else built from an ecocrop.rds. Raises FileNotFoundError with the fix if neither exists."""
    p = Path(csv_path) if csv_path else ENVELOPES_CSV
    if p.exists():
        return KnowledgeBase.from_csv(p, APP_CROPS, APP_FEATURES)
    if rds_path and Path(rds_path).exists():
        return build_app_kb(ecocrop.read_table(rds_path))
    raise FileNotFoundError(f"no envelope table at {p}; run `python scripts/export_envelopes.py` (needs data/external/ecocrop.rds or network + pyreadr)")


def load_tables(path: Path | str | None = None) -> dict:
    return json.loads(Path(path or TABLES_JSON).read_text())
