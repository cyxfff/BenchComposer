#!/usr/bin/env python3

import argparse
import csv
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fit.reporting.report_builder import write_fit_report


def parse_args():
    parser = argparse.ArgumentParser(description="Generate a markdown report for fit results.")
    parser.add_argument("--best-json", required=True, help="Path to solver best-result JSON.")
    parser.add_argument("--output", required=True, help="Path to markdown report output.")
    parser.add_argument("--title", default="Fit Report", help="Report title.")
    parser.add_argument("--validation-csv", default=None, help="Optional validation CSV to merge into the report.")
    return parser.parse_args()


def load_best_record(path):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if "best_result" in payload:
        return payload["best_result"], payload.get("config", {})
    results = payload.get("results", [])
    if results:
        return results[0], payload.get("config", {})
    raise ValueError(f"no fit result found in {path}")


def load_validation_row(path):
    if not path:
        return None
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return None
    row = rows[-1]
    parsed = {}
    for key, value in row.items():
        if value in (None, ""):
            continue
        try:
            parsed[key] = float(value)
        except ValueError:
            parsed[key] = value
    return parsed


def main():
    args = parse_args()
    best_record, solver_config = load_best_record(args.best_json)
    validation_row = load_validation_row(args.validation_csv) or best_record.get("validation")
    write_fit_report(
        path=args.output,
        best_record=best_record,
        solver_config=solver_config,
        report_title=args.title,
        validation_row=validation_row,
    )
    print(f"fit report written to {args.output}")


if __name__ == "__main__":
    main()
