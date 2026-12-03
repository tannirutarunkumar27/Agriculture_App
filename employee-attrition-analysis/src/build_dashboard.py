"""
build_dashboard.py
------------------
Builds the self-contained interactive dashboard.

Reads dashboard/index.template.html and injects the two exported data files
(dashboard_data.json + employees.json) directly into the page, so the result
(dashboard/index.html) is a single file that opens in any browser with no
server and no external data files.

Run after train_models.py:
    python src/build_dashboard.py
"""

from __future__ import annotations

import os

from data_preprocessing import PROJECT_ROOT

DASH_DIR = os.path.join(PROJECT_ROOT, "dashboard")
TEMPLATE = os.path.join(DASH_DIR, "index.template.html")
DASH_JSON = os.path.join(DASH_DIR, "dashboard_data.json")
EMP_JSON = os.path.join(DASH_DIR, "employees.json")
OUTPUT = os.path.join(DASH_DIR, "index.html")


def read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def main():
    for p in (TEMPLATE, DASH_JSON, EMP_JSON):
        if not os.path.exists(p):
            raise FileNotFoundError(
                f"Missing {os.path.relpath(p, PROJECT_ROOT)}. "
                "Run `python src/train_models.py` first."
            )

    html = read(TEMPLATE)
    # '</' inside embedded JSON is escaped so it can't close the <script> tag early.
    dash = read(DASH_JSON).replace("</", "<\\/")
    emp = read(EMP_JSON).replace("</", "<\\/")

    html = html.replace("__DASHBOARD_JSON__", dash)
    html = html.replace("__EMPLOYEES_JSON__", emp)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html)

    kb = os.path.getsize(OUTPUT) / 1024
    print(f"Built {os.path.relpath(OUTPUT, PROJECT_ROOT)} ({kb:.0f} KB, self-contained)")


if __name__ == "__main__":
    main()
