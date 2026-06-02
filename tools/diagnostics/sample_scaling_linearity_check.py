#!/usr/bin/env python3

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from generator.config import build_base_cfg, build_knobs
from generator.benchmark import (
    calc_derived,
    compile_binary_only,
    enrich_code_regions_from_binary,
    generate_source_only,
    parse_runner_metrics,
    parse_runner_runtime_metadata,
    run_benchmark_runner,
)
from module_runs.case_lookup import build_case_index, resolve_case_label
from module_runs.runner import build_combined_cfg, build_single_cfg


RAW_COUNT_METRICS = [
    "cpu-cycles:u",
    "instructions:u",
    "br_retired:u",
    "br_mis_pred:u",
    "l1i_cache:u",
    "l1i_cache_refill:u",
    "l1i_tlb:u",
    "l1i_tlb_refill:u",
    "l2i_cache:u",
    "l2i_cache_refill:u",
    "l2i_tlb:u",
    "l2i_tlb_refill:u",
    "l1d_cache:u",
    "l1d_cache_refill:u",
    "l1d_tlb:u",
    "l1d_tlb_refill:u",
    "l2d_cache:u",
    "l2d_cache_refill:u",
    "l2d_tlb:u",
    "l2d_tlb_refill:u",
    "ll_cache:u",
    "ll_cache_miss:u",
]

CORE_METRICS = [
    "instructions:u",
    "cpu-cycles:u",
    "br_retired:u",
    "br_mis_pred:u",
    "l1i_cache:u",
    "l1i_cache_refill:u",
    "l1d_cache:u",
    "l1d_cache_refill:u",
    "l2d_cache:u",
    "ll_cache:u",
    "ll_cache_miss:u",
]

FAMILY_ORDER = [
    "hot",
    "fetch",
    "cold",
    "itlb",
]


def parse_args():
    parser = argparse.ArgumentParser(description="Random spot checks for per-iter scaling and combo linearity.")
    parser.add_argument(
        "--result-csv",
        default=str(PROJECT_ROOT / "offline_run_single_module" / "result.csv"),
    )
    parser.add_argument(
        "--single-samples",
        type=int,
        default=4,
    )
    parser.add_argument(
        "--combo-samples",
        type=int,
        default=3,
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=1337,
    )
    parser.add_argument(
        "--out-json",
        default=str(PROJECT_ROOT / "output" / "sample_scaling_linearity_check.json"),
    )
    parser.add_argument(
        "--out-md",
        default=str(PROJECT_ROOT / "output" / "sample_scaling_linearity_check.md"),
    )
    return parser.parse_args()


def read_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def parse_float(value, default=None):
    try:
        if value in ("", None):
            return default
        return float(value)
    except Exception:
        return default


def family_name(row):
    module_name = str((row.get("module") or "")).strip()
    if module_name:
        if module_name == "hot_region_loop":
            return "hot"
        if module_name == "fetch_amplifier":
            return "fetch"
        if module_name == "cold_block_sequence":
            return "cold"
        return module_name
    case_name = str((row.get("case") or "")).strip()
    if not case_name:
        return ""
    return case_name.split("_", 1)[0]


def safe_single_rows(rows):
    safe = []
    for row in rows:
        module = family_name(row)
        if module not in FAMILY_ORDER:
            continue
        completed_iters = parse_float(row.get("completed_iters"))
        bench_seconds = parse_float(row.get("bench_seconds"))
        instructions = parse_float(row.get("instructions:u"))
        if not completed_iters or completed_iters <= 0:
            continue
        if not bench_seconds or bench_seconds <= 0:
            continue
        if not instructions or instructions <= 0:
            continue
        per_iter_seconds = bench_seconds / completed_iters
        if per_iter_seconds <= 0 or per_iter_seconds > 0.01:
            continue
        safe.append(
            {
                "case": row["case"],
                "module": module,
                "completed_iters": completed_iters,
                "bench_seconds": bench_seconds,
                "per_iter_seconds": per_iter_seconds,
            }
        )
    return safe


def choose_single_samples(rows, sample_count, seed):
    rng = random.Random(seed)
    by_family = {family: [] for family in FAMILY_ORDER}
    for row in rows:
        by_family[row["module"]].append(row)
    for family in by_family:
        rng.shuffle(by_family[family])

    selected = []
    for family in FAMILY_ORDER:
        if by_family[family]:
            selected.append(by_family[family].pop())
        if len(selected) >= sample_count:
            return selected[:sample_count]

    leftovers = []
    for family in FAMILY_ORDER:
        leftovers.extend(by_family[family])
    rng.shuffle(leftovers)
    selected.extend(leftovers[: max(0, sample_count - len(selected))])
    return selected[:sample_count]


def scaling_iters(per_iter_seconds):
    def clamp(value, lower, upper):
        return max(lower, min(upper, int(round(value))))

    low = 100
    mid = clamp(0.05 / per_iter_seconds, 100, 2000)
    high = clamp(0.5 / per_iter_seconds, max(mid, 100), 5000)
    values = sorted({low, mid, high})
    return values


