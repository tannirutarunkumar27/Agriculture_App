"""Knowledge layer v0 (ADR-003, Paper 2): crop-requirement envelopes with PROVENANCE.

An envelope is a trapezoid per (crop, feature):  vmin <= opt_lo <= opt_hi <= vmax
  margin = 0 outside [vmin, vmax]; 1 inside [opt_lo, opt_hi]; linear ramps in between.
  hard violation  <=>  value outside [vmin, vmax].

Every envelope carries ``source``, ``source_version`` and ``licence`` so that a knowledge prior can
be audited, cited and *controlled for* (shuffled / perturbed copies are flagged in ``source``).

Three uses, all input-dependent (unlike the old constant knowledge-matrix bias):
  1. margin features   (n, crops, features) appended to the model input
  2. hard feasibility mask on class probabilities / recommended sets
  3. rule trace + violation-rate metric for explanations and evaluation
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, replace
from typing import Iterable, Mapping, Sequence

import numpy as np


@dataclass(frozen=True)
class Envelope:
    crop: str
    feature: str
    vmin: float
    opt_lo: float
    opt_hi: float
    vmax: float
    source: str
    source_version: str = ""
    licence: str = ""

    def __post_init__(self):
        if not (self.vmin <= self.opt_lo <= self.opt_hi <= self.vmax):
            raise ValueError(f"{self.crop}/{self.feature}: need vmin <= opt_lo <= opt_hi <= vmax, got "
                             f"{(self.vmin, self.opt_lo, self.opt_hi, self.vmax)}")
        if not self.source:
            raise ValueError(f"{self.crop}/{self.feature}: provenance 'source' is mandatory")


def trapezoid(v: np.ndarray, vmin: float, opt_lo: float, opt_hi: float, vmax: float) -> np.ndarray:
    """Vectorised margin in [0, 1]; zero-width ramps count as 1 inside the closed interval."""
    v = np.asarray(v, dtype=float)
    out = np.zeros_like(v)
    inside = (v >= vmin) & (v <= vmax)
    out[inside & (v >= opt_lo) & (v <= opt_hi)] = 1.0
    if opt_lo > vmin:
        m = inside & (v >= vmin) & (v < opt_lo)
        out[m] = (v[m] - vmin) / (opt_lo - vmin)
    else:
        out[inside & (v < opt_lo)] = 1.0
    if vmax > opt_hi:
        m = inside & (v > opt_hi) & (v <= vmax)
        out[m] = (vmax - v[m]) / (vmax - opt_hi)
    else:
        out[inside & (v > opt_hi)] = 1.0
    return out


class KnowledgeBase:
    """Envelopes indexed by (crop, feature) over a fixed crop list and feature list."""

    def __init__(self, envelopes: Iterable[Envelope], crops: Sequence[str], features: Sequence[str]):
        self.crops, self.features = list(crops), list(features)
        self.env: dict[tuple[str, str], Envelope] = {(e.crop, e.feature): e for e in envelopes}
        unknown = {k for k in self.env if k[0] not in self.crops or k[1] not in self.features}
        if unknown:
            raise ValueError(f"envelopes outside crop/feature lists: {sorted(unknown)[:3]}")

    # ---------------------------------------------------------------- coverage
    def has(self, crop: str, feature: str) -> bool:
        return (crop, feature) in self.env

    def covered_crops(self) -> list[str]:
        return [c for c in self.crops if any(self.has(c, f) for f in self.features)]

    def covered_cells(self) -> int:
        return len(self.env)

    # ---------------------------------------------------------------- computations
    def margin_tensor(self, X: np.ndarray) -> np.ndarray:
        """(n, n_crops, n_features); NaN where the KB has no envelope for that (crop, feature)."""
        X = np.asarray(X, dtype=float)
        out = np.full((X.shape[0], len(self.crops), len(self.features)), np.nan)
        for ci, c in enumerate(self.crops):
            for fi, f in enumerate(self.features):
                e = self.env.get((c, f))
                if e is not None:
                    out[:, ci, fi] = trapezoid(X[:, fi], e.vmin, e.opt_lo, e.opt_hi, e.vmax)
        return out

    def margin_features(self, X: np.ndarray, fill: float = 1.0) -> np.ndarray:
        """Flattened (n, crops*features) margins; missing cells -> ``fill`` (neutral = fully feasible)."""
        t = self.margin_tensor(X)
        return np.nan_to_num(t, nan=fill).reshape(len(t), -1)

    def covered_cell_index(self) -> list[tuple[int, int]]:
        """(crop_idx, feature_idx) of every cell that has an envelope, in crop-major order."""
        return [(ci, fi) for ci, c in enumerate(self.crops) for fi, f in enumerate(self.features) if (c, f) in self.env]

    def margin_features_covered(self, X: np.ndarray) -> np.ndarray:
        """(n, covered_cells): margins only for cells that have a rule (no constant filler columns)."""
        t = self.margin_tensor(X)
        cells = self.covered_cell_index()
        if not cells:
            return np.zeros((len(t), 0))
        return np.stack([t[:, ci, fi] for ci, fi in cells], axis=1)

    def _bounds(self) -> tuple[np.ndarray, np.ndarray]:
        """(n_crops, n_features) hard bounds; NaN where there is no rule."""
        lo = np.full((len(self.crops), len(self.features)), np.nan)
        hi = lo.copy()
        for ci, c in enumerate(self.crops):
            for fi, f in enumerate(self.features):
                e = self.env.get((c, f))
                if e is not None:
                    lo[ci, fi], hi[ci, fi] = e.vmin, e.vmax
        return lo, hi

    def violation_counts(self, X: np.ndarray) -> np.ndarray:
        """(n, n_crops): number of features strictly outside the closed hard range [vmin, vmax].
        A value exactly ON a bound is inside (its margin is 0 but it is not a violation);
        cells without a rule never count."""
        X = np.asarray(X, dtype=float)
        lo, hi = self._bounds()
        outside = (X[:, None, :] < lo[None]) | (X[:, None, :] > hi[None])     # NaN bounds -> False
        return outside.sum(axis=2).astype(int)

    def feasible_mask(self, X: np.ndarray, max_violations: int = 0) -> np.ndarray:
        return self.violation_counts(X) <= max_violations

    def apply_mask(self, probs: np.ndarray, X: np.ndarray, max_violations: int = 0) -> tuple[np.ndarray, int]:
        """Zero infeasible classes and renormalise. Rows with every class infeasible keep their original
        probabilities (fail-open); the count of such rows is returned."""
        p = np.asarray(probs, dtype=float)
        mask = self.feasible_mask(X, max_violations)
        masked = np.where(mask, p, 0.0)
        s = masked.sum(axis=1, keepdims=True)
        all_masked = (s[:, 0] == 0)
        out = np.where(all_masked[:, None], p, masked / np.where(s == 0, 1.0, s))
        return out, int(all_masked.sum())

    def violation_rate(self, X: np.ndarray, crop_idx: np.ndarray, max_violations: int = 0) -> float:
        """Share of recommendations whose crop has more than ``max_violations`` hard violations."""
        v = self.violation_counts(X)
        return float((v[np.arange(len(crop_idx)), crop_idx] > max_violations).mean())

    def rule_trace(self, x: Sequence[float], crop: str) -> list[dict]:
        """Computed (never typed) explanation rows for one input and one crop."""
        out = []
        for fi, f in enumerate(self.features):
            e = self.env.get((crop, f))
            if e is None:
                out.append({"feature": f, "status": "no_rule", "value": float(x[fi])})
                continue
            m = float(trapezoid(np.array([x[fi]]), e.vmin, e.opt_lo, e.opt_hi, e.vmax)[0])
            out.append({"feature": f, "value": float(x[fi]), "margin": m,
                        "status": ("fail" if not (e.vmin <= x[fi] <= e.vmax)
                                   else "pass" if m == 1.0 else "marginal"),
                        "range": [e.vmin, e.vmax], "optimum": [e.opt_lo, e.opt_hi],
                        "source": e.source, "source_version": e.source_version, "licence": e.licence})
        return out

    # ---------------------------------------------------------------- controls
    def shuffled(self, seed: int = 0) -> "KnowledgeBase":
        """Control: the same envelopes assigned to the WRONG crops (derangement over covered crops)."""
        crops = self.covered_crops()
        if len(crops) < 2:
            raise ValueError("need at least 2 covered crops to shuffle")
        rng = np.random.default_rng(seed)
        while True:
            perm = rng.permutation(len(crops))
            if not (perm == np.arange(len(crops))).any():
                break
        remap = {crops[i]: crops[perm[i]] for i in range(len(crops))}
        new = [replace(e, crop=remap[e.crop], source=f"SHUFFLED_CONTROL({e.crop}->{remap[e.crop]}) | {e.source}")
               for e in self.env.values() if e.crop in remap]
        return KnowledgeBase(new, self.crops, self.features)

    def perturbed(self, rel_width_noise: float, seed: int = 0) -> "KnowledgeBase":
        """Control/sensitivity: scale each envelope's width by U(1-r, 1+r) about its centre."""
        rng = np.random.default_rng(seed)
        new = []
        for e in self.env.values():
            c = (e.vmin + e.vmax) / 2
            k = rng.uniform(1 - rel_width_noise, 1 + rel_width_noise)
            lo, hi = c + (e.vmin - c) * k, c + (e.vmax - c) * k
            ol, oh = min(max(e.opt_lo, lo), hi), max(min(e.opt_hi, hi), lo)
            ol, oh = min(ol, oh), max(ol, oh)
            new.append(replace(e, vmin=lo, vmax=hi, opt_lo=ol, opt_hi=oh,
                               source=f"PERTURBED_CONTROL(r={rel_width_noise}) | {e.source}"))
        return KnowledgeBase(new, self.crops, self.features)

    def range_matched(self, lo: np.ndarray, hi: np.ndarray, seed: int = 0) -> "KnowledgeBase":
        """Control: every (crop, feature) envelope keeps its exact SHAPE (hard and optimal widths) but its centre is redrawn uniformly so the
        envelope lies inside the feature range [lo, hi] (per-feature arrays, e.g. the training data's min/max). It looks like a plausible box for that
        feature but carries no information about the crop; unlike ``shuffled`` it cannot be 'wrong in a familiar way' (a real other crop's range)."""
        rng = np.random.default_rng(seed)
        new = []
        for e in self.env.values():
            fi = self.features.index(e.feature)
            half = (e.vmax - e.vmin) / 2
            span = hi[fi] - lo[fi]
            a, b = lo[fi] + min(half, span / 2), hi[fi] - min(half, span / 2)
            c_new = rng.uniform(min(a, b), max(a, b)) if span > 0 else (e.vmin + e.vmax) / 2         # min/max: a and b can swap by one ulp when the envelope is as wide as the range
            d = c_new - (e.vmin + e.vmax) / 2
            new.append(replace(e, vmin=e.vmin + d, opt_lo=e.opt_lo + d, opt_hi=e.opt_hi + d, vmax=e.vmax + d,
                               source=f"RANGE_MATCHED_CONTROL | {e.source}"))
        return KnowledgeBase(new, self.crops, self.features)

    def jittered(self, rel_shift: float, seed: int = 0) -> "KnowledgeBase":
        """Dose-response control: shift each envelope by N(0, rel_shift * hard width), widths unchanged. rel_shift = 0 is the original knowledge;
        large values approach a range-matched control. Used to ask how wrong knowledge may be before the benefit disappears."""
        rng = np.random.default_rng(seed)
        new = []
        for e in self.env.values():
            d = rng.normal(0.0, rel_shift * max(e.vmax - e.vmin, 1e-12))
            new.append(replace(e, vmin=e.vmin + d, opt_lo=e.opt_lo + d, opt_hi=e.opt_hi + d, vmax=e.vmax + d,
                               source=f"JITTERED_CONTROL(sd={rel_shift}) | {e.source}"))
        return KnowledgeBase(new, self.crops, self.features)

    # ---------------------------------------------------------------- constructors / IO
    @classmethod
    def from_training_data(cls, X: np.ndarray, y: np.ndarray, crops: Sequence[str], features: Sequence[str],
                           lo_q: float = 0.01, hi_q: float = 0.99, opt_lo_q: float = 0.25, opt_hi_q: float = 0.75,
                           source: str = "data-derived percentiles") -> "KnowledgeBase":
        """Envelopes estimated from labelled data. NOT independent knowledge — it is a function of the
        training labels; with ``X`` containing test rows it is a leaky oracle ceiling."""
        X = np.asarray(X, dtype=float)
        y = np.asarray(y)
        envs = []
        for ci, c in enumerate(crops):
            rows = X[y == ci]
            if len(rows) == 0:
                continue
            for fi, f in enumerate(features):
                q = np.quantile(rows[:, fi], [lo_q, opt_lo_q, opt_hi_q, hi_q])
                envs.append(Envelope(c, f, float(q[0]), float(q[1]), float(q[2]), float(q[3]),
                                     source=f"{source} (q{lo_q}-q{hi_q}, n={len(rows)})"))
        return cls(envs, crops, features)

    @classmethod
    def from_advisory_rules(cls, yaml_path, crop_map: Mapping[str, str], crops: Sequence[str],
                            features: Sequence[str] = ("temperature", "humidity", "ph"),
                            source_version: str = "AgriField-Manipur v2025.1 rules/advisory_rules.yaml",
                            licence: str = "CC-BY-4.0 (dataset licence)") -> "KnowledgeBase":
        """Envelopes from the AgriField authors' rule table. The table gives only [min, max], no optimum,
        so the optimum band is set to the whole range (box) and that is stated in ``source``.
        Agronomic sourcing of the numbers is UNVERIFIED (the dataset README cites IMD, NASA POWER,
        ICAR-NEH/CAU Imphal reports and FAO databases without per-crop references)."""
        import yaml

        with open(yaml_path) as fh:
            rules = yaml.safe_load(fh)
        keymap = {"temperature": "temp_range", "humidity": "humidity_range", "ph": "pH_range"}
        envs = []
        for crop in crops:
            name = crop_map.get(crop)
            if name is None or name not in rules:
                continue
            for f in features:
                lo, hi = rules[name][keymap[f]]
                envs.append(Envelope(crop, f, float(lo), float(lo), float(hi), float(hi),
                                     source=f"dataset rule table, no optimum given (box); crop '{name}'",
                                     source_version=source_version, licence=licence))
        return cls(envs, crops, features)

    def to_csv(self, path) -> None:
        cols = ["crop", "feature", "vmin", "opt_lo", "opt_hi", "vmax", "source", "source_version", "licence"]
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for e in sorted(self.env.values(), key=lambda e: (e.crop, e.feature)):
                w.writerow([getattr(e, c) for c in cols])

    @classmethod
    def from_csv(cls, path, crops: Sequence[str], features: Sequence[str]) -> "KnowledgeBase":
        with open(path, newline="") as fh:
            envs = [Envelope(r["crop"], r["feature"], float(r["vmin"]), float(r["opt_lo"]), float(r["opt_hi"]),
                             float(r["vmax"]), r["source"], r.get("source_version", ""), r.get("licence", ""))
                    for r in csv.DictReader(fh)]
        return cls(envs, crops, features)
