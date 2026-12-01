"""Deep-compare two metrics.json files (or a working-tree file against git HEAD) ignoring volatile keys.

    python -m cropdss.compare_results results/<run>/metrics.json            # vs HEAD
    python -m cropdss.compare_results new.json old.json                      # two files

Exit code 0 = identical up to ``rel_tol``; 1 = differences (listed). Used to prove that refactors do not change
committed results (ADR-004). Ignored keys: timestamps, git fields, wall-clock timings.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

IGNORED = {"created_utc", "git_sha", "git_dirty", "fit_seconds_total"}


def diff(a, b, path: str = "", rel_tol: float = 1e-9, ignore=IGNORED) -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k in ignore:
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: present in only one file")
            else:
                out += diff(a[k], b[k], f"{path}/{k}", rel_tol, ignore)
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} vs {len(b)}"]
        return [d for i, (x, y) in enumerate(zip(a, b, strict=True)) for d in diff(x, y, f"{path}[{i}]", rel_tol, ignore)]
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None or isinstance(a, (str, bool)) or isinstance(b, (str, bool)):
            return [] if a == b else [f"{path}: {a!r} vs {b!r}"]
        if math.isnan(a) and math.isnan(b):
            return []
        return [] if math.isclose(a, b, rel_tol=rel_tol, abs_tol=1e-12) else [f"{path}: {a} vs {b}"]
    return [] if a == b else [f"{path}: {a!r} vs {b!r}"]


def _load_head(path: Path) -> dict:
    out = subprocess.run(["git", "show", f"HEAD:{path.as_posix()}"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if not args or len(args) > 2:
        print(__doc__)
        return 2
    new = json.loads(Path(args[0]).read_text())
    old = json.loads(Path(args[1]).read_text()) if len(args) == 2 else _load_head(Path(args[0]))
    d = diff(new, old)
    for line in d[:50]:
        print(line)
    print(f"{len(d)} difference(s)")
    return 1 if d else 0


if __name__ == "__main__":
    raise SystemExit(main())
