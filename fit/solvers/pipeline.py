#!/usr/bin/env python3

import json
from pathlib import Path

from fit.core.candidate_cleaning import clean_candidates
from fit.core.candidate_pool import ensure_target, format_metric_value, load_candidates, normalized_metric_name_set
from fit.core.target import build_target_raw_counts, resolve_metric_partition
from fit.reporting.report_builder import write_fit_report
from fit.solvers.evaluation import (
    contribution_rows,
    raw_rows,
    render_table,
    result_json_record,
    result_sort_key,
    validation_table_rows,
)
from fit.solvers.sparse_regression import orthogonal_matching_pursuit
from fit.validation.validate_fitted_bench import validate_plan_record


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def maybe_validate_best_record(best_record, config):
    validation_config = config.get("validation_config", {}) or {}
    if not validation_config.get("run_on_best"):
        return None

    artifact_stem = validation_config.get("artifact_stem", "fitted_validate")
    csv_path = validation_config.get("validation_csv", "output/fitted_bench_validation.csv")
    try:
        validation = validate_plan_record(
            best_record,
            csv_out=PROJECT_ROOT / csv_path,
            artifact_stem=artifact_stem,
        )
    except Exception as exc:
        return {
            "status": "error",
            "artifact_stem": artifact_stem,
            "csv_path": str(PROJECT_ROOT / csv_path),
            "error": str(exc),
        }
    return validation["summary"]


def _write_log(path, results, target_raw, raw_vector_metrics, primary_metrics, secondary_metrics, cleaning_stats, search_config):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        handle.write("== Raw Count Sparse Solver ==\n")
        handle.write("strategy=cleaned_omp_nnls_integer\n")
        handle.write(f"candidate_pool_size_before_cleaning={cleaning_stats.input_count}\n")
        handle.write(f"candidate_pool_size_valid={cleaning_stats.valid_count}\n")
        handle.write(f"candidate_pool_size={cleaning_stats.output_count}\n")
        handle.write(f"dominated_removed={cleaning_stats.dominated_removed}\n")
        handle.write(f"clustered_removed={cleaning_stats.clustered_removed}\n")
        handle.write(f"primary_metrics={','.join(primary_metrics)}\n")
        handle.write(f"secondary_metrics={','.join(secondary_metrics)}\n")
        handle.write(f"max_templates={search_config.get('max_templates')}\n")
        handle.write(f"tolerance={float(search_config.get('tolerance', 0.01)):.2%}\n\n")

        handle.write("== Raw Target Counts ==\n")
        handle.write(render_table(["metric", "target"], [[metric, format_metric_value(metric, value)] for metric, value in target_raw.items()]))
        handle.write("\n\n")

        handle.write("== Candidate Cleaning By Module ==\n")
        modules = sorted(set(cleaning_stats.by_module_before) | set(cleaning_stats.by_module_after))
        handle.write(
            render_table(
                ["module", "before", "after"],
                [[module, cleaning_stats.by_module_before.get(module, 0), cleaning_stats.by_module_after.get(module, 0)] for module in modules],
            )
        )
        handle.write("\n\n")

        handle.write("== Best Results ==\n")
        for rank, result in enumerate(results, start=1):
            handle.write(
                f"[{rank}] feasible={result.feasible} integer_feasible={result.integer_feasible} "
                f"max_box_violation={result.max_box_violation:.6f} "
                f"integer_max_box_violation={result.integer_max_box_violation:.6f} "
                f"mean_rel_error={result.mean_rel_error:.6f} objective={result.objective:.6f}\n"
            )
            handle.write(
                render_table(
                    ["template", "module", "coefficient", "repeat_count", "unit_instructions", "source"],
                    contribution_rows(result),
                )
            )
            handle.write("\ncontinuous_prediction:\n")
            handle.write(render_table(["metric", "target", "pred", "delta", "rel_err", "box_violation"], raw_rows(result, target_raw, raw_vector_metrics)))
            handle.write("\n\n")


