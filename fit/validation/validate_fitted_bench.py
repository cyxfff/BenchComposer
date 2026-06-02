#!/usr/bin/env python3

import csv
import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fit.validation.combo_codegen import generate_combo_source, write_combo_source
from generator.config.fit import FIT_CONFIG
from fit.core.candidate_pool import load_candidates
from generator.config import build_base_cfg, build_knobs
from generator.benchmark import calc_derived, compile_bin, parse_runner_metrics, run_benchmark_runner, write_csv_row
from module_runs.case_lookup import build_case_index, resolve_case_label


VALIDATE_CONFIG = {
    "artifact_stem": FIT_CONFIG.get("validation_config", {}).get("artifact_stem", "fitted_validate"),
    "validation_csv": FIT_CONFIG.get("validation_config", {}).get("validation_csv", "output/fitted_bench_validation.csv"),
    "validation_log": FIT_CONFIG.get("validation_config", {}).get("validation_log", "output/fitted_bench_validation.log"),
    "benchmark_iters": int(FIT_CONFIG.get("validation_config", {}).get("benchmark_iters", 1) or 1),
    "repeat_multiplier": int(FIT_CONFIG.get("validation_config", {}).get("repeat_multiplier", 20) or 20),
    # Default to raw_count_sparse_solver best result; can be overridden via argv[1]
    "plan_json": FIT_CONFIG.get("search_config", {}).get(
        "best_result_json", "output/raw_count_sparse_solver_best.json"
    ),
}

LAYOUT_TAG_MAP = {
    "lin": "linear",
    "linear": "linear",
    "bitrev": "in_page_shuffle",
    "shuffle": "full_shuffle",
}
DATA_MODE_TAG_MAP = {
    "lin": "linear",
    "nstr": "node_stride",
    "pstr": "page_stride",
    "rand": "random",
    "lshuf": "line_shuffle",
}
ATTACHED_SUFFIX_RE = re.compile(
    r"^_(?P<template>hot|cold|dtlb)_(?P<level>[0-9]+[kKmMgG]?)_"
    r"(?P<mode>lin|nstr|pstr|rand|lshuf)"
    r"_n(?P<pool_nodes>\d+)_p(?P<pages>\d+)_np(?P<nodes_per_page>\d+)_l(?P<ldr>\d+)"
    r"(?:_sn(?P<stride_nodes>\d+))?(?:_sp(?P<stride_pages>\d+))?$"
)
HOT_LABEL_RE = re.compile(r"^hot_b(?P<blocks>\d+)_bp(?P<bp>\d+)_r(?P<region_reps>\d+)(?P<attached>_.+)?$")
FETCH_LABEL_RE = re.compile(
    r"^fetch_b(?P<blocks>\d+)_d(?P<direct_run_len>\d+)_bp(?P<branch_pairs>\d+)"
    r"_s(?P<block_slots>\d+)_r(?P<region_reps>\d+)(?P<attached>_.+)?$"
)
COLD_LABEL_RE = re.compile(
    r"^(?:main|cold)_b(?P<blocks>\d+)_d(?P<direct_run_len>\d+)_(?P<layout>lin|linear|bitrev|shuffle)"
    r"(?P<attached>_.+)?$"
)
ITLB_LABEL_RE = re.compile(
    r"^itlb_f(?P<funcs>\d+)_l(?P<lines_per_page>\d+)(?:_d(?P<direct_run_len>\d+))?"
    r"_r(?P<region_reps>\d+)(?P<attached>_.+)?$"
)

def load_plan(path):
    print(f"Loading plan from {path}...")
    with Path(path).open(encoding="utf-8") as handle:
        payload = json.load(handle)
    if "best_result" in payload:
        return payload["best_result"]
    if "results" in payload and payload["results"]:
        return payload["results"][0]
    raise ValueError(f"no result record found in {path}")


def parse_attached_suffix(text):
    if not text:
        return {}
    match = ATTACHED_SUFFIX_RE.fullmatch(text)
    if not match:
        raise ValueError(f"unsupported attached-data suffix: {text}")

    params = {
        "data_pool_nodes": int(match.group("pool_nodes")),
        "data_pages": int(match.group("pages")),
        "data_nodes_per_page": int(match.group("nodes_per_page")),
        "data_mode": DATA_MODE_TAG_MAP[match.group("mode")],
        "fusion_ldr_per_unit": int(match.group("ldr")),
    }
    if match.group("stride_nodes"):
        params["data_stride_nodes"] = int(match.group("stride_nodes"))
        params["data_stride_lines"] = int(match.group("stride_nodes"))
    if match.group("stride_pages"):
        params["data_stride_pages"] = int(match.group("stride_pages"))
    return params


