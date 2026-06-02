#!/usr/bin/env python3

import argparse
import copy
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

from fit.core.candidate_cleaning import clean_candidates
from fit.core.candidate_pool import (
    display_source_ref,
    effective_repeat_amount,
    format_metric_value,
    load_candidates,
)
from fit.core.target import build_target_raw_counts, resolve_metric_partition
from generator.config.fit import FIT_CONFIG
from fit.solvers.evaluation import render_table
from fit.solvers.pipeline import run_solver
from fit.solvers.raw_count_sparse_solver import DEFAULT_SEARCH_CONFIG


RAW_METRICS = [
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


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Generate random synthetic raw-count targets from the current candidate "
            "library, perturb each metric, and run the fit pipeline on every target."
        )
    )
    parser.add_argument("--trials", type=int, default=50)
    parser.add_argument("--seed", type=int, default=20260601)
    parser.add_argument("--output-dir", default="experiments/random_target_fit")
    parser.add_argument("--sample-from", choices=("cleaned", "all"), default="cleaned")
    parser.add_argument("--min-templates", type=int, default=2)
    parser.add_argument("--max-templates", type=int, default=8)
    parser.add_argument("--min-repeat", type=int, default=4)
    parser.add_argument("--max-repeat", type=int, default=80)
    parser.add_argument("--noise", type=float, default=0.10)
    parser.add_argument("--fit-steps", type=int, default=24)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--tolerance", type=float, default=0.10)
    parser.add_argument("--integer-solver", choices=("auto", "milp", "local"), default="local")
    parser.add_argument("--pareto-checks", type=int, default=1000)
    parser.add_argument("--disable-cleaning", action="store_true")
    return parser.parse_args()


def clone_base_config():
    config = copy.deepcopy(FIT_CONFIG)
    validation = dict(config.get("validation_config", {}) or {})
    validation["run_on_best"] = False
    config["validation_config"] = validation
    return config


def base_search_config(config, args):
    search = dict(DEFAULT_SEARCH_CONFIG)
    search.update(config.get("search_config", {}) or {})
    search.update(
        {
            "max_templates": int(args.fit_steps),
            "omp_steps": int(args.fit_steps),
            "top_k": int(args.top_k),
            "tolerance": float(args.tolerance),
            "integer_solver": args.integer_solver,
        }
    )
    return search


def prepare_sampling_pool(config, args):
    target_raw = build_target_raw_counts(
        config["target"],
        float(config["fit_total_instructions"]),
        config=config,
    )
    raw_vector_metrics = list(target_raw.keys())
    primary_metrics, secondary_metrics = resolve_metric_partition(raw_vector_metrics, target_raw, config=config)
    candidates = load_candidates(config)
    if args.sample_from == "all":
        return candidates

    cleaned, _indices, _stats = clean_candidates(
        candidates,
        raw_vector_metrics,
        target_raw,
        primary_metrics,
        secondary_metrics,
        config=config,
    )
    return cleaned


def candidate_value(candidate, metric, repeat_count, config):
    return effective_repeat_amount(candidate, metric, repeat_count, config) * float(candidate.unit_counts.get(metric, 0.0))


def synthesize_target(selected, repeats, config):
    totals = {metric: 0.0 for metric in RAW_METRICS}
    for candidate, repeat_count in zip(selected, repeats):
        for metric in RAW_METRICS:
            totals[metric] += candidate_value(candidate, metric, repeat_count, config)
    return totals


def perturb_target(original, rng, noise):
    perturbed = {}
    factors = {}
    for metric, value in original.items():
        factor = rng.uniform(-noise, noise)
        factors[metric] = factor
        perturbed[metric] = max(float(value) * (1.0 + factor), 1.0 if metric == "instructions:u" else 0.0)
    return perturbed, factors


def fit_config_for_trial(base_config, perturbed_target, args, trial_index, output_dir):
    config = copy.deepcopy(base_config)
    config["target"] = {metric: float(value) for metric, value in perturbed_target.items()}
    config["fit_total_instructions"] = float(perturbed_target["instructions:u"])
    config["active_target"] = None
    validation = dict(config.get("validation_config", {}) or {})
    validation["run_on_best"] = False
    config["validation_config"] = validation

    cleaning = dict(config.get("candidate_cleaning", {}) or {})
    if args.disable_cleaning:
        cleaning["enabled"] = False
    if args.pareto_checks is not None:
        cleaning["pareto_max_checks_per_module"] = int(args.pareto_checks)
    config["candidate_cleaning"] = cleaning

    search = base_search_config(config, args)
    stem = f"trial_{trial_index:03d}"
    search["log_path"] = str(Path(output_dir, "solver_outputs", f"{stem}_solver.log"))
    search["result_json"] = str(Path(output_dir, "solver_outputs", f"{stem}_results.json"))
    search["best_result_json"] = str(Path(output_dir, "solver_outputs", f"{stem}_best.json"))
    return config, search


