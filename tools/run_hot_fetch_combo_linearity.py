#!/usr/bin/env python3

import argparse
import csv
import json
import math
import random
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from generator.config import METRIC_KEYS, build_base_cfg, build_knobs
from fit.core.candidate_pool import display_source_ref, effective_repeat_amount, format_metric_value, load_candidates
from generator.config.fit import FIT_CONFIG
from fit.solvers.evaluation import render_table
from fit.validation.combo_codegen import generate_combo_source, write_combo_source
from fit.validation.validate_fitted_bench import resolve_candidate_case
from generator.benchmark import calc_derived, compile_bin, parse_runner_metrics, run_benchmark_runner
from module_runs.case_lookup import build_case_index


FOCUS_METRICS = [
    "instructions:u",
    "br_retired:u",
    "br_mis_pred:u",
    "l1i_cache:u",
    "l1i_cache_refill:u",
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


def parse_args():
    parser = argparse.ArgumentParser(description="Run random hot/fetch-heavy combo linearity tests.")
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20260602)
    parser.add_argument("--out-dir", default="experiments/hot_fetch_combo_linearity/output")
    parser.add_argument("--modules-per-combo", type=int, default=4)
    parser.add_argument("--base-repeat", type=int, default=100)
    parser.add_argument("--large-repeat", type=int, default=5000)
    parser.add_argument("--large-repeat-prob", type=float, default=0.08)
    parser.add_argument("--iters", type=int, default=1)
    parser.add_argument("--rounds", type=int, default=1)
    parser.add_argument("--cpu-core", type=int, default=None)
    parser.add_argument("--hot-weight", type=float, default=0.45)
    parser.add_argument("--fetch-weight", type=float, default=0.45)
    parser.add_argument("--fetch-pressure-weight", type=float, default=0.05)
    parser.add_argument("--other-weight", type=float, default=0.05)
    parser.add_argument("--force-cold-count", type=int, default=0)
    parser.add_argument("--force-itlb-count", type=int, default=0)
    parser.add_argument("--prediction-mode", choices=["linear", "solver"], default="linear")
    parser.add_argument("--max-candidates-per-family", type=int, default=240)
    parser.add_argument("--min-predicted-for-summary", type=float, default=1000.0)
    return parser.parse_args()


def sample_family_pool(candidates, module, rng, max_count):
    pool = [candidate for candidate in candidates if candidate.module == module]
    rng.shuffle(pool)
    return pool[:max_count] if max_count > 0 else pool


def build_pools(candidates, rng, args):
    hot = sample_family_pool(candidates, "hot_region_loop", rng, args.max_candidates_per_family)
    cold = sample_family_pool(candidates, "cold_block_sequence", rng, args.max_candidates_per_family)
    fetch = sample_family_pool(candidates, "fetch_amplifier", rng, args.max_candidates_per_family)
    fetch_pressure = sample_family_pool(candidates, "fetch_pressure", rng, args.max_candidates_per_family)
    itlb = sample_family_pool(candidates, "itlb", rng, args.max_candidates_per_family)
    preferred_ids = {id(candidate) for candidate in hot + cold + fetch + fetch_pressure + itlb}
    other = [candidate for candidate in candidates if id(candidate) not in preferred_ids]
    rng.shuffle(other)
    if args.max_candidates_per_family > 0:
        other = other[: args.max_candidates_per_family]
    return {
        "hot_region_loop": hot,
        "cold_block_sequence": cold,
        "fetch_amplifier": fetch,
        "fetch_pressure": fetch_pressure,
        "itlb": itlb,
        "other": other,
    }


def choose_candidate(pools, rng, args):
    choices = [
        ("hot_region_loop", max(0.0, args.hot_weight)),
        ("fetch_amplifier", max(0.0, args.fetch_weight)),
        ("fetch_pressure", max(0.0, args.fetch_pressure_weight)),
        ("other", max(0.0, args.other_weight)),
    ]
    choices = [(name, weight) for name, weight in choices if weight > 0.0 and pools.get(name)]
    if not choices:
        raise RuntimeError("no non-empty candidate pools available")
    total = sum(weight for _name, weight in choices)
    pick = rng.random() * total
    running = 0.0
    for name, weight in choices:
        running += weight
        if pick <= running:
            return rng.choice(pools[name])
    return rng.choice(pools[choices[-1][0]])


def choose_repeat(rng, args):
    return int(args.large_repeat if rng.random() < args.large_repeat_prob else args.base_repeat)


def choose_selected_candidates(pools, rng, args):
    selected = []
    forced = [
        ("cold_block_sequence", max(0, int(args.force_cold_count))),
        ("itlb", max(0, int(args.force_itlb_count))),
    ]
    for family, count in forced:
        pool = pools.get(family) or []
        if count > len(pool):
            raise RuntimeError(f"requested {count} forced {family} candidates, only {len(pool)} available")
        selected.extend(rng.sample(pool, count))
    remaining = int(args.modules_per_combo) - len(selected)
    if remaining < 0:
        raise RuntimeError("forced candidate count is larger than modules-per-combo")
    selected.extend(choose_candidate(pools, rng, args) for _ in range(remaining))
    rng.shuffle(selected)
    return selected