def parse_case_from_label(label):
    for pattern, module_name in (
        (HOT_LABEL_RE, "hot_region_loop"),
        (FETCH_LABEL_RE, "fetch_amplifier"),
        (COLD_LABEL_RE, "cold_block_sequence"),
        (ITLB_LABEL_RE, "itlb"),
    ):
        match = pattern.fullmatch(label)
        if not match:
            continue

        groups = match.groupdict()
        params = parse_attached_suffix(groups.get("attached"))
        if module_name == "hot_region_loop":
            params.update(
                {
                    "size": int(groups["blocks"]) * 64,
                    "branch_pairs_per_unit": int(groups["bp"]),
                    "region_reps": int(groups["region_reps"]),
                }
            )
        elif module_name == "fetch_amplifier":
            params.update(
                {
                    "blocks": int(groups["blocks"]),
                    "direct_run_len": int(groups["direct_run_len"]),
                    "branch_pairs_per_block": int(groups["branch_pairs"]),
                    "block_slots": int(groups["block_slots"]),
                    "layout": "linear",
                    "region_reps": int(groups["region_reps"]),
                }
            )
        elif module_name == "cold_block_sequence":
            params.update(
                {
                    "blocks": int(groups["blocks"]),
                    "direct_run_len": int(groups["direct_run_len"]),
                    "layout": LAYOUT_TAG_MAP[groups["layout"]],
                    "region_reps": 1,
                }
            )
        else:
            params.update(
                {
                    "funcs": int(groups["funcs"]),
                    "lines_per_page": int(groups["lines_per_page"]),
                    "mode": "chain",
                    "direct_run_len": int(groups.get("direct_run_len") or 0),
                    "region_reps": int(groups["region_reps"]),
                }
            )
        return {
            "label": label,
            "module": module_name,
            "params": params,
        }
    raise KeyError(f"unknown case label: {label}")


def resolve_candidate_case(candidate, case_index):
    try:
        return resolve_case_label(candidate.case, case_index)
    except KeyError:
        return parse_case_from_label(candidate.case)


def build_instances_from_plan(plan_record):
    candidates = load_candidates(FIT_CONFIG)
    case_index = build_case_index()
    repeat_multiplier = max(1, int(VALIDATE_CONFIG.get("repeat_multiplier", 20)))
    candidate_lookup = {
        (
            candidate.module,
            candidate.case,
            Path(candidate.source_csv).name,
            int(candidate.source_row),
        ): candidate
        for candidate in candidates
    }
    candidate_lookup_fallback = {}
    for candidate in candidates:
        key = (candidate.module, candidate.case, Path(candidate.source_csv).name)
        candidate_lookup_fallback.setdefault(key, []).append(candidate)

    def resolve_candidate(item, key):
        candidate = candidate_lookup.get(key)
        if candidate is not None:
            return candidate
        fallback_key = (item["module"], item["case"], item.get("source_csv"))
        fallback = candidate_lookup_fallback.get(fallback_key, [])
        if len(fallback) == 1:
            print(
                f"[validate_fitted_bench] warning: resolved candidate by module/case/source_csv fallback for {fallback_key}",
                file=sys.stderr,
            )
            return fallback[0]
        return None

    if plan_record.get("repeat_plan_integer"):
        instances = []
        for position, item in enumerate(plan_record.get("repeat_plan_integer", []), start=1):
            repeat_count = int(item.get("repeat_count", 0)) * repeat_multiplier
            if repeat_count <= 0:
                continue

            key = (
                item["module"],
                item["case"],
                item.get("source_csv"),
                int(item.get("source_row", -1)),
            )
            candidate = resolve_candidate(item, key)
            if candidate is None:
                raise ValueError(
                    "unable to resolve candidate params for "
                    f"{key}. The validation plan was likely generated from an older "
                    "candidate CSV. Re-run fit/solvers/raw_count_sparse_solver.py with "
                    "the current generator/config/fit_config.json, then validate the new best plan."
                )

            resolved_case = resolve_candidate_case(candidate, case_index)
            normalized = dict(resolved_case["params"])
            # Candidate unit_counts are normalized to one benchmark iteration:
            # repeat-scaled metrics divide by outer_iters * candidate_run_iters,
            # while fixed small counts divide only by candidate_run_iters.
            # So integer repeat_count should map back to the generated benchmark's
            # runtime repetitions directly, instead of multiplying the original
            # label's region_reps again.
            normalized["region_reps"] = repeat_count
            normalized["pos"] = position
            instances.append(
                {
                    "module": resolved_case["module"],
                    "label": resolved_case["label"],
                    "params": normalized,
                }
            )

        if not instances:
            raise ValueError("plan json produced no runnable instances")
        return instances

    instances = []
    for position, item in enumerate(plan_record.get("repeat_plan", []), start=1):
        repeat_count = int(item.get("repeat_count", 0)) * repeat_multiplier
        if repeat_count <= 0:
            continue
        params = dict(item.get("params", {}))
        params["region_reps"] = repeat_count
        params["pos"] = position
        instances.append(
            {
                "module": item["module"],
                "label": item["case"],
                "params": params,
            }
        )
    if not instances:
        raise ValueError("plan json produced no runnable instances")
    return instances


