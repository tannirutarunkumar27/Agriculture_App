"""Knowledge-only crop suitability for the farmer app: honest, explainable, no learned model and no prices.

Why this exists instead of the classifier: our own audit (paper 2) found that the public Kaggle crop labels behave like independent draws, so a classifier's "best crop" cannot
be presented as trustworthy; prices in this repository are synthetic; the soil-moisture twin lost to persistence. What can be defended is the agronomic-envelope check: for each
crop, is each supplied field condition inside the crop's published tolerance range (EcoCrop-style trapezoid, see ``knowledge.trapezoid``)?

Design rules (each is tested in ``tests/test_advisor.py``):
  * a feature the farmer did not give is never penalised and is reported as not used;
  * a feature may be given as an INTERVAL (a picture button such as "warm" means 20-27 degC): a crop is "good" only if it suits the whole interval, "unfit" only if the whole
    interval is outside its tolerance range, and "marginal" otherwise;
  * fewer than ``min_features`` informative inputs -> the advisor abstains instead of listing crops;
  * on irrigated land a rainfall SHORTFALL is not a problem (an excess still is);
  * season and rotation come from caller-supplied tables (assumption tables, not sourced values) and can only lower a tier to "marginal" (season) or add a note (rotation);
  * results carry stable reason CODES and numbers, never prose, so the interface can translate them; ``validated`` is always False.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Mapping, Sequence

import numpy as np

from .knowledge import KnowledgeBase, trapezoid
from .recommend import FACTORS

ENGINE_VERSION = "advisor-0.3"
TIERS = ("good", "marginal", "unfit")
GOOD_MARGIN = 0.5            # a trapezoid margin of at least 0.5 (mid-ramp or better) counts as "suits"
# Categorical soil conditions the farmer can describe without a lab (EcoCrop-style): the classes in each, ordered.
SOIL_CLASSES: dict[str, tuple[str, ...]] = {"texture": ("light", "medium", "heavy"), "drainage": ("poor", "good", "excessive"), "salinity": ("low", "medium", "high")}
SOIL_MARGIN = {"optimal": 1.0, "tolerated": 0.25, "outside": 0.0}     # score contribution of a categorical match (the numeric trapezoid margins live in 0..1 too)
# Soil-test fertility classes for available N, P, K in kg/ha (the Soil Health Card convention). The cut points are the commonly quoted Indian soil-test ratings (alkaline-permanganate
# N, Olsen P, ammonium-acetate K) and are an UNVERIFIED PLACEHOLDER: a state may use different ones. They describe the SOIL, not a crop: no crop-specific nutrient tolerance range is
# available to us, so nutrients never change a crop's tier and are reported as status only.
NUTRIENT_LIMITS: dict[str, tuple[float, float]] = {"n": (280.0, 560.0), "p": (10.0, 25.0), "k": (108.0, 280.0)}
NUTRIENT_MAX = {"n": 2000.0, "p": 500.0, "k": 3000.0}      # plausibility only (unit or typing errors)


def nutrient_class(name: str, value: float) -> str:
    lo, hi = NUTRIENT_LIMITS[name]
    return "low" if value < lo else ("medium" if value <= hi else "high")


SoilRules = Mapping[str, Mapping[str, tuple[Sequence[str], Sequence[str]]]]    # crop -> feature -> (optimal classes, tolerated classes)


def factor_id(name: str) -> str:
    """Stable ASCII id for a ``recommend.FACTORS`` name, e.g. 'soil pH' -> 'soil_ph'."""
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


FACTOR_IDS: dict[str, str] = {factor_id(k): k for k in FACTORS}
# Factors the engine can use when the farmer supplies the matching input (everything else is always reported as not used).
_FEATURE_FACTOR = {"temperature": "temperature", "ph": "soil pH", "rainfall": "rainfall"}


@dataclass
class Reason:
    code: str                                        # e.g. "ph_low", "temperature_high", "season_off", "rainfall_low_irrigated_ok", "after_legume", "same_family"
    feature: str | None = None
    given: tuple[float, float] | None = None         # the farmer's value or interval
    optimum: tuple[float, float] | None = None       # the crop's optimal range
    tolerance: tuple[float, float] | None = None     # the crop's absolute range (outside = cannot grow)
    value: str | None = None                         # a categorical answer ("light", "poor", "high") for the soil features
    classes: tuple[str, ...] | None = None           # the crop's best classes for that feature


@dataclass
class CropAdvice:
    crop: str
    tier: str                                        # one of TIERS
    score: float | None                              # worst margin over supplied features (0..1); None when no supplied feature has a rule for this crop
    reasons: list[Reason] = field(default_factory=list)   # why the tier is not "good"
    notes: list[Reason] = field(default_factory=list)     # informative only (rotation, irrigated rainfall)


@dataclass
class AdvisorResult:
    advice: list[CropAdvice]
    abstained: bool
    abstain_reason: str | None
    factors_used: list[str]
    factors_missing: list[str]
    notices: list[str]
    validated: bool = False
    engine_version: str = ENGINE_VERSION
    nutrients: dict[str, dict] = field(default_factory=dict)       # {"n": {"value": 310.0, "class": "medium"}, ...}; status only, never used for a crop's tier


def _as_interval(v) -> tuple[float, float]:
    if isinstance(v, (int, float, np.floating, np.integer)):
        return float(v), float(v)
    lo, hi = float(v[0]), float(v[1])
    if lo > hi:
        raise ValueError("interval lower bound above upper bound")
    return lo, hi


def _interval_margins(lo: float, hi: float, vmin: float, opt_lo: float, opt_hi: float, vmax: float) -> tuple[float, float]:
    """(worst, best) trapezoid margin over [lo, hi]. The trapezoid is unimodal, so the worst is at an endpoint and the best is at an endpoint or inside the optimum."""
    ends = trapezoid(np.array([lo, hi]), vmin, opt_lo, opt_hi, vmax)
    worst, best = float(ends.min()), float(ends.max())
    if lo <= opt_hi and hi >= opt_lo:                # the interval overlaps the optimal plateau
        best = 1.0
    return worst, best


class Advisor:
    """``kb`` holds envelopes for the features it can judge (here: temperature, ph, rainfall = annual mm). ``crop_seasons`` maps a crop to the seasons it is normally sown in
    (absent crop = no season rule); ``crop_family`` and ``legumes`` drive the rotation notes."""

    def __init__(self, kb: KnowledgeBase, crop_seasons: Mapping[str, Sequence[str]] | None = None, crop_family: Mapping[str, str] | None = None,
                 legumes: Sequence[str] = (), min_features: int = 2, many_fit: int = 10, soil_rules: SoilRules | None = None):
        self.kb = kb
        self.soil_rules = {c: {f: (tuple(o), tuple(t)) for f, (o, t) in fr.items()} for c, fr in (soil_rules or {}).items()}
        for c, fr in self.soil_rules.items():
            for f, (o, t) in fr.items():
                if f not in SOIL_CLASSES or not set(o) | set(t) <= set(SOIL_CLASSES[f]) or not set(o) <= set(t):
                    raise ValueError(f"bad soil rule for {c}/{f}: optimal classes must be a subset of the tolerated classes, both within {SOIL_CLASSES.get(f)}")
        self.seasons = {c: set(s) for c, s in (crop_seasons or {}).items()}
        self.family, self.legumes = dict(crop_family or {}), set(legumes)
        self.min_features, self.many_fit = min_features, many_fit

    def advise(self, numeric: Mapping[str, object], season: str | None = None, irrigation: str | None = None, previous_crop: str | None = None,
               soil: Mapping[str, str | None] | None = None, nutrients: Mapping[str, float | None] | None = None) -> AdvisorResult:
        if irrigation not in (None, "irrigated", "rainfed"):
            raise ValueError("irrigation must be 'irrigated', 'rainfed' or None")
        nut = {}
        for k, v in (nutrients or {}).items():
            if v is None:
                continue
            if k not in NUTRIENT_LIMITS:
                raise ValueError(f"nutrients must be among {list(NUTRIENT_LIMITS)}, got {k!r}")
            if not isinstance(v, (int, float, np.floating, np.integer)) or not np.isfinite(v) or v < 0 or v > NUTRIENT_MAX[k]:
                raise ValueError(f"nutrient {k!r} must be a number in 0..{NUTRIENT_MAX[k]:g} kg/ha, got {v!r}")
            nut[k] = {"value": float(v), "class": nutrient_class(k, float(v))}
        soil_given = {f: v for f, v in (soil or {}).items() if v is not None}
        for f, v in soil_given.items():
            if f not in SOIL_CLASSES or v not in SOIL_CLASSES[f]:
                raise ValueError(f"soil {f!r} must be one of {SOIL_CLASSES.get(f)}, got {v!r}")
        if soil_given and not self.soil_rules:
            soil_given = {}                                     # no soil table is loaded: the answers cannot be used, so they are neither used nor counted
        given = {f: _as_interval(v) for f, v in numeric.items() if v is not None and f in self.kb.features}
        unknown = [f for f, v in numeric.items() if v is not None and f not in self.kb.features]
        if unknown:
            raise ValueError(f"unsupported inputs: {unknown}")
        used_names = {_FEATURE_FACTOR[f] for f in given}
        if season is not None and self.seasons:
            used_names.add("season / sowing window")
        if previous_crop is not None and self.family:
            used_names.add("previous crop / rotation")
        if irrigation is not None:
            used_names.add("irrigation / water availability")
        if soil_given:
            used_names.add("soil texture / organic carbon / salinity")
        if len(nut) == len(NUTRIENT_LIMITS):
            used_names.add("soil N, P, K")                    # reported as status; only counted as considered when all three are given
        used = [factor_id(k) for k in FACTORS if k in used_names]
        missing = [factor_id(k) for k in FACTORS if k not in used_names]
        if len(given) + len(soil_given) < self.min_features:
            return AdvisorResult([], True, "insufficient_info", used, missing, ["not_validated"], nutrients=nut)
        advice = [self._one(c, given, season, irrigation, previous_crop, soil_given) for c in self.kb.crops]
        order = {t: i for i, t in enumerate(TIERS)}
        advice.sort(key=lambda a: (order[a.tier], -(a.score if a.score is not None else -1.0), a.crop))
        notices = ["not_validated"]
        if sum(a.tier == "good" for a in advice) > self.many_fit:
            notices.append("many_fit")
        if not any(a.tier == "good" for a in advice):
            notices.append("none_fit")
        return AdvisorResult(advice, False, None, used, missing, notices, nutrients=nut)

    def _one(self, crop: str, given: Mapping[str, tuple[float, float]], season, irrigation, previous_crop, soil_given: Mapping[str, str] = {}) -> CropAdvice:  # noqa: B006
        reasons: list[Reason] = []
        notes: list[Reason] = []
        worsts: list[float] = []
        unfit = False
        for feat, (lo, hi) in given.items():
            e = self.kb.env.get((crop, feat))
            if e is None:
                continue
            worst, best = _interval_margins(lo, hi, e.vmin, e.opt_lo, e.opt_hi, e.vmax)
            r = Reason("", feat, (lo, hi), (e.opt_lo, e.opt_hi), (e.vmin, e.vmax))
            below = (lo + hi) / 2 < e.opt_lo
            if feat == "rainfall" and irrigation == "irrigated" and below:
                # shortfall is covered by irrigation; the crop still must not be given more rain than it tolerates, which the high side above handles
                if worst < GOOD_MARGIN:
                    notes.append(Reason("rainfall_low_irrigated_ok", feat, (lo, hi), (e.opt_lo, e.opt_hi), (e.vmin, e.vmax)))
                continue
            worsts.append(worst)
            if best <= 0.0:                                   # the whole interval is outside the tolerance range
                r.code = f"{feat}_{'low' if below else 'high'}"
                reasons.append(r)
                unfit = True
            elif worst < GOOD_MARGIN:
                r.code = f"{feat}_{'low' if below else 'high'}"
                reasons.append(r)
        for feat, val in soil_given.items():
            rule = self.soil_rules.get(crop, {}).get(feat)
            if rule is None:
                continue                                      # no published class for this crop and feature: not judged, never penalised
            opt, tol = rule
            if val in opt:
                worsts.append(SOIL_MARGIN["optimal"])
            elif val in tol:
                worsts.append(SOIL_MARGIN["tolerated"])
                reasons.append(Reason(f"{feat}_marginal", feat, value=val, classes=tuple(opt)))
            else:
                worsts.append(SOIL_MARGIN["outside"])
                reasons.append(Reason(f"{feat}_off", feat, value=val, classes=tuple(opt)))
                unfit = True
        tier = "unfit" if unfit else ("marginal" if reasons else "good")
        if season is not None and crop in self.seasons and season not in self.seasons[crop]:
            reasons.append(Reason("season_off"))
            if tier == "good":
                tier = "marginal"
        if previous_crop is not None and self.family:
            if previous_crop in self.legumes and crop not in self.legumes:
                notes.append(Reason("after_legume"))
            elif self.family.get(crop) is not None and self.family.get(crop) == self.family.get(previous_crop):
                notes.append(Reason("same_family"))
        return CropAdvice(crop, tier, min(worsts) if worsts else None, reasons, notes)


__all__ = ["ENGINE_VERSION", "TIERS", "SOIL_CLASSES", "FACTOR_IDS", "factor_id", "NUTRIENT_LIMITS", "nutrient_class", "Reason", "CropAdvice", "AdvisorResult", "Advisor"]