def rel_error(predicted, target):
    target = float(target)
    predicted = float(predicted)
    if abs(target) <= 1e-9:
        return 0.0 if abs(predicted) <= 1e-9 else None
    return (predicted - target) / abs(target)


def fmt_percent(value):
    if value is None:
        return "NA"
    return f"{float(value) * 100.0:+.2f}%"


def trial_template_rows(selected, repeats):
    rows = []
    for index, (candidate, repeat_count) in enumerate(zip(selected, repeats), start=1):
        params = str(candidate.row.get("params_json", "") or "")
        if len(params) > 120:
            params = params[:117] + "..."
        rows.append(
            [
                f"S{index}",
                candidate.module,
                candidate.case,
                repeat_count,
                display_source_ref(candidate),
                params,
            ]
        )
    return rows


def fit_template_rows(best_record):
    rows = []
    for index, item in enumerate(best_record.get("repeat_plan_integer", []), start=1):
        rows.append(
            [
                f"F{index}",
                item.get("module", ""),
                item.get("case", ""),
                item.get("repeat_count", 0),
                f"{item.get('source_csv', '')}#{item.get('source_row', '')}",
            ]
        )
    return rows


def metric_rows(original, perturbed, factors, fitted):
    rows = []
    rels = []
    for metric in RAW_METRICS:
        fit_value = float(fitted.get(metric, 0.0))
        rel = rel_error(fit_value, perturbed[metric])
        if rel is not None and math.isfinite(rel):
            rels.append(rel)
        rows.append(
            [
                metric,
                format_metric_value(metric, original[metric]),
                fmt_percent(factors[metric]),
                format_metric_value(metric, perturbed[metric]),
                format_metric_value(metric, fit_value),
                fmt_percent(rel),
            ]
        )
    max_abs = max(abs(value) for value in rels) if rels else 0.0
    rms = math.sqrt(sum(value * value for value in rels) / len(rels)) if rels else 0.0
    return rows, max_abs, rms


def write_trial_log(path, trial, selected, repeats, original, perturbed, factors, best_record, elapsed):
    fitted = best_record.get("integer_prediction", {})
    rows, max_abs, rms = metric_rows(original, perturbed, factors, fitted)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        handle.write(f"# Trial {trial:03d}\n\n")
        handle.write("## Summary\n\n")
        handle.write(f"- elapsed_seconds: {elapsed:.3f}\n")
        handle.write(f"- fit_feasible_continuous: {best_record.get('feasible')}\n")
        handle.write(f"- fit_feasible_integer: {best_record.get('integer_feasible')}\n")
        handle.write(f"- integer_max_box_violation: {float(best_record.get('integer_max_box_violation', 0.0)):.6f}\n")
        handle.write(f"- fit_vs_perturbed_max_abs_rel_error: {max_abs:.6f}\n")
        handle.write(f"- fit_vs_perturbed_rms_rel_error: {rms:.6f}\n\n")

        handle.write("## Random Source Templates\n\n")
        handle.write(
            render_table(
                ["template", "module", "case", "random_repeat", "source", "params_json"],
                trial_template_rows(selected, repeats),
                indent="",
            )
        )
        handle.write("\n\n")

        handle.write("## Fitted Integer Templates\n\n")
        fitted_rows = fit_template_rows(best_record)
        if fitted_rows:
            handle.write(render_table(["template", "module", "case", "repeat_count", "source"], fitted_rows, indent=""))
        else:
            handle.write("No positive fitted repeat plan.\n")
        handle.write("\n\n")

        handle.write("## Metrics\n\n")
        handle.write(
            render_table(
                ["metric", "original", "perturb", "perturbed", "fitted", "fit_vs_perturbed"],
                rows,
                indent="",
            )
        )
        handle.write("\n")
    return max_abs, rms