def plan_text_from_record(plan_record):
    if plan_record.get("repeat_plan_text"):
        return plan_record["repeat_plan_text"]
    if plan_record.get("repeat_plan_integer"):
        parts = []
        for item in plan_record.get("repeat_plan_integer", []):
            repeat_count = int(item.get("repeat_count", 0))
            if repeat_count <= 0:
                continue
            parts.append(f"{item['case']} x {repeat_count}")
        return " | ".join(parts)
    if plan_record.get("coefficients"):
        parts = []
        for item in plan_record.get("coefficients", []):
            coeff = float(item.get("coefficient", 0.0))
            if coeff <= 0.0:
                continue
            parts.append(f"{item['case']} @ {coeff:.6f}")
        return " | ".join(parts)
    return ""


def run_combo_instances(instances, knobs, base_cfg):
    source = generate_combo_source(
        instances,
        seed=base_cfg["build"]["seed"],
        default_iters=base_cfg["run"]["iters"],
    )
    write_combo_source(knobs["out_c"], source)
    compile_bin(
        knobs["cc"],
        knobs["out_c"],
        knobs["out_bin"],
        {"opt_level": base_cfg["build"]["opt_level"]},
        target=knobs.get("target"),
        sysroot=knobs.get("sysroot"),
        extra_cflags=knobs.get("extra_cflags"),
        extra_ldflags=knobs.get("extra_ldflags"),
    )
    output = run_benchmark_runner(
        knobs,
        {
            "iters": base_cfg["run"]["iters"],
            "rounds": base_cfg["run"]["rounds"],
            "cpu_core": base_cfg["run"]["cpu_core"],
        },
    )
    metrics = parse_runner_metrics(
        output,
        knobs["events"],
        knobs["metric_groups"],
        knobs["metric_aliases"],
        normalize_to_event=knobs.get("normalize_to_event"),
        group_marker=knobs.get("group_marker", "===== perf group ====="),
        runner_label=Path(knobs["runner_sh"]).name,
    )
    derived = calc_derived(metrics)
    row = {}
    row.update(metrics)
    row.update(derived)
    return row, output


def comparison_headers(target):
    headers = [
        "rank",
        "objective",
        "repeat_plan",
        "exec_instructions",
    ]
    for metric in target:
        headers.extend(
            [
                f"target::{metric}",
                f"exec::{metric}",
                f"delta::{metric}",
                f"rel_err::{metric}",
            ]
        )
    return headers


def build_comparison_row(plan_record, actual_row):
    target = dict(plan_record.get("target_metrics", {}))
    row = {
        "rank": plan_record.get("rank", 1),
        "objective": plan_record["objective"],
        "repeat_plan": plan_text_from_record(plan_record),
        "exec_instructions": actual_row.get("instructions:u", ""),
    }

    for metric, target_value in target.items():
        exec_value = actual_row.get(metric)
        delta_value = None if exec_value in (None, "") else exec_value - target_value
        rel_err_value = None if exec_value in (None, "") else relative_error(target_value, exec_value)

        row[f"target::{metric}"] = target_value
        row[f"exec::{metric}"] = exec_value
        row[f"delta::{metric}"] = delta_value
        row[f"rel_err::{metric}"] = rel_err_value

    return row, target