def combo_iters(single_infos):
    combined_per_iter = sum(info["per_iter_seconds"] for info in single_infos)
    if combined_per_iter <= 0:
        return 100
    return max(100, min(3000, int(round(0.5 / combined_per_iter))))


def prepare_compiled_case(case, artifact_stem):
    base_cfg = build_base_cfg()
    cfg = build_single_cfg(base_cfg, case)
    knobs = build_knobs(PROJECT_ROOT, artifact_stem=artifact_stem)
    flat_cfg = generate_source_only(cfg, knobs=knobs)
    compile_binary_only(flat_cfg, knobs=knobs)
    return flat_cfg, knobs


def prepare_compiled_combo(cases, artifact_stem):
    base_cfg = build_base_cfg()
    cfg = build_combined_cfg(base_cfg, cases, cases)
    knobs = build_knobs(PROJECT_ROOT, artifact_stem=artifact_stem)
    flat_cfg = generate_source_only(cfg, knobs=knobs)
    compile_binary_only(flat_cfg, knobs=knobs)
    return flat_cfg, knobs


def execute_compiled(flat_cfg, knobs, iters):
    attempts = [int(iters)]
    while attempts[-1] < 100000:
        attempts.append(min(100000, attempts[-1] * 5))
        if len(attempts) >= 4:
            break

    last_error = None
    for attempt_index, attempt_iters in enumerate(attempts, start=1):
        run_cfg = dict(flat_cfg)
        run_cfg["iters"] = int(attempt_iters)
        output = run_benchmark_runner(knobs, run_cfg)
        output = enrich_code_regions_from_binary(output, knobs["out_bin"])
        runtime_meta = parse_runner_runtime_metadata(output)
        try:
            metrics = parse_runner_metrics(
                output,
                knobs["events"],
                knobs["metric_groups"],
                knobs["metric_aliases"],
                normalize_to_event=knobs.get("normalize_to_event"),
                group_marker=knobs.get("group_marker", "===== perf group ====="),
                runner_label=Path(knobs["runner_sh"]).name,
            )
        except RuntimeError as exc:
            last_error = exc
            if attempt_index == len(attempts):
                break
            continue
        derived = calc_derived(metrics)
        row = dict(run_cfg)
        row.update(runtime_meta)
        row.update(metrics)
        row.update(derived)
        row["requested_diag_iters"] = int(iters)
        row["executed_diag_iters"] = int(attempt_iters)
        row["diag_attempts"] = attempt_index
        return row
    raise RuntimeError(
        f"failed to capture perf metrics after retries for iters={iters}: {last_error}"
    )


def metrics_with_signal(row, baseline_row=None, minimum_count=100.0):
    metrics = []
    for metric in CORE_METRICS:
        value = parse_float(row.get(metric))
        if value is None or value < minimum_count:
            continue
        if baseline_row is not None:
            base = parse_float(baseline_row.get(metric))
            if base is None or base < minimum_count:
                continue
        metrics.append(metric)
    return metrics


def rel_diff(lhs, rhs):
    denom = max(abs(rhs), 1e-9)
    return (lhs - rhs) / denom


