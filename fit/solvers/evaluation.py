#!/usr/bin/env python3

import math
from pathlib import Path

import numpy as np

from generator.config import METRIC_KEYS
from fit.core.candidate_pool import (
    display_source_ref,
    effective_repeat_amount,
    format_metric_value,
    metric_display_order,
    predictions_from_totals,
    relative_error,
    totals_from_repeat_amounts,
)
from fit.solvers.result_types import SparseResult


EPS = 1e-12


def raw_prediction_from_coefficients(candidates, coefficients, raw_vector_metrics, config=None):
    return {
        metric: float(
            sum(
                effective_repeat_amount(candidate, metric, coeff, config)
                * candidate.unit_counts[metric]
                for coeff, candidate in zip(coefficients, candidates)
            )
        )
        for metric in raw_vector_metrics
    }


def evaluate_raw_prediction(raw_prediction, target_raw, target_metric_view, raw_vector_metrics, tolerance):
    raw_rel_errors = {}
    raw_box_violations = {}
    max_box_violation = 0.0
    rel_values = []

    for metric in raw_vector_metrics:
        target_value = target_raw[metric]
        predicted = raw_prediction[metric]
        rel = (predicted - target_value) / max(abs(target_value), 1.0)
        lower = (1.0 - tolerance) * target_value
        upper = (1.0 + tolerance) * target_value
        under = max(0.0, lower - predicted) / max(abs(target_value), 1.0)
        over = max(0.0, predicted - upper) / max(abs(target_value), 1.0)
        box_violation = max(under, over)
        raw_rel_errors[metric] = rel
        raw_box_violations[metric] = box_violation
        rel_values.append(rel * rel)
        max_box_violation = max(max_box_violation, box_violation)

    totals = {metric: 0.0 for metric in METRIC_KEYS}
    totals.update(raw_prediction)
    predictions, _ = predictions_from_totals(totals, target_metric_view)
    mean_rel_error = math.sqrt(sum(rel_values) / len(rel_values)) if rel_values else 0.0
    return totals, predictions, raw_rel_errors, raw_box_violations, max_box_violation, mean_rel_error


def aggregate_metric_errors(raw_prediction, target_raw, metrics, tolerance):
    if not metrics:
        return 0.0, 0.0

    rel_values = []
    max_box_violation = 0.0
    for metric in metrics:
        target_value = target_raw[metric]
        predicted = raw_prediction[metric]
        rel = (predicted - target_value) / max(abs(target_value), 1.0)
        lower = (1.0 - tolerance) * target_value
        upper = (1.0 + tolerance) * target_value
        under = max(0.0, lower - predicted) / max(abs(target_value), 1.0)
        over = max(0.0, predicted - upper) / max(abs(target_value), 1.0)
        max_box_violation = max(max_box_violation, max(under, over))
        rel_values.append(rel * rel)
    return max_box_violation, math.sqrt(sum(rel_values) / len(rel_values))


def evaluate_integer_repeats(subset, repeat_amounts, target_raw, target_metric_view, raw_vector_metrics, tolerance, config=None):
    prediction = totals_from_repeat_amounts(subset, repeat_amounts, config=config)
    (
        _totals,
        target_metric_prediction,
        rel_errors,
        box_violations,
        max_box_violation,
        mean_rel_error,
    ) = evaluate_raw_prediction(prediction, target_raw, target_metric_view, raw_vector_metrics, tolerance)
    active_templates = int(np.count_nonzero(np.asarray(repeat_amounts, dtype=int) > 0))
    return {
        "prediction": prediction,
        "target_metric_prediction": target_metric_prediction,
        "rel_errors": rel_errors,
        "box_violations": box_violations,
        "max_box_violation": max_box_violation,
        "mean_rel_error": mean_rel_error,
        "active_templates": active_templates,
    }


