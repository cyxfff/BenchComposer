#!/usr/bin/env python3

from pathlib import Path

from fit.core.candidate_pool import format_metric_value, metric_display_order, relative_error


def markdown_table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
    return "\n".join(lines)


def build_validation_rows(target_metrics, predicted_metrics, validation_row):
    rows = []
    if not validation_row:
        return rows
    for metric in metric_display_order(target_metrics):
        if metric not in validation_row:
            continue
        target_value = target_metrics.get(metric)
        predicted_value = predicted_metrics.get(metric)
        measured_value = validation_row.get(metric)
        rows.append(
            [
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, predicted_value),
                format_metric_value(metric, measured_value),
                "NA" if measured_value is None else f"{relative_error(target_value, measured_value) * 100.0:.2f}%",
            ]
        )
    return rows


def build_fit_report(best_record, solver_config, report_title, validation_row=None):
    lines = [f"# {report_title}", ""]

    config = solver_config or {}
    lines.append("## Summary")
    lines.append("")
    lines.append(
        f"- candidate_pool_size: {config.get('candidate_pool_size', 'NA')} "
        f"(before prefilter: {config.get('candidate_pool_size_before_prefilter', 'NA')})"
    )
    lines.append(f"- max_templates: {config.get('max_templates', 'NA')}")
    lines.append(f"- tolerance: {config.get('tolerance', 'NA')}")
    lines.append(f"- feasible: {best_record.get('feasible')}")
    lines.append(f"- integer_feasible: {best_record.get('integer_feasible')}")
    lines.append(f"- max_box_violation: {best_record.get('max_box_violation'):.6f}")
    lines.append(f"- integer_max_box_violation: {best_record.get('integer_max_box_violation'):.6f}")
    lines.append(f"- mean_rel_error: {best_record.get('mean_rel_error'):.6f}")
    lines.append("")

    lines.append("## Selected Templates")
    lines.append("")
    coeff_rows = []
    for item in best_record.get("repeat_plan_integer", []):
        coeff_rows.append(
            [
                item.get("module", ""),
                item.get("case", ""),
                item.get("repeat_count", 0),
                item.get("unit_instructions", 0.0),
                f"{item.get('source_csv', '')}#{item.get('source_row', '')}",
            ]
        )
    if coeff_rows:
        lines.append(markdown_table(["module", "case", "repeat_count", "unit_instructions", "source"], coeff_rows))
    else:
        lines.append("No positive repeat plan found.")
    lines.append("")

    raw_target = best_record.get("raw_target", {})
    raw_prediction = best_record.get("raw_prediction", {})
    integer_prediction = best_record.get("integer_prediction", {})
    raw_rel_errors = best_record.get("raw_rel_errors", {})
    integer_box = best_record.get("integer_box_violation", {})

    lines.append("## Raw Metrics")
    lines.append("")
    raw_rows = []
    for metric, target_value in raw_target.items():
        raw_rows.append(
            [
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, raw_prediction.get(metric)),
                format_metric_value(metric, integer_prediction.get(metric)),
                f"{raw_rel_errors.get(metric, 0.0) * 100.0:.2f}%",
                f"{integer_box.get(metric, 0.0) * 100.0:.2f}%",
            ]
        )
    lines.append(
        markdown_table(
            ["metric", "target", "continuous_pred", "integer_pred", "continuous_rel_err", "integer_box_violation"],
            raw_rows,
        )
    )
    lines.append("")

    target_metrics = best_record.get("target_metrics", {})
    predicted_metrics = best_record.get("integer_target_metric_prediction", {})
    if target_metrics:
        lines.append("## Target Metrics")
        lines.append("")
        derived_rows = []
        for metric in metric_display_order(target_metrics):
            target_value = target_metrics.get(metric)
            predicted_value = predicted_metrics.get(metric)
            rel = relative_error(target_value, predicted_value)
            derived_rows.append(
                [
                    metric,
                    format_metric_value(metric, target_value),
                    format_metric_value(metric, predicted_value),
                    "NA" if rel is None else f"{rel * 100.0:.2f}%",
                ]
            )
        lines.append(markdown_table(["metric", "target", "integer_pred", "rel_err"], derived_rows))
        lines.append("")

    validation_rows = build_validation_rows(target_metrics, predicted_metrics, validation_row)
    if validation_rows:
        lines.append("## Validation Run")
        lines.append("")
        lines.append(
            markdown_table(
                ["metric", "target", "integer_pred", "measured", "measured_rel_err"],
                validation_rows,
            )
        )
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def write_fit_report(path, best_record, solver_config, report_title, validation_row=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        build_fit_report(
            best_record=best_record,
            solver_config=solver_config,
            report_title=report_title,
            validation_row=validation_row,
        ),
        encoding="utf-8",
    )