def single_scaling_check(case_info, case_index, seed):
    case = resolve_case_label(case_info["case"], case_index=case_index)
    artifact = f"diag_single_{seed}_{case_info['module']}_{abs(hash(case_info['case'])) % 1000000}"
    flat_cfg, knobs = prepare_compiled_case(case, artifact)
    test_iters = scaling_iters(case_info["per_iter_seconds"])
    runs = []
    for iters in test_iters:
        row = execute_compiled(flat_cfg, knobs, iters)
        runs.append(row)

    baseline = runs[0]
    base_completed = max(parse_float(baseline.get("completed_iters"), 0.0), 1.0)
    comparisons = []
    for row in runs[1:]:
        completed = max(parse_float(row.get("completed_iters"), 0.0), 1.0)
        scale = completed / base_completed
        metric_diffs = {}
        for metric in metrics_with_signal(row, baseline):
            expected = parse_float(baseline.get(metric), 0.0) * scale
            actual = parse_float(row.get(metric), 0.0)
            metric_diffs[metric] = rel_diff(actual, expected)
        abs_values = [abs(value) for value in metric_diffs.values()]
        comparisons.append(
            {
                "iters": int(row["iters"]),
                "completed_iters": int(parse_float(row.get("completed_iters"), 0.0)),
                "bench_seconds": parse_float(row.get("bench_seconds"), 0.0),
                "metrics": metric_diffs,
                "median_abs_rel_diff": sorted(abs_values)[len(abs_values) // 2] if abs_values else None,
                "max_abs_rel_diff": max(abs_values) if abs_values else None,
            }
        )

    return {
        "case": case_info["case"],
        "module": case_info["module"],
        "test_iters": test_iters,
        "baseline_completed_iters": int(base_completed),
        "runs": [
            {
                "iters": int(row["iters"]),
                "completed_iters": int(parse_float(row.get("completed_iters"), 0.0)),
                "bench_seconds": parse_float(row.get("bench_seconds"), 0.0),
                "instructions:u": parse_float(row.get("instructions:u"), 0.0),
                "ipc": parse_float(row.get("ipc"), 0.0),
            }
            for row in runs
        ],
        "comparisons": comparisons,
    }


def choose_combo_pairs(single_samples, combo_samples, seed):
    rng = random.Random(seed ^ 0x5A17)
    candidates = []
    for i in range(len(single_samples)):
        for j in range(i + 1, len(single_samples)):
            if single_samples[i]["module"] == single_samples[j]["module"]:
                continue
            candidates.append((single_samples[i], single_samples[j]))
    rng.shuffle(candidates)
    return candidates[:combo_samples]


def combo_linearity_check(pair, case_index, seed, combo_index):
    left_info, right_info = pair
    left_case = resolve_case_label(left_info["case"], case_index=case_index)
    right_case = resolve_case_label(right_info["case"], case_index=case_index)

    left_flat, left_knobs = prepare_compiled_case(left_case, f"diag_combo_{seed}_{combo_index}_left")
    right_flat, right_knobs = prepare_compiled_case(right_case, f"diag_combo_{seed}_{combo_index}_right")
    combo_flat, combo_knobs = prepare_compiled_combo([left_case, right_case], f"diag_combo_{seed}_{combo_index}_combo")

    iters = combo_iters([left_info, right_info])
    left_row = execute_compiled(left_flat, left_knobs, iters)
    right_row = execute_compiled(right_flat, right_knobs, iters)
    combo_row = execute_compiled(combo_flat, combo_knobs, iters)

    metric_diffs = {}
    for metric in CORE_METRICS:
        lhs = parse_float(left_row.get(metric), 0.0) + parse_float(right_row.get(metric), 0.0)
        rhs = parse_float(combo_row.get(metric))
        if rhs is None:
            continue
        if lhs < 100.0 and rhs < 100.0:
            continue
        metric_diffs[metric] = rel_diff(rhs, lhs)
    abs_values = [abs(value) for value in metric_diffs.values()]

    return {
        "cases": [left_info["case"], right_info["case"]],
        "modules": [left_info["module"], right_info["module"]],
        "iters": iters,
        "metrics": metric_diffs,
        "median_abs_rel_diff": sorted(abs_values)[len(abs_values) // 2] if abs_values else None,
        "max_abs_rel_diff": max(abs_values) if abs_values else None,
    }


def format_pct(value):
    if value is None:
        return "NA"
    return f"{value * 100.0:.2f}%"


def write_markdown(path, scaling_results, combo_results):
    lines = [
        "# Sample Scaling And Linearity Check",
        "",
        "## Single-Module Scaling",
        "",
    ]
    for result in scaling_results:
        lines.append(f"### {result['case']}")
        lines.append("")
        lines.append(f"- module: `{result['module']}`")
        lines.append(f"- test iters: `{result['test_iters']}`")
        for comp in result["comparisons"]:
            lines.append(
                f"- iters `{comp['iters']}` vs baseline: median abs rel diff `{format_pct(comp['median_abs_rel_diff'])}`, "
                f"max abs rel diff `{format_pct(comp['max_abs_rel_diff'])}`"
            )
        lines.append("")

    lines.extend([
        "## Combo Linearity",
        "",
    ])
    for result in combo_results:
        lines.append(f"### {' + '.join(result['cases'])}")
        lines.append("")
        lines.append(f"- modules: `{result['modules']}`")
        lines.append(f"- iters: `{result['iters']}`")
        lines.append(f"- median abs rel diff: `{format_pct(result['median_abs_rel_diff'])}`")
        lines.append(f"- max abs rel diff: `{format_pct(result['max_abs_rel_diff'])}`")
        lines.append("")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    args = parse_args()
    rows = read_rows(args.result_csv)
    safe_rows = safe_single_rows(rows)
    if not safe_rows:
        raise RuntimeError("no safe rows found in result.csv for spot checks")

    single_samples = choose_single_samples(safe_rows, args.single_samples, args.seed)
    case_index = build_case_index()

    scaling_results = []
    for index, case_info in enumerate(single_samples, start=1):
        print(f"[single {index}/{len(single_samples)}] {case_info['case']}", flush=True)
        scaling_results.append(single_scaling_check(case_info, case_index, args.seed))
    combo_pairs = choose_combo_pairs(single_samples, args.combo_samples, args.seed)
    combo_results = []
    for combo_index, pair in enumerate(combo_pairs, start=1):
        print(
            f"[combo {combo_index}/{len(combo_pairs)}] {pair[0]['case']} + {pair[1]['case']}",
            flush=True,
        )
        combo_results.append(
            combo_linearity_check(pair, case_index, args.seed, combo_index - 1)
        )

    payload = {
        "single_samples": scaling_results,
        "combo_samples": combo_results,
    }
    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(args.out_md, scaling_results, combo_results)

    print(f"wrote {out_json}")
    print(f"wrote {Path(args.out_md)}")


if __name__ == "__main__":
    main()
