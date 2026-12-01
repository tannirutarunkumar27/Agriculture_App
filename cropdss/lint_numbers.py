"""Numeric-literal lint for plotting/report code (ADR-004, docs/07_testing_strategy.md §4.10).

Why: the original paper figures were drawn from typed-in arrays such as
``accs = [97.88, 99.39, 99.70, ...]``. Most matched saved results, but nothing tied a figure to
its source file, so figures could drift or mix different runs unnoticed.

Rules (AST based):
  R1  a list/tuple/set literal with >= 3 numeric constants is data -> violation
  R2  a numeric constant outside layout context is a violation. Allowed: the values in
      ``ALLOWED_VALUES`` and any constant passed as a keyword argument named in ``LAYOUT_KW``.

Usage:  python -m cropdss.lint_numbers path/to/plot_or_report.py [more ...]
Exit code 1 if any violation is found.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ALLOWED_VALUES = {0, 1, -1, 2, 0.5}
LAYOUT_KW = {
    "figsize", "dpi", "fontsize", "linewidth", "lw", "alpha", "markersize", "ms", "s", "width",
    "height", "pad", "rotation", "ncol", "nrows", "ncols", "bins", "zorder", "capsize", "elinewidth",
    "labelpad", "size", "wspace", "hspace", "left", "right", "top", "bottom", "rect", "bbox_to_anchor",
    "fraction", "shrink", "aspect", "tight_layout", "edgecolor", "linestyle", "loc", "pad_inches",
}


def _is_num(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return True
    return (isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd))
            and isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, (int, float)))


def _value(node: ast.AST):
    if isinstance(node, ast.UnaryOp):
        v = node.operand.value
        return -v if isinstance(node.op, ast.USub) else v
    return node.value


def find_violations(source: str, filename: str = "<src>") -> list[tuple[int, str]]:
    tree = ast.parse(source, filename)
    allowed_ids: set[int] = set()

    # constants that are layout keyword arguments (including inside a tuple, e.g. figsize=(9, 5))
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg in LAYOUT_KW:
            for sub in ast.walk(node.value):
                allowed_ids.add(id(sub))

    out: list[tuple[int, str]] = []
    in_array: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            nums = [e for e in node.elts if _is_num(e)]
            if len(nums) >= 3 and id(node) not in allowed_ids:
                out.append((node.lineno, f"R1 numeric data array: {[_value(e) for e in nums][:6]}"))
                in_array.update(id(e) for e in nums)

    for node in ast.walk(tree):
        if _is_num(node) and id(node) not in allowed_ids and id(node) not in in_array:
            if isinstance(node, ast.UnaryOp):
                continue  # judged via its Constant child below
            if node.value not in ALLOWED_VALUES:
                out.append((node.lineno, f"R2 numeric literal {node.value!r}"))
    return sorted(set(out))


def lint_file(path: str | Path) -> list[tuple[int, str]]:
    p = Path(path)
    return find_violations(p.read_text(encoding="utf-8"), str(p))


def main(argv: list[str] | None = None) -> int:
    paths = (argv if argv is not None else sys.argv[1:])
    bad = 0
    for path in paths:
        for lineno, msg in lint_file(path):
            print(f"{path}:{lineno}: {msg}")
            bad += 1
    if bad:
        print(f"{bad} numeric-literal violation(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
