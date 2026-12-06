"""One entry point from a farmer's field description to a ranked, honest crop recommendation.

Before this module the library only chained stages inside experiments. ``Recommender.recommend`` runs, for one field:

  1. a required-input check (it ABSTAINS rather than guess when a model feature is missing);
  2. the classifier's crop probabilities;
  3. a conformal set (LAC): the crops whose probability is high enough that the true best crop is inside with the stated confidence, under exchangeability
     with the calibration data (which the caller must supply; a set size above ``max_set_size`` makes the recommender abstain);
  4. a knowledge check against agronomic envelopes (``KnowledgeBase``): crops outside a hard range are FLAGGED (and demoted when ``knowledge_mode == "demote"``);
     our own audit (paper 2) found that hard knowledge masks hurt accuracy on the Kaggle table, so flagging is the default;
  5. optional season-window, rotation and economics factors, each only if the caller supplies its table or scenarios;
  6. ranking: expected return adjusted for risk (mean-CVaR with the farmer's risk aversion) inside the conformal set when economics are supplied, otherwise by probability;
  7. a list of the decision factors that were NOT used (``missing_inputs``) and caveats that follow from our own results.

It is a composition and an interface, not a validated advisory: nothing in this repository shows that the resulting advice improves a farmer's outcome. All defaults that
encode agronomy (the rotation multipliers) are heuristics for the caller to replace with locally sourced values.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Mapping, Sequence

import numpy as np

from .economics import cvar
from .knowledge import KnowledgeBase

# Decision factors a farmer-facing recommendation should consider, with the group they belong to. The recommender reports which of them it used for a given field.
FACTORS: dict[str, str] = {
    "soil N, P, K": "agronomic", "soil pH": "agronomic", "soil texture / organic carbon / salinity": "agronomic", "temperature": "agronomic", "humidity": "agronomic", "rainfall": "agronomic",
    "season / sowing window": "agronomic", "previous crop / rotation": "agronomic", "irrigation / water availability": "agronomic", "seasonal climate outlook": "agronomic",
    "crop duration / variety": "agronomic", "pest and disease pressure": "agronomic", "climate extremes": "agronomic",
    "output price / MSP": "economic", "input cost": "economic", "price and yield uncertainty (risk-adjusted return)": "economic", "market access (mandi distance)": "economic",
    "insurance / credit": "economic", "farm size": "socio-institutional", "farmer risk attitude": "socio-institutional", "household food-security preference": "socio-institutional",
}

# Heuristic rotation multipliers on expected yield for a crop given the previous crop's family. These are PLACEHOLDERS: the sign follows the agronomic literature in the research
# notes (legume pre-crops raise the next cereal's yield; same-family succession lowers it), the size is not sourced and must be replaced by local values.
DEFAULT_ROTATION = {"after_legume": 1.10, "same_family": 0.90}


@dataclass
class FieldDescription:
    """What a farmer (or an extension worker) can tell us about one field. ``None`` means unknown."""

    features: dict[str, float]                                   # the numeric model inputs, e.g. N, P, K, temperature, humidity, ph, rainfall
    season: str | None = None                                    # e.g. "kharif", "rabi", "zaid"
    previous_crop: str | None = None
    irrigation: str | None = None                                # e.g. "rainfed", "canal", "tubewell"
    soil_texture: str | None = None
    farm_size_ha: float | None = None
    risk_aversion: float | None = None                           # 0 = risk-neutral, 1 = pure worst-case; None = unknown (treated as 0.5 when economics are supplied)
    notes: dict = field(default_factory=dict)


@dataclass
class Advice:
    crop: str
    rank: int
    probability: float
    in_conformal_set: bool
    knowledge_violations: int
    season_ok: bool | None
    rotation_multiplier: float
    risk_adjusted_return: float | None
    reasons: list[str]


@dataclass
class Recommendation:
    advice: list[Advice]
    abstained: bool
    abstain_reason: str | None
    conformal_set: list[str]
    missing_inputs: list[str]
    factors_used: list[str]
    caveats: list[str]


class Recommender:
    """Composition of the library's stages behind one call.

    ``predict_proba(x)`` maps a (1, n_features) array to (1, n_crops) probabilities. ``conformal_q`` is the calibrated LAC threshold: crop c is in the set when
    ``1 - p_c <= conformal_q``. ``economics`` maps a crop to an array of simulated net returns per hectare (scenarios of price, yield and cost); ``crop_seasons`` maps a crop to the set
    of seasons it can be sown in; ``crop_family`` maps a crop to a family name and ``legumes`` is the set of legume crops (for the rotation multipliers)."""

    def __init__(self, crops: Sequence[str], features: Sequence[str], predict_proba: Callable[[np.ndarray], np.ndarray], conformal_q: float | None = None,
                 knowledge: KnowledgeBase | None = None, economics: Mapping[str, np.ndarray] | None = None, crop_seasons: Mapping[str, set[str]] | None = None,
                 crop_family: Mapping[str, str] | None = None, legumes: set[str] | None = None, rotation: Mapping[str, float] | None = None, max_set_size: int = 5,
                 knowledge_mode: str = "flag", cvar_tail: float = 0.1):
        if knowledge_mode not in ("flag", "demote"):
            raise ValueError("knowledge_mode must be 'flag' or 'demote'")
        self.crops, self.features, self.predict_proba = list(crops), list(features), predict_proba
        self.q, self.kb, self.econ = conformal_q, knowledge, dict(economics) if economics else None
        self.seasons, self.family, self.legumes = dict(crop_seasons) if crop_seasons else None, dict(crop_family) if crop_family else None, set(legumes or ())
        self.rotation = {**DEFAULT_ROTATION, **(rotation or {})}
        self.max_set_size, self.knowledge_mode, self.tail = max_set_size, knowledge_mode, cvar_tail

    # ------------------------------------------------------------------------------------------------------------------------------------------ factors
    def _used_and_missing(self, fd: FieldDescription) -> tuple[list[str], list[str]]:
        have = {"soil N, P, K": all(k in fd.features for k in ("N", "P", "K")) and "N" in self.features, "soil pH": "ph" in fd.features and "ph" in self.features,
                "temperature": "temperature" in fd.features and "temperature" in self.features, "humidity": "humidity" in fd.features and "humidity" in self.features,
                "rainfall": "rainfall" in fd.features and "rainfall" in self.features,
                "season / sowing window": fd.season is not None and self.seasons is not None,
                "previous crop / rotation": fd.previous_crop is not None and self.family is not None,
                "output price / MSP": self.econ is not None, "input cost": self.econ is not None, "price and yield uncertainty (risk-adjusted return)": self.econ is not None,
                "farmer risk attitude": self.econ is not None and fd.risk_aversion is not None,
                "soil texture / organic carbon / salinity": False, "irrigation / water availability": False, "seasonal climate outlook": False, "crop duration / variety": False,
                "pest and disease pressure": False, "climate extremes": False, "market access (mandi distance)": False, "insurance / credit": False, "farm size": False,
                "household food-security preference": False}
        used = [f for f in FACTORS if have.get(f)]
        return used, [f for f in FACTORS if not have.get(f)]

    # --------------------------------------------------------------------------------------------------------------------------------------- recommend
    def recommend(self, fd: FieldDescription, top: int = 3) -> Recommendation:
        used, missing = self._used_and_missing(fd)
        caveats = ["The crop model was trained on a public table whose labels our audit (paper 2) found to behave like independent draws; no committed result shows that its advice is trustworthy on real fields.",
                   "Nothing here has been validated against farmer outcomes."]
        absent = [k for k in self.features if k not in fd.features or not np.isfinite(fd.features[k])]
        if absent:
            return Recommendation([], True, f"required inputs missing: {', '.join(absent)}", [], missing, used, caveats)
        x = np.array([[fd.features[k] for k in self.features]], float)
        p = np.asarray(self.predict_proba(x), float).reshape(-1)
        in_set = (1.0 - p) <= self.q if self.q is not None else np.ones(len(p), bool)
        if in_set.sum() == 0:
            in_set = p >= p.max()                                     # an empty set would recommend nothing; keep the single most likely crop and say so
            caveats.append("The conformal set was empty at this confidence; the most likely crop is shown alone.")
        cset = [c for c, m in zip(self.crops, in_set, strict=True) if m]
        viol = self.kb.violation_counts(x)[0] if self.kb is not None else np.zeros(len(self.crops), int)
        mult = np.ones(len(self.crops))
        season_ok: list[bool | None] = [None] * len(self.crops)
        reasons: list[list[str]] = [[] for _ in self.crops]
        for i, c in enumerate(self.crops):
            if self.seasons is not None and fd.season is not None and c in self.seasons:
                season_ok[i] = fd.season in self.seasons[c]
                if not season_ok[i]:
                    reasons[i].append(f"not sown in {fd.season} according to the supplied season table")
            if self.family is not None and fd.previous_crop is not None:
                if fd.previous_crop in self.legumes and c not in self.legumes:
                    mult[i] = self.rotation["after_legume"]
                    reasons[i].append(f"follows a legume ({fd.previous_crop}): yield multiplier {mult[i]:.2f} (heuristic)")
                elif self.family.get(c) is not None and self.family.get(c) == self.family.get(fd.previous_crop):
                    mult[i] = self.rotation["same_family"]
                    reasons[i].append(f"same family as the previous crop ({fd.previous_crop}): yield multiplier {mult[i]:.2f} (heuristic)")
            if viol[i] > 0:
                reasons[i].append(f"{int(viol[i])} input value(s) outside the agronomic envelope")
        score = np.full(len(self.crops), np.nan)
        if self.econ is not None:
            lam = 0.5 if fd.risk_aversion is None else float(np.clip(fd.risk_aversion, 0.0, 1.0))
            for i, c in enumerate(self.crops):
                if c in self.econ:
                    r = np.asarray(self.econ[c], float)
                    r = r * mult[i] if mult[i] != 1.0 else r
                    score[i] = (1 - lam) * r.mean() + lam * float(cvar(r, self.tail))
            if fd.risk_aversion is None:
                caveats.append("The farmer's risk attitude was not given; 0.5 was assumed.")
            caveats.append("The economic scenarios are those the caller supplied; this repository contains only synthetic prices and costs.")
        key = np.where(np.isfinite(score), score, -np.inf) if self.econ is not None and np.isfinite(score).any() else p * mult
        order = sorted(range(len(self.crops)), key=lambda i: (not in_set[i], self.knowledge_mode == "demote" and viol[i] > 0, season_ok[i] is False, -key[i]))
        abstained = len(cset) > self.max_set_size
        advice = [Advice(self.crops[i], rank + 1, float(p[i]), bool(in_set[i]), int(viol[i]), season_ok[i], float(mult[i]), None if not np.isfinite(score[i]) else float(score[i]), reasons[i])
                  for rank, i in enumerate(order[:top])]
        if abstained:
            caveats.append(f"The conformal set has {len(cset)} crops (more than {self.max_set_size}): the data do not narrow the choice, so no confident recommendation is made.")
        return Recommendation(advice, abstained, f"conformal set larger than {self.max_set_size}" if abstained else None, cset, missing, used, caveats)


__all__ = ["FACTORS", "DEFAULT_ROTATION", "FieldDescription", "Advice", "Recommendation", "Recommender"]
