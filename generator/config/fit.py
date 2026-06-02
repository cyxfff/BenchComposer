#!/usr/bin/env python3

import json
from pathlib import Path

from . import build_base_cfg

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent.parent

_json_path = ROOT / "fit_config.json"
with _json_path.open(encoding="utf-8") as _f:
    _data = json.load(_f)

_active_target_name = _data.get("active_target")
_targets = _data.get("targets", {})
_active_target = _targets.get(_active_target_name, {})
_resolved_fit_total_instructions = _active_target.get(
    "fit_total_instructions",
    _data["fit_total_instructions"],
)
_resolved_target = _active_target.get("target", _data["target"])

FIT_CONFIG = {
    "candidate_csv": PROJECT_ROOT / _data["candidate_csv"],
    "outer_iters": _data["outer_iters"],
    "candidate_run_iters": int(_data.get("candidate_run_iters", build_base_cfg()["run"]["iters"])),
    "fit_total_instructions": _resolved_fit_total_instructions,
    "raw_vector_metrics": _data["raw_vector_metrics"],
    "stable_low_mpki_threshold": _data["stable_low_mpki_threshold"],
    "primary_count_mpki_threshold": _data["primary_count_mpki_threshold"],
    "primary_metrics": _data["primary_metrics"],
    "secondary_metrics": _data["secondary_metrics"],
    "target": _resolved_target,
    "active_target": _active_target_name,
    "targets": _targets,
    "count_scale_mpki_threshold": _data["count_scale_mpki_threshold"],
    "metric_weights": _data.get("metric_weights", {}),
    "candidate_cleaning": _data.get("candidate_cleaning", {}),
    "search_config": _data["search_config"],
    "validation_config": _data.get("validation_config", {}),
}