def validation_metrics_from_row(row, target):
    metrics = {}
    rel_errors = {}
    for metric in target:
        exec_value = row.get(f"exec::{metric}")
        if exec_value in (None, ""):
            continue
        metrics[metric] = exec_value
        rel_value = row.get(f"rel_err::{metric}")
        if rel_value not in (None, ""):
            rel_errors[metric] = rel_value
    return metrics, rel_errors


def build_validation_summary(plan_record, comparison_row, target, csv_out, artifact_stem):
    metrics, rel_errors = validation_metrics_from_row(comparison_row, target)
    return {
        "status": "ok",
        "artifact_stem": artifact_stem,
        "csv_path": str(csv_out),
        "repeat_multiplier": int(VALIDATE_CONFIG.get("repeat_multiplier", 20)),
        "repeat_plan": plan_text_from_record(plan_record),
        "exec_instructions": comparison_row.get("exec_instructions"),
        "metrics": metrics,
        "rel_errors": rel_errors,
    }


def build_validation_log(plan_path, comparison_row, target, raw_output, csv_out, log_out, artifact_stem, knobs, base_cfg):
    lines = [
        "== Fitted Bench Validation ==",
        f"plan_json={plan_path}",
        f"artifact_stem={artifact_stem}",
        f"repeat_multiplier={int(VALIDATE_CONFIG.get('repeat_multiplier', 20))}",
        f"iters={base_cfg['run']['iters']}",
        f"csv_path={csv_out}",
        f"log_path={log_out}",
        f"runner_workdir={knobs['runner_workdir']}",
        f"runner_bin={knobs['out_bin']}",
        "",
        render_metric_comparison(comparison_row, target),
        "",
        "== Raw Runner Output ==",
        raw_output.rstrip(),
        "",
    ]
    return "\n".join(lines)


def is_rate_metric(metric):
    return metric.endswith("_rate")


def format_metric_value(metric, value):
    if value is None:
        return "NA"
    if is_rate_metric(metric):
        return f"{value * 100.0:.4f}%"
    return f"{value:.6f}"


def relative_error(target_value, observed):
    if observed is None:
        return None
    denom = max(abs(target_value), 1e-9)
    return abs(observed - target_value) / denom


def metric_display_order(target):
    rate_metrics = [
        "br_miss_rate",
        "l1i_miss_rate",
        "l2i_miss_rate",
        "l1i_tlb_miss_rate",
        "l2i_tlb_miss_rate",
        "l1d_miss_rate",
        "l2d_miss_rate",
        "l1d_tlb_miss_rate",
        "l2d_tlb_miss_rate",
        "ll_miss_rate",
    ]
    other_metrics = [
        "br_mis_pred_mpki",
        "br_retired_mpki",
        "l1i_cache_mpki",
        "l1i_cache_refill_mpki",
        "l2i_cache_mpki",
        "l2i_cache_refill_mpki",
        "l1i_tlb_mpki",
        "l1i_tlb_refill_mpki",
        "l2i_tlb_mpki",
        "l2i_tlb_refill_mpki",
        "l1d_cache_mpki",
        "l1d_cache_refill_mpki",
        "l2d_cache_mpki",
        "l2d_cache_refill_mpki",
        "l1d_tlb_mpki",
        "l1d_tlb_refill_mpki",
        "l2d_tlb_mpki",
        "l2d_tlb_refill_mpki",
        "ll_cache_mpki",
        "ll_cache_miss_mpki",
        "ipc",
        "instructions:u",
    ]
    ordered = [metric for metric in rate_metrics + other_metrics if metric in target]
    for metric in target:
        if metric not in ordered:
            ordered.append(metric)
    return ordered


def render_table(headers, rows, indent="  "):
    widths = [len(str(header)) for header in headers]
    normalized_rows = []
    for row in rows:
        cells = [str(cell) for cell in row]
        normalized_rows.append(cells)
        for idx, cell in enumerate(cells):
            widths[idx] = max(widths[idx], len(cell))

    def render(cells):
        return indent + "  " + " | ".join(cell.ljust(widths[idx]) for idx, cell in enumerate(cells))

    lines = [render(headers), indent + "  " + "-+-".join("-" * width for width in widths)]
    for row in normalized_rows:
        lines.append(render(row))
    return "\n".join(lines)


