#!/usr/bin/env python3
"""Write a rain / irrigation labelling template from a soil-moisture sensor CSV, and (after it has been filled in) the water-input log that Paper 7's twin can use.

Step 1 (candidates from the sensor):
  python scripts/make_event_log_template.py template  data/external/kolkata_unified_dataset.csv --farm Kolkata_Farm_1 --zr-mm 300 --out event_template_farm1.csv
Step 2 (a person fills the `kind` column with rain / irrigation / other / none, and `mm_applied` where the amount is known), then:
  python scripts/make_event_log_template.py log event_template_farm1.csv --farm Kolkata_Farm_1 --out irrigation_log.csv
The log has columns timestamp, mm, kind, farm_id; put its path in `input_log_csv` of configs/paper7/twin_robust.yaml. A detected rise is a candidate, not a fact: rows left empty are
never turned into inputs. `python scripts/make_event_log_template.py health <csv> --farm ...` prints the sensor-health checks.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cropdss import events  # noqa: E402


def _series(path: str, farm: str, value_col: str, time_col: str):
    df = pd.read_csv(path, parse_dates=[time_col])
    if "Farm_ID" in df.columns:
        if farm not in set(df["Farm_ID"]):
            raise SystemExit(f"farm {farm!r} not in the file; available: {sorted(set(df['Farm_ID']))}")
        df = df[df["Farm_ID"] == farm]
    df = df.sort_values(time_col).reset_index(drop=True)
    return df[value_col].to_numpy(float), df[time_col]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["template", "log", "health"])
    ap.add_argument("csv")
    ap.add_argument("--farm", default="")
    ap.add_argument("--zr-mm", type=float, default=300.0)
    ap.add_argument("--value-col", default="Volumetric_Moisture_Pct")
    ap.add_argument("--time-col", default="Timestamp")
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    if a.mode == "log":
        out = events.labelled_log(pd.read_csv(a.csv, parse_dates=["timestamp"]), farm_id=a.farm or None)
        dest = a.out or "irrigation_log.csv"
        out.to_csv(dest, index=False)
        print(f"wrote {dest}: {len(out)} labelled water inputs, {out['mm'].sum():.1f} mm in total")
        return 0
    th, ts = _series(a.csv, a.farm, a.value_col, a.time_col)
    if a.mode == "health":
        print(json.dumps(events.sensor_health(th, ts), indent=2))
        return 0
    tpl = events.label_template(events.detect_wetting_events(th, ts, zr_mm=a.zr_mm))
    dest = a.out or "event_template.csv"
    tpl.to_csv(dest, index=False)
    print(f"wrote {dest}: {len(tpl)} candidate wetting events; fill `kind` (rain / irrigation / other / none) and, where known, `mm_applied`")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