def build_instances(selected, repeats, case_index):
    instances = []
    for position, (candidate, repeat_count) in enumerate(zip(selected, repeats), start=1):
        resolved = resolve_candidate_case(candidate, case_index)
        params = dict(resolved["params"])
        params["region_reps"] = int(repeat_count)
        params["pos"] = position
        instances.append(
            {
                "module": resolved["module"],
                "label": resolved["label"],
                "params": params,
            }
        )
    return instances


def predicted_totals(selected, repeats, args):
    totals = {metric: 0.0 for metric in METRIC_KEYS}
    for candidate, repeat_count in zip(selected, repeats):
        for metric in METRIC_KEYS:
            if args.prediction_mode == "solver":
                amount = effective_repeat_amount(candidate, metric, repeat_count, FIT_CONFIG)
            else:
                amount = repeat_count
            totals[metric] += amount * float(candidate.unit_counts.get(metric, 0.0))
    return totals


def run_combo(instances, trial, args, out_dir):
    base_cfg = build_base_cfg()
    base_cfg["run"]["iters"] = max(1, int(args.iters))
    base_cfg["run"]["rounds"] = max(1, int(args.rounds))
    if args.cpu_core is not None:
        base_cfg["run"]["cpu_core"] = int(args.cpu_core)

    artifact = f"hot_fetch_combo_{trial:03d}"
    knobs = build_knobs(PROJECT_ROOT, artifact_stem=artifact)
    source = generate_combo_source(
        instances,
        seed=base_cfg["build"]["seed"] ^ (0x9E3779B1 * trial),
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
    raw_output = run_benchmark_runner(
        knobs,
        {
            "iters": base_cfg["run"]["iters"],
            "rounds": base_cfg["run"]["rounds"],
            "cpu_core": base_cfg["run"]["cpu_core"],
        },
    )
    metrics = parse_runner_metrics(
        raw_output,
        knobs["events"],
        knobs["metric_groups"],
        knobs["metric_aliases"],
        normalize_to_event=knobs.get("normalize_to_event"),
        group_marker=knobs.get("group_marker", "===== perf group ====="),
        runner_label=Path(knobs["runner_sh"]).name,
    )
    row = {}
    row.update(metrics)
    row.update(calc_derived(metrics))

    raw_path = out_dir / "raw" / f"trial_{trial:03d}.txt"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_text(raw_output, encoding="utf-8", errors="replace")
    return row, raw_path, knobs


def rel_error(measured, predicted):
    if measured is None:
        return None
    predicted = float(predicted)
    if abs(predicted) <= 1e-9:
        return 0.0 if abs(float(measured)) <= 1e-9 else None
    return (float(measured) - predicted) / abs(predicted)


def fmt_percent(value):
    if value is None:
        return "NA"
    return f"{float(value) * 100.0:+.2f}%"


def metric_rows(predicted, measured, min_predicted_for_summary):
    rows = []
    rels = []
    stable_rels = []
    for metric in FOCUS_METRICS:
        pred = float(predicted.get(metric, 0.0))
        meas = measured.get(metric)
        rel = rel_error(meas, pred)
        if rel is not None and math.isfinite(rel):
            rels.append(abs(rel))
            if abs(pred) >= float(min_predicted_for_summary):
                stable_rels.append(abs(rel))
        delta = None if meas is None else float(meas) - pred
        rows.append(
            [
                metric,
                format_metric_value(metric, pred),
                "NA" if meas is None else format_metric_value(metric, float(meas)),
                "NA" if delta is None else format_metric_value(metric, delta),
                fmt_percent(rel),
            ]
        )
    max_abs = max(rels) if rels else float("nan")
    mean_abs = sum(rels) / len(rels) if rels else float("nan")
    stable_max_abs = max(stable_rels) if stable_rels else float("nan")
    stable_mean_abs = sum(stable_rels) / len(stable_rels) if stable_rels else float("nan")
    return rows, max_abs, mean_abs, stable_max_abs, stable_mean_abs


def write_trial_log(path, trial, selected, repeats, predicted, measured, raw_path, elapsed, status, args, error=""):
    rows, max_abs, mean_abs, stable_max_abs, stable_mean_abs = metric_rows(
        predicted,
        measured,
        args.min_predicted_for_summary,
    )
    module_rows = []
    for index, (candidate, repeat_count) in enumerate(zip(selected, repeats), start=1):
        module_rows.append(
            [
                index,
                candidate.module,
                candidate.case,
                repeat_count,
                display_source_ref(candidate),
            ]
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Trial {trial:03d}",
        "",
        "## Summary",
        "",
        f"- status: {status}",
        f"- elapsed_seconds: {elapsed:.3f}",
        f"- max_abs_rel_error: {max_abs:.6f}",
        f"- mean_abs_rel_error: {mean_abs:.6f}",
        f"- stable_max_abs_rel_error: {stable_max_abs:.6f}",
        f"- stable_mean_abs_rel_error: {stable_mean_abs:.6f}",
        f"- stable_metric_min_predicted: {float(args.min_predicted_for_summary):.1f}",
        f"- raw_output: `{raw_path}`",
    ]
    if error:
        lines.append(f"- error: {error}")
    lines.extend(
        [
            "",
            "## Modules",
            "",
            render_table(["idx", "module", "case", "repeat_count", "source"], module_rows, indent=""),
            "",
            "## Predicted Sum vs Measured Combo",
            "",
            render_table(["metric", "predicted_sum", "measured", "delta", "rel_error"], rows, indent=""),
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return max_abs, mean_abs, stable_max_abs, stable_mean_abs


def write_summary(out_dir, summary_rows):
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "summary.csv"
    md_path = out_dir / "summary.md"
    json_path = out_dir / "summary.json"
    if summary_rows:
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(summary_rows[0].keys()))
            writer.writeheader()
            writer.writerows(summary_rows)
    json_path.write_text(json.dumps({"results": summary_rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = [
        [
            item["trial"],
            item["status"],
            item["module_count"],
            item["large_repeat_count"],
            f"{item['max_abs_rel_error'] * 100.0:.2f}%" if math.isfinite(item["max_abs_rel_error"]) else "NA",
            f"{item['mean_abs_rel_error'] * 100.0:.2f}%" if math.isfinite(item["mean_abs_rel_error"]) else "NA",
            f"{item['stable_max_abs_rel_error'] * 100.0:.2f}%" if math.isfinite(item["stable_max_abs_rel_error"]) else "NA",
            f"{item['stable_mean_abs_rel_error'] * 100.0:.2f}%" if math.isfinite(item["stable_mean_abs_rel_error"]) else "NA",
            f"{item['elapsed_seconds']:.2f}",
        ]
        for item in summary_rows
    ]
    ok_rows = [item for item in summary_rows if item["status"] == "ok"]
    md_lines = [
        "# Hot/Fetch Combo Linearity Summary",
        "",
        f"- trials: {len(summary_rows)}",
        f"- ok: {len(ok_rows)}",
        "",
        render_table(
            [
                "trial",
                "status",
                "modules",
                "repeat5000",
                "max_abs_err",
                "mean_abs_err",
                "stable_max",
                "stable_mean",
                "seconds",
            ],
            rows,
            indent="",
        ),
        "",
    ]
    md_path.write_text("\n".join(md_lines), encoding="utf-8")


def main():
    args = parse_args()
    rng = random.Random(args.seed)
    out_dir = Path(args.out_dir)
    (out_dir / "logs").mkdir(parents=True, exist_ok=True)
    (out_dir / "raw").mkdir(parents=True, exist_ok=True)

    candidates = load_candidates(FIT_CONFIG)
    pools = build_pools(candidates, rng, args)
    case_index = build_case_index()
    summary_rows = []

    for trial in range(1, args.trials + 1):
        selected = choose_selected_candidates(pools, rng, args)
        repeats = [choose_repeat(rng, args) for _candidate in selected]
        predicted = predicted_totals(selected, repeats, args)
        start = time.perf_counter()
        status = "ok"
        error = ""
        raw_path = out_dir / "raw" / f"trial_{trial:03d}.txt"
        try:
            instances = build_instances(selected, repeats, case_index)
            measured, raw_path, _knobs = run_combo(instances, trial, args, out_dir)
        except Exception as exc:
            status = "error"
            error = str(exc)
            measured = {}
        elapsed = time.perf_counter() - start
        max_abs, mean_abs, stable_max_abs, stable_mean_abs = write_trial_log(
            out_dir / "logs" / f"trial_{trial:03d}.md",
            trial,
            selected,
            repeats,
            predicted,
            measured,
            raw_path,
            elapsed,
            status,
            args,
            error=error,
        )
        summary_rows.append(
            {
                "trial": trial,
                "status": status,
                "module_count": len(selected),
                "large_repeat_count": sum(1 for repeat in repeats if repeat == args.large_repeat),
                "max_abs_rel_error": max_abs,
                "mean_abs_rel_error": mean_abs,
                "stable_max_abs_rel_error": stable_max_abs,
                "stable_mean_abs_rel_error": stable_mean_abs,
                "elapsed_seconds": elapsed,
                "error": error,
            }
        )
        write_summary(out_dir, summary_rows)
        print(
            f"[{trial:03d}/{args.trials}] status={status} "
            f"large={summary_rows[-1]['large_repeat_count']} "
            f"max_abs={max_abs * 100.0 if math.isfinite(max_abs) else float('nan'):.2f}% "
            f"mean_abs={mean_abs * 100.0 if math.isfinite(mean_abs) else float('nan'):.2f}% "
            f"stable_max={stable_max_abs * 100.0 if math.isfinite(stable_max_abs) else float('nan'):.2f}% "
            f"seconds={elapsed:.2f}"
        )


if __name__ == "__main__":
    main()