def render_metric_comparison(row, target):
    lines = [
        "== Validation Compare ==",
        f"  repeat_plan: {row['repeat_plan']}",
        f"  exec_instructions: {row['exec_instructions']}",
    ]

    ordered = metric_display_order(target)
    rate_metrics = [metric for metric in ordered if is_rate_metric(metric)]
    other_metrics = [metric for metric in ordered if not is_rate_metric(metric)]

    if rate_metrics:
        lines.append("  miss_rate:")
        rows = []
        for metric in rate_metrics:
            target_value = row[f"target::{metric}"]
            exec_value = row[f"exec::{metric}"]
            delta_value = row[f"delta::{metric}"]
            rel_err_value = row[f"rel_err::{metric}"]

            rows.append([
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, exec_value),
                format_metric_value(metric, delta_value) if delta_value is not None else "NA",
                "NA" if rel_err_value is None else f"{rel_err_value * 100.0:.2f}%",
            ])

        lines.append(
            render_table(
                ["metric", "target", "exec", "delta", "rel_err"],
                rows,
            )
        )

    if other_metrics:
        lines.append("  mpki_and_raw:")
        rows = []
        for metric in other_metrics:
            target_value = row[f"target::{metric}"]
            exec_value = row[f"exec::{metric}"]
            delta_value = row[f"delta::{metric}"]
            rel_err_value = row[f"rel_err::{metric}"]

            rows.append([
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, exec_value),
                format_metric_value(metric, delta_value) if delta_value is not None else "NA",
                "NA" if rel_err_value is None else f"{rel_err_value * 100.0:.2f}%",
            ])

        lines.append(
            render_table(
                ["metric", "target", "exec", "delta", "rel_err"],
                rows,
            )
        )
    return "\n".join(lines)


def validate_plan_record(plan_record, csv_out=None, artifact_stem=None, log_out=None, plan_path=None):
    root = PROJECT_ROOT
    base_cfg = build_base_cfg()
    base_cfg["run"]["iters"] = max(1, int(VALIDATE_CONFIG.get("benchmark_iters", 1)))
    artifact_name = artifact_stem or VALIDATE_CONFIG["artifact_stem"]
    knobs = build_knobs(root, artifact_stem=artifact_name)

    instances = build_instances_from_plan(plan_record)
    actual_row, raw_output = run_combo_instances(instances, knobs, base_cfg)

    comparison_row, target = build_comparison_row(plan_record, actual_row)
    if csv_out is None:
        csv_out = root / VALIDATE_CONFIG["validation_csv"]
    else:
        csv_out = Path(csv_out)
        if not csv_out.is_absolute():
            csv_out = root / csv_out
    write_csv_row(csv_out, comparison_headers(target), comparison_row)

    if log_out is None:
        log_out = root / VALIDATE_CONFIG["validation_log"]
    else:
        log_out = Path(log_out)
        if not log_out.is_absolute():
            log_out = root / log_out
    log_out.parent.mkdir(parents=True, exist_ok=True)

    log_text = build_validation_log(
        plan_path or "<inline_plan>",
        comparison_row,
        target,
        raw_output,
        csv_out,
        log_out,
        artifact_name,
        knobs,
        base_cfg,
    )
    log_out.write_text(log_text + "\n", encoding="utf-8")

    return {
        "comparison_row": comparison_row,
        "target": target,
        "raw_output": raw_output,
        "csv_out": csv_out,
        "log_out": log_out,
        "log_text": log_text,
        "summary": build_validation_summary(plan_record, comparison_row, target, csv_out, artifact_name) | {
            "log_path": str(log_out),
        },
    }


def main():
    root = PROJECT_ROOT
    plan_path = Path(sys.argv[1]) if len(sys.argv) > 1 else root / VALIDATE_CONFIG["plan_json"]
    plan_record = load_plan(plan_path)
    validation = validate_plan_record(plan_record, plan_path=plan_path)
    csv_out = validation["csv_out"]
    log_out = validation["log_out"]

    print(validation["log_text"])
    print(f"validation written to {csv_out}")
    print(f"validation log written to {log_out}")


if __name__ == "__main__":
    main()
