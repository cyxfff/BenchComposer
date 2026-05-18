#!/usr/bin/env python3

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIT_ROOT = ROOT.parent
PROJECT_ROOT = FIT_ROOT.parent

_json_path = ROOT / "fit_config.json"
with _json_path.open(encoding="utf-8") as _f:
    _data = json.load(_f)

FIT_CONFIG = {
    "candidate_csv": PROJECT_ROOT / _data["candidate_csv"],
    "outer_iters": _data["outer_iters"],
    "fit_total_instructions": _data["fit_total_instructions"],
    "raw_vector_metrics": _data["raw_vector_metrics"],
    "stable_low_mpki_threshold": _data["stable_low_mpki_threshold"],
    "primary_count_mpki_threshold": _data["primary_count_mpki_threshold"],
    "primary_metrics": _data["primary_metrics"],
    "secondary_metrics": _data["secondary_metrics"],
    "target": _data["target"],
    "count_scale_mpki_threshold": _data["count_scale_mpki_threshold"],
    "search_config": _data["search_config"],
}