def build_sparse_result(
    indices,
    subset,
    coefficients,
    target_raw,
    target,
    raw_vector_metrics,
    primary_metrics,
    secondary_metrics,
    search_config,
    integer_repeats,
    config=None,
):
    tolerance = float(search_config.get("tolerance", 0.01))
    raw_prediction = raw_prediction_from_coefficients(subset, coefficients, raw_vector_metrics, config=config)
    totals, predictions, raw_rel_errors, raw_box_violations, max_box_violation, mean_rel_error = evaluate_raw_prediction(
        raw_prediction, target_raw, target, raw_vector_metrics, tolerance
    )
    integer_state = evaluate_integer_repeats(
        subset,
        integer_repeats,
        target_raw,
        target,
        raw_vector_metrics,
        tolerance,
        config=config,
    )

    primary_box, primary_mean = aggregate_metric_errors(raw_prediction, target_raw, primary_metrics, tolerance)
    secondary_box, secondary_mean = aggregate_metric_errors(raw_prediction, target_raw, secondary_metrics, tolerance)
    secondary_weight = float(search_config.get("secondary_metric_weight", 0.05) or 0.05)
    objective = primary_box * 1000.0 + primary_mean + secondary_weight * (secondary_box * 100.0 + secondary_mean)

    return SparseResult(
        indices=tuple(indices),
        candidates=subset,
        coefficients=np.asarray(coefficients, dtype=float),
        totals=totals,
        raw_prediction=raw_prediction,
        raw_rel_errors=raw_rel_errors,
        raw_box_violations=raw_box_violations,
        target_metrics_prediction=predictions,
        feasible=max_box_violation <= EPS,
        max_box_violation=max_box_violation,
        mean_rel_error=mean_rel_error,
        objective=objective,
        integer_repeats=np.asarray(integer_repeats, dtype=int),
        integer_prediction=integer_state["prediction"],
        integer_rel_errors=integer_state["rel_errors"],
        integer_box_violations=integer_state["box_violations"],
        integer_target_metrics_prediction=integer_state["target_metric_prediction"],
        integer_feasible=integer_state["max_box_violation"] <= EPS,
        integer_max_box_violation=integer_state["max_box_violation"],
    )


def result_sort_key(result):
    active_templates = sum(1 for value in result.coefficients if value > 0.0)
    return (
        0 if result.feasible else 1,
        result.objective,
        result.max_box_violation,
        result.mean_rel_error,
        active_templates,
    )


def render_table(headers, rows, indent="  "):
    widths = [len(str(header)) for header in headers]
    normalized = []
    for row in rows:
        text_row = [str(cell) for cell in row]
        normalized.append(text_row)
        for index, cell in enumerate(text_row):
            widths[index] = max(widths[index], len(cell))

    lines = [indent + "  " + " | ".join(text.ljust(widths[index]) for index, text in enumerate(headers))]
    lines.append(indent + "  " + "-+-".join("-" * width for width in widths))
    for row in normalized:
        lines.append(indent + "  " + " | ".join(text.ljust(widths[index]) for index, text in enumerate(row)))
    return "\n".join(lines)


def raw_rows(result, target_raw, raw_vector_metrics):
    rows = []
    for metric in raw_vector_metrics:
        target_value = target_raw[metric]
        predicted = result.raw_prediction[metric]
        delta = predicted - target_value
        rel = result.raw_rel_errors[metric]
        rows.append(
            [
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, predicted),
                format_metric_value(metric, delta),
                f"{rel * 100.0:.2f}%",
                f"{result.raw_box_violations[metric] * 100.0:.2f}%",
            ]
        )
    return rows


def contribution_rows(result):
    rows = []
    for template_index, (candidate, coefficient, integer_repeat) in enumerate(
        zip(result.candidates, result.coefficients, result.integer_repeats),
        start=1,
    ):
        if coefficient <= 0.0:
            continue
        rows.append(
            [
                f"T{template_index}",
                f"{candidate.module}:{candidate.case}",
                f"{coefficient:.6f}",
                str(int(integer_repeat)),
                f"{candidate.unit_instructions:.4f}",
                display_source_ref(candidate),
            ]
        )
    return rows


