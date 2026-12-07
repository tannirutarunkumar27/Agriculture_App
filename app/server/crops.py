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
SOIL_JSON = DATA / "soil_rules.json"              # generated, gitignored for the same licence reason as envelopes.csv

# EcoCrop letter codes -> the classes a farmer can answer. Texture: L light, M medium, H heavy, W wide (all three), O organic (not a class we ask about, ignored).
# Drainage: I imperfect, W well, E excessive; this table has no "poor" code, so a field where water stands for days is matched to I (nearest available class: an approximation).
# Salinity: L low, M medium, H high; the table gives classes, not dS/m, so no numeric threshold is claimed.
_TEXTURE = {"L": "light", "M": "medium", "H": "heavy"}
_DRAINAGE = {"I": "poor", "W": "good", "E": "excessive"}
_SALINITY = {"L": "low", "M": "medium", "H": "high"}
_ORDER = {"texture": ("light", "medium", "heavy"), "drainage": ("poor", "good", "excessive"), "salinity": ("low", "medium", "high")}


def _classes(value, table: dict, wide_means_all: bool) -> set[str] | None:
    if value is None or (isinstance(value, float) and pd.isna(value)) or not str(value).strip():
        return None
    toks = str(value).upper().split()
    if wide_means_all and "W" in toks:
        return set(table.values())
    out = {table[t] for t in toks if t in table}
    return out or None


def build_soil_rules(df: pd.DataFrame) -> dict:
    """crop -> feature -> {optimal, tolerated} from the EcoCrop optimum (TEXT, DRA, SAL) and absolute-range (TEXTR, DRAR, SALR) columns. The tolerated set always contains the
    optimal set. A crop with no parseable class for a feature has no rule for it (it is then never judged on that feature)."""
    rules: dict = {}
    for crop, (prefix, name) in APP_TAXA.items():
        m = df[df["SCIENTNAME"].astype(str).str.startswith(prefix)]
        if name is not None:
            m = m[m["NAME"] == name]
        if len(m) != 1:
            raise ValueError(f"{crop}: expected exactly 1 EcoCrop row for {prefix!r}/{name!r}, found {len(m)}")
        row = m.iloc[0]
        for feat, (c_opt, c_abs, table, wide) in {"texture": ("TEXT", "TEXTR", _TEXTURE, True), "drainage": ("DRA", "DRAR", _DRAINAGE, False), "salinity": ("SAL", "SALR", _SALINITY, False)}.items():
            opt, tol = _classes(row[c_opt], table, wide), _classes(row[c_abs], table, wide)
            if opt is None and tol is None:
                continue
            opt = opt if opt is not None else tol
            tol = (tol or set()) | opt
            rules.setdefault(crop, {})[feat] = {"optimal": [c for c in _ORDER[feat] if c in opt], "tolerated": [c for c in _ORDER[feat] if c in tol]}
    return rules


def load_soil(json_path: Path | str | None = None, rds_path: Path | str | None = None) -> dict:
    """Soil rules from the generated JSON, else built from an ecocrop.rds, else {} (the app then simply does not offer the soil questions' effect)."""
    p = Path(json_path) if json_path else SOIL_JSON
    if p.exists():
        return json.loads(p.read_text())
    if rds_path and Path(rds_path).exists():
        return build_soil_rules(ecocrop.read_table(rds_path))
    return {}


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
