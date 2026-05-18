#!/usr/bin/env python3

import csv
from pathlib import Path


def export_candidates_csv(candidates, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if not candidates:
        raise ValueError("cannot export an empty candidate list")

    fieldnames = []
    for key in candidates[0].row.keys():
        if key.startswith("__"):
            continue
        fieldnames.append(key)

    extra_fields = []
    for extra in ("module", "case", "__source_csv_name", "__source_row_orig"):
        if extra not in fieldnames:
            extra_fields.append(extra)
    fieldnames.extend(extra_fields)

    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for candidate in candidates:
            row = {
                key: value
                for key, value in candidate.row.items()
                if not key.startswith("__")
            }
            row["module"] = candidate.module
            row["case"] = candidate.case
            row["__source_csv_name"] = Path(candidate.source_csv).name
            row["__source_row_orig"] = int(candidate.source_row)
            writer.writerow(row)