def run_solver(config, search_config):
    config = dict(config)
    config["search_config"] = dict(search_config)

    target = ensure_target(config)
    ignored = normalized_metric_name_set(config.get("ignored_metrics", []))
    if ignored:
        target = {metric: value for metric, value in target.items() if metric not in ignored}

    target_raw = build_target_raw_counts(target, float(config["fit_total_instructions"]), config=config)
    raw_vector_metrics = list(target_raw.keys())
    primary_metrics, secondary_metrics = resolve_metric_partition(raw_vector_metrics, target_raw, config=config)

    all_candidates = load_candidates(config)
    cleaned_candidates, _original_indices, cleaning_stats = clean_candidates(
        all_candidates,
        raw_vector_metrics,
        target_raw,
        primary_metrics,
        secondary_metrics,
        config=config,
    )

    results = orthogonal_matching_pursuit(
        cleaned_candidates,
        raw_vector_metrics,
        target_raw,
        target,
        primary_metrics,
        secondary_metrics,
        search_config,
        config=config,
    )
    if not results:
        raise RuntimeError("sparse solver produced no candidate result after cleaning")

    results.sort(key=result_sort_key)
    top_k = int(search_config.get("top_k", 50) or 50)
    results = results[:top_k]
    best = results[0]

    log_path = PROJECT_ROOT / search_config["log_path"]
    result_json_path = PROJECT_ROOT / search_config["result_json"]
    best_json_path = PROJECT_ROOT / search_config["best_result_json"]
    result_json_path.parent.mkdir(parents=True, exist_ok=True)
    best_json_path.parent.mkdir(parents=True, exist_ok=True)

    best_record = result_json_record(1, best, target_raw, target, raw_vector_metrics, config=config)
    validation_summary = maybe_validate_best_record(best_record, config)
    if validation_summary:
        best_record["validation"] = validation_summary

    payload_config = {
        "strategy": "cleaned_omp_nnls_integer",
        "candidate_pool_size_before_cleaning": cleaning_stats.input_count,
        "candidate_pool_size_valid": cleaning_stats.valid_count,
        "candidate_pool_size": cleaning_stats.output_count,
        "dominated_removed": cleaning_stats.dominated_removed,
        "clustered_removed": cleaning_stats.clustered_removed,
        "primary_metrics": primary_metrics,
        "secondary_metrics": secondary_metrics,
        "max_templates": search_config.get("max_templates"),
        "tolerance": search_config.get("tolerance"),
    }
    payload = {
        "config": payload_config,
        "results": [
            result_json_record(rank, result, target_raw, target, raw_vector_metrics, config=config)
            for rank, result in enumerate(results, start=1)
        ],
    }

    _write_log(log_path, results, target_raw, raw_vector_metrics, primary_metrics, secondary_metrics, cleaning_stats, search_config)
    result_json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    best_json_path.write_text(json.dumps({"best_result": best_record, "config": payload_config}, ensure_ascii=False, indent=2), encoding="utf-8")

    if result_json_path.name == "raw_count_sparse_solver_results.json":
        report_path = result_json_path.with_name("raw_count_sparse_solver_report.md")
    else:
        report_path = result_json_path.with_suffix(".md")
    write_fit_report(
        path=report_path,
        best_record=best_record,
        solver_config=payload_config,
        report_title="Raw Count Sparse Solver Report",
        validation_row=validation_summary,
    )

    if validation_summary:
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write("== Validation ==\n")
            handle.write(f"status={validation_summary.get('status', 'unknown')}\n")
            handle.write(f"artifact_stem={validation_summary.get('artifact_stem', '')}\n")
            handle.write(f"csv_path={validation_summary.get('csv_path', '')}\n")
            if validation_summary.get("error"):
                handle.write(f"error={validation_summary['error']}\n")
            else:
                handle.write(
                    render_table(
                        ["metric", "target", "integer_pred", "measured", "measured_rel_err"],
                        validation_table_rows(best_record, validation_summary),
                    )
                )
                handle.write("\n")

    return {
        "log_path": log_path,
        "result_json_path": result_json_path,
        "best_json_path": best_json_path,
        "report_path": report_path,
        "best_record": best_record,
        "config": payload_config,
    }
