"""Seeding and reproducible run records (ADR-004).

Seeding is an explicit call, never an import side effect (cf. docs/03_code_review.md #10).
"""

from __future__ import annotations

import hashlib
import json
import random
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Mapping

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    try:  # torch is optional
        import torch

        torch.manual_seed(seed)
    except ImportError:
        pass


def data_hash(paths: Iterable[str | Path]) -> str:
    """sha256 over the bytes of the given files (order-independent by sorted path)."""
    h = hashlib.sha256()
    for p in sorted(map(str, paths)):
        h.update(p.encode())
        h.update(Path(p).read_bytes())
    return h.hexdigest()


def git_state(cwd: Path = REPO_ROOT) -> dict:
    """HEAD sha and whether CODE is dirty. Files under ``results/`` are excluded: run records written by earlier runs must not make the
    next run look dirty (found when a sequential rerun flagged its own predecessor's output as uncommitted changes)."""
    def run(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()

    try:
        return {"git_sha": run("rev-parse", "HEAD"), "git_dirty": bool(run("status", "--porcelain", "--", ".", ":(exclude)results"))}
    except Exception:  # not a git checkout
        return {"git_sha": None, "git_dirty": None}


def make_run_id(experiment: str, seed: int, config: Mapping, dhash: str) -> str:
    cfg = hashlib.sha256(json.dumps(config, sort_keys=True, default=str).encode()).hexdigest()[:8]
    return f"{experiment}_s{seed}_{cfg}_{dhash[:8]}"


def write_run(
    out_root: str | Path,
    experiment: str,
    config: Mapping,
    seed: int,
    metrics: Mapping,
    data_paths: Iterable[str | Path],
) -> Path:
    """Write ``<out_root>/<run_id>/metrics.json`` with full provenance; returns the file path."""
    dhash = data_hash(data_paths)
    run_id = make_run_id(experiment, seed, config, dhash)
    out_dir = Path(out_root) / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "run_id": run_id,
        "experiment": experiment,
        "seed": seed,
        "config": dict(config),
        "data_hash": dhash,
        **git_state(),
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "metrics": metrics,
    }
    path = out_dir / "metrics.json"
    path.write_text(json.dumps(record, indent=2, default=_json_default))
    return path


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"not JSON serialisable: {type(o)}")