def write_summary(output_dir, rows, args):
    logs_dir = Path(output_dir, "logs")
    csv_path = logs_dir / "summary.csv"
    json_path = logs_dir / "summary.json"
    md_path = logs_dir / "summary.md"

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()) if rows else ["trial"])
        writer.writeheader()
        writer.writerows(rows)

    json_path.write_text(
        json.dumps({"args": vars(args), "results": rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    table_rows = [
        [
            item["trial"],
            item["source_templates"],
            item["fitted_templates"],
            item["integer_feasible"],
            f"{item['integer_max_box_violation']:.6f}",
            f"{item['max_abs_rel_error'] * 100.0:.2f}%",
            f"{item['rms_rel_error'] * 100.0:.2f}%",
            f"{item['elapsed_seconds']:.2f}",
        ]
        for item in rows
    ]
    feasible_count = sum(1 for item in rows if item["integer_feasible"])
    md_lines = [
        "# Random Target Fit Experiment",
        "",
        "当前 OMP/NNLS 流程不是全搜索。本实验随机生成可表示的原始 target，给每个 raw metric 加扰动，再检查 solver 是否能拟合扰动后的 target。",
        "",
        f"- trials: {len(rows)}",
        f"- integer_feasible_count: {feasible_count}/{len(rows)}",
        f"- sample_from: {args.sample_from}",
        f"- noise: ±{args.noise * 100.0:.1f}%",
        f"- fit_steps: {args.fit_steps}",
        f"- tolerance: ±{args.tolerance * 100.0:.1f}%",
        "",
        render_table(
            [
                "trial",
                "source_N",
                "fit_N",
                "integer_feasible",
                "integer_box",
                "max_abs_err",
                "rms_err",
                "seconds",
            ],
            table_rows,
            indent="",
        ),
        "",
    ]
    md_path.write_text("\n".join(md_lines), encoding="utf-8")


def main():
    args = parse_args()
    rng = random.Random(args.seed)
    output_dir = Path(args.output_dir)
    (output_dir / "logs").mkdir(parents=True, exist_ok=True)
    (output_dir / "solver_outputs").mkdir(parents=True, exist_ok=True)

    base_config = clone_base_config()
    sampling_config = copy.deepcopy(base_config)
    if args.pareto_checks is not None:
        cleaning = dict(sampling_config.get("candidate_cleaning", {}) or {})
        cleaning["pareto_max_checks_per_module"] = int(args.pareto_checks)
        sampling_config["candidate_cleaning"] = cleaning
    if args.disable_cleaning:
        cleaning = dict(sampling_config.get("candidate_cleaning", {}) or {})
        cleaning["enabled"] = False
        sampling_config["candidate_cleaning"] = cleaning

    pool = prepare_sampling_pool(sampling_config, args)
    if len(pool) < args.max_templates:
        raise RuntimeError(f"sampling pool too small: {len(pool)} < {args.max_templates}")

    summary_rows = []
    for trial in range(1, args.trials + 1):
        source_n = rng.randint(args.min_templates, args.max_templates)
        selected = rng.sample(pool, source_n)
        repeats = [rng.randint(args.min_repeat, args.max_repeat) for _ in selected]
        original = synthesize_target(selected, repeats, sampling_config)
        perturbed, factors = perturb_target(original, rng, args.noise)

        trial_config, search_config = fit_config_for_trial(base_config, perturbed, args, trial, output_dir)
        start = time.perf_counter()
        try:
            result = run_solver(trial_config, search_config)
            best_record = result["best_record"]
            status = "ok"
            error = ""
        except Exception as exc:
            elapsed = time.perf_counter() - start
            best_record = {
                "feasible": False,
                "integer_feasible": False,
                "integer_max_box_violation": float("inf"),
                "integer_prediction": {},
                "repeat_plan_integer": [],
            }
            status = "error"
            error = str(exc)
        else:
            elapsed = time.perf_counter() - start

        max_abs, rms = write_trial_log(
            output_dir / "logs" / f"trial_{trial:03d}.md",
            trial,
            selected,
            repeats,
            original,
            perturbed,
            factors,
            best_record,
            elapsed,
        )

        row = {
            "trial": trial,
            "status": status,
            "error": error,
            "source_templates": source_n,
            "fitted_templates": len(best_record.get("repeat_plan_integer", [])),
            "continuous_feasible": bool(best_record.get("feasible")),
            "integer_feasible": bool(best_record.get("integer_feasible")),
            "integer_max_box_violation": float(best_record.get("integer_max_box_violation", float("inf"))),
            "max_abs_rel_error": max_abs,
            "rms_rel_error": rms,
            "elapsed_seconds": elapsed,
        }
        summary_rows.append(row)
        write_summary(output_dir, summary_rows, args)
        print(
            f"[{trial:03d}/{args.trials}] status={status} "
            f"integer_feasible={row['integer_feasible']} "
            f"max_abs_err={max_abs * 100.0:.2f}% "
            f"rms={rms * 100.0:.2f}% "
            f"seconds={elapsed:.2f}"
        )


if __name__ == "__main__":
    main()