def format_contribution_value(value):
    if value is None:
        return "NA"
    return f"{float(value):,.6f}"


def integer_contribution_payload(result, raw_vector_metrics, config=None):
    templates = []
    rows = []
    active_templates = []
    for template_index, (candidate, integer_repeat) in enumerate(
        zip(result.candidates, result.integer_repeats),
        start=1,
    ):
        if int(integer_repeat) <= 0:
            continue
        active_templates.append((template_index, candidate, int(integer_repeat)))
        templates.append(
            {
                "template": f"T{template_index}",
                "module": candidate.module,
                "case": candidate.case,
                "repeat_count": int(integer_repeat),
                "source_csv": Path(candidate.source_csv).name,
                "source_row": candidate.source_row,
            }
        )

    for metric in raw_vector_metrics:
        entry = {"metric": metric, "sum": 0.0, "templates": {}}
        for template_index, candidate, integer_repeat in active_templates:
            contribution = effective_repeat_amount(candidate, metric, integer_repeat, config) * candidate.unit_counts[metric]
            entry["templates"][f"T{template_index}"] = contribution
            entry["sum"] += contribution
        rows.append(entry)
    return {"templates": templates, "rows": rows}


def result_json_record(rank, result, target_raw, target, raw_vector_metrics, config=None):
    return {
        "rank": rank,
        "feasible": bool(result.feasible),
        "max_box_violation": float(result.max_box_violation),
        "mean_rel_error": float(result.mean_rel_error),
        "objective": float(result.objective),
        "selected_templates": sum(1 for value in result.coefficients if value > 0.0),
        "coefficients": [
            {
                "module": candidate.module,
                "case": candidate.case,
                "coefficient": float(coefficient),
                "repeat_count": int(integer_repeat),
                "unit_instructions": candidate.unit_instructions,
                "source_csv": Path(candidate.source_csv).name,
                "source_row": candidate.source_row,
            }
            for candidate, coefficient, integer_repeat in zip(result.candidates, result.coefficients, result.integer_repeats)
            if coefficient > 0.0
        ],
        "raw_target": target_raw,
        "raw_prediction": result.raw_prediction,
        "raw_rel_errors": result.raw_rel_errors,
        "repeat_plan_integer": [
            {
                "module": candidate.module,
                "case": candidate.case,
                "repeat_count": int(integer_repeat),
                "unit_instructions": candidate.unit_instructions,
                "source_csv": Path(candidate.source_csv).name,
                "source_row": candidate.source_row,
            }
            for candidate, integer_repeat in zip(result.candidates, result.integer_repeats)
            if integer_repeat > 0
        ],
        "integer_prediction": result.integer_prediction,
        "integer_rel_errors": result.integer_rel_errors,
        "integer_box_violation": result.integer_box_violations,
        "integer_target_metric_prediction": result.integer_target_metrics_prediction,
        "integer_feasible": bool(result.integer_feasible),
        "integer_max_box_violation": float(result.integer_max_box_violation),
        "integer_template_contributions": integer_contribution_payload(result, raw_vector_metrics, config=config),
        "target_metric_prediction": result.target_metrics_prediction,
        "target_metrics": target,
    }


def validation_table_rows(best_record, validation_summary):
    rows = []
    metrics = validation_summary.get("metrics", {})
    for metric in metric_display_order(best_record.get("target_metrics", {})):
        if metric not in metrics:
            continue
        target_value = best_record["target_metrics"].get(metric)
        predicted_value = best_record.get("integer_target_metric_prediction", {}).get(metric)
        measured_value = metrics.get(metric)
        rel = relative_error(target_value, measured_value)
        rows.append(
            [
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, predicted_value),
                format_metric_value(metric, measured_value),
                "NA" if rel is None else f"{rel * 100.0:.2f}%",
            ]
        )
    return rows
