"""Adapter: FAO EcoCrop-derived parameter table (as shipped in the Recocrop R package) -> KnowledgeBase.

Source: https://github.com/cropmodels/Recocrop  (inst/parameters/ecocrop.rds, 1 710 taxa).
  * The package help states the parameters derive from values formerly on FAO's site and are
    "expert opinion and not necessarily optimal".
  * Package CODE is GPL-3; the licence of the FAO-derived DATA rows is UNRESOLVED -> this repo ships
    only this extraction code and the row selectors below, NOT the table (see .gitignore: data/external/).
  * Only temperature and pH are used. EcoCrop rainfall is crop-cycle annual mm and does not match the Kaggle
    ``rainfall`` feature; EcoCrop has no humidity / N / P / K envelopes.

Each Kaggle crop is mapped to ONE taxon by scientific-name prefix (and, where two rows share it, by exact NAME).
Judgement calls (documented, reviewable by an agronomist): rice = Indica paddy; apple = Malus sylvestris;
jute = Corchorus capsularis (C. olitorius is the other jute); coffee = Coffea arabica (robusta differs);
banana = Musa acuminata Colla; kidneybeans = Phaseolus vulgaris ('Bean, Common').
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from .knowledge import Envelope, KnowledgeBase

ECOCROP_URL = "https://raw.githubusercontent.com/cropmodels/Recocrop/master/inst/parameters/ecocrop.rds"
SOURCE = "FAO EcoCrop via Recocrop ecocrop.rds (expert-opinion parameters)"
LICENCE = "UNRESOLVED: FAO-derived data (package code GPL-3); do not redistribute the table"

# kaggle crop -> (SCIENTNAME prefix, exact NAME or None)
CROP_TAXA: dict[str, tuple[str, str | None]] = {
    "rice": ("Oryza sativa L. s. indica", "Rice, paddy (Indica)"),
    "maize": ("Zea mays L. s. mays", None),
    "chickpea": ("Cicer", None),
    "kidneybeans": ("Phaseolus vulgaris", None),
    "pigeonpeas": ("Cajanus", None),
    "mothbeans": ("Vigna aconitifolia", None),
    "mungbean": ("Vigna radiata", None),
    "blackgram": ("Vigna mungo", None),
    "lentil": ("Lens culinaris", None),
    "pomegranate": ("Punica", None),
    "banana": ("Musa acuminata Colla", None),
    "mango": ("Mangifera indica", None),
    "grapes": ("Vitis vinifera", None),
    "watermelon": ("Citrullus lanatus", None),
    "muskmelon": ("Cucumis melo", None),
    "apple": ("Malus sylvestris Mill.", None),
    "orange": ("Citrus sinensis", None),
    "papaya": ("Carica papaya", None),
    "coconut": ("Cocos nucifera", None),
    "cotton": ("Gossypium hirsutum", None),
    "jute": ("Corchorus capsularis", None),
    "coffee": ("Coffea arabica", None),
}

# kaggle feature -> EcoCrop columns (vmin, opt_lo, opt_hi, vmax)
FEATURE_COLS = {
    "temperature": ("TMIN", "TOPMN", "TOPMX", "TMAX"),
    "ph": ("PHMIN", "PHOPMN", "PHOPMX", "PHMAX"),
}


def fetch(dest: str | Path) -> Path:
    """Download ecocrop.rds (77 KB) from GitHub. Needs network; the file is not committed."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(ECOCROP_URL, timeout=60) as r:
        dest.write_bytes(r.read())
    return dest


def read_table(path: str | Path) -> pd.DataFrame:
    """Read the .rds with pyreadr (pip install pyreadr); no R needed."""
    import pyreadr

    return pyreadr.read_r(str(path))[None]


def select_row(df: pd.DataFrame, crop: str) -> int:
    prefix, name = CROP_TAXA[crop]
    m = df[df["SCIENTNAME"].astype(str).str.startswith(prefix)]
    if name is not None:
        m = m[m["NAME"] == name]
    if len(m) != 1:
        raise ValueError(f"{crop}: expected exactly 1 EcoCrop row for {prefix!r}/{name!r}, found {len(m)}")
    return int(m.index[0])


def build_knowledge_base(df: pd.DataFrame, crops: list[str], features: list[str]) -> KnowledgeBase:
    """Envelopes for every crop in ``crops`` that has a taxon mapping, for temperature and pH only."""
    envs = []
    for crop in crops:
        if crop not in CROP_TAXA:
            continue
        idx = select_row(df, crop)
        row = df.loc[idx]
        for feat, cols in FEATURE_COLS.items():
            if feat not in features:
                continue
            vals = [pd.to_numeric(row[c], errors="coerce") for c in cols]
            if any(pd.isna(v) for v in vals):
                continue                                  # missing parameter: no envelope, never imputed
            envs.append(Envelope(crop, feat, *map(float, vals),
                                 source=f"{SOURCE}; row {idx} '{row['NAME']}' ({row['SCIENTNAME']})",
                                 source_version="Recocrop master (ecocrop.rds, 1710 taxa)", licence=LICENCE))
    return KnowledgeBase(envs, crops, features)
