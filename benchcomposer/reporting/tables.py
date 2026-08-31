from __future__ import annotations

from dataclasses import fields

from benchcomposer.domain.data import data_family
from benchcomposer.domain.metrics import DERIVED_METRIC_ORDER, calculate_derived_metrics


def run_rows(result):
    rows = []
    for metric, value in result.raw_counts.values.items():
        rows.append({"metric": metric, "kind": "raw", "value": value})
    for metric, value in result.derived_metrics.values.items():
        rows.append({"metric": metric, "kind": "derived", "value": value})
    return ("metric", "kind", "value"), tuple(rows)


def library_rows(result):
    headers = (
        "candidate_id", "template_id", "benchmark_id", "completed_iterations", "data_family",
        *result.candidate_library.canonical_events,
        *DERIVED_METRIC_ORDER,
    )
    rows = []
    for candidate in result.candidate_library.candidates:
        values = candidate.observed_raw_counts.values
        derived = calculate_derived_metrics(values)
        row = {
            "candidate_id": candidate.candidate_id,
            "template_id": candidate.module.template_id,
            "benchmark_id": candidate.benchmark_id,
            "completed_iterations": candidate.completed_iterations,
            "data_family": "none" if candidate.module.data is None else data_family(candidate.module.data),
        }
        row.update(values)
        row.update(derived)
        rows.append(row)
    return headers, tuple(rows)


def fit_tables(result):
    solution_rows = []
    metric_rows = []
    contribution_rows = []
    for rank, solution in enumerate(result.computation.solutions):
        solution_rows.append(
            {
                "solution_rank": rank,
                "algorithm": result.computation.search.algorithm,
                "objective_mode": result.computation.search.objective_mode,
                "feasible": solution.feasible,
                "objective": solution.objective,
                "solver_objective": solution.solver_objective,
                "mip_gap": solution.mip_gap,
                "dual_bound": solution.dual_bound,
                "max_hard_violation": solution.max_hard_violation,
                "mean_relative_error": solution.mean_relative_error,
                "candidate_count": len(solution.candidates),
            }
        )
        for metric, target in result.computation.target_raw.items():
            metric_rows.append(
                {
                    "solution_rank": rank,
                    "metric": metric,
                    "target": target,
                    "prediction": solution.raw_prediction[metric],
                    "relative_error": solution.raw_relative_errors[metric],
                    "raw_box_violation": solution.raw_box_violations[metric],
                }
            )
        for source_index, candidate, repeat in zip(
            solution.candidate_indices, solution.candidates, solution.repeats
        ):
            contribution_rows.append(
                {
                    "solution_rank": rank,
                    "source_index": source_index,
                    "case_id": candidate.candidate_id,
                    "template_id": candidate.module.template_id,
                    "repeat": repeat,
                    "unit_instructions": candidate.unit_instructions,
                }
            )
    return (
        (("solution_rank", "algorithm", "objective_mode", "feasible", "objective", "solver_objective", "mip_gap", "dual_bound", "max_hard_violation", "mean_relative_error", "candidate_count"), tuple(solution_rows)),
        (("solution_rank", "metric", "target", "prediction", "relative_error", "raw_box_violation"), tuple(metric_rows)),
        (("solution_rank", "source_index", "case_id", "template_id", "repeat", "unit_instructions"), tuple(contribution_rows)),
    )


def validation_rows(result):
    headers = ("metric", "target", "predicted", "measured", "measured_relative_error")
    return headers, tuple(
        {
            "metric": item.metric,
            "target": item.target,
            "predicted": item.predicted,
            "measured": item.measured,
            "measured_relative_error": item.measured_relative_error,
        }
        for item in result.comparisons
    )


def linearity_rows(result):
    rows = []
    for case in result.cases:
        for combined in case.combined_results:
            order = ",".join(str(index) for index in combined.module_order)
            for item in combined.comparisons:
                rows.append(
                    {
                        "combination_id": case.combination_id,
                        "module_order": order,
                        "metric": item.metric,
                        "expected": item.expected,
                        "observed": item.observed,
                        "relative_error": item.relative_error,
                    }
                )
    return ("combination_id", "module_order", "metric", "expected", "observed", "relative_error"), tuple(rows)


def analysis_tables(result):
    clusters = tuple(
        {
            "cluster_id": item.cluster_id,
            "template_id": item.template_id,
            "representative_id": item.representative_id,
            "candidate_count": len(item.candidate_ids),
            "candidate_ids": ";".join(item.candidate_ids),
        }
        for item in result.clusters
    )
    family = tuple({field.name: getattr(item, field.name) for field in fields(item)} for item in result.family_summary)
    coverage = tuple({field.name: getattr(item, field.name) for field in fields(item)} for item in result.dimension_coverage)
    residual = tuple({field.name: getattr(item, field.name) for field in fields(item)} for item in result.target_residuals)
    return (
        (("cluster_id", "template_id", "representative_id", "candidate_count", "candidate_ids"), clusters),
        (("template_id", "metric", "candidate_count", "minimum_per_instruction", "median_per_instruction", "maximum_per_instruction"), family),
        (("metric", "minimum_per_instruction", "median_per_instruction", "maximum_per_instruction", "target_per_instruction", "target_in_range"), coverage),
        (("metric", "target_per_instruction", "nearest_candidate_id", "nearest_per_instruction", "absolute_residual", "relative_residual"), residual),
    )
