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


def format_contribution_value(value):
    if value is None:
        return "NA"
    return f"{float(value):,.6f}"


def build_validation_rows(target_metrics, predicted_metrics, validation_row):
    rows = []
    if not validation_row:
        return rows
    inline_metrics = validation_row.get("metrics") if isinstance(validation_row, dict) else None
    for metric in metric_display_order(target_metrics):
        target_value = target_metrics.get(metric)
        predicted_value = predicted_metrics.get(metric)
        measured_value = None
        if isinstance(inline_metrics, dict):
            measured_value = inline_metrics.get(metric)
        if measured_value is None and isinstance(validation_row, dict):
            measured_value = validation_row.get(metric)
        if measured_value is None and isinstance(validation_row, dict):
            measured_value = validation_row.get(f"exec::{metric}")
        if measured_value is None:
            continue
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
    for template_index, item in enumerate(best_record.get("repeat_plan_integer", []), start=1):
        coeff_rows.append(
            [
                f"T{template_index}",
                item.get("module", ""),
                item.get("case", ""),
                item.get("repeat_count", 0),
                item.get("unit_instructions", 0.0),
                f"{item.get('source_csv', '')}#{item.get('source_row', '')}",
            ]
        )
    if coeff_rows:
        lines.append(markdown_table(["template", "module", "case", "repeat_count", "unit_instructions", "source"], coeff_rows))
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

    contribution_payload = best_record.get("integer_template_contributions", {})
    contribution_templates = contribution_payload.get("templates", [])
    contribution_rows = contribution_payload.get("rows", [])
    if contribution_templates and contribution_rows:
        lines.append("## Integer Template Contributions")
        lines.append("")
        headers = ["metric", "sum"] + [item.get("template", "") for item in contribution_templates]
        table_rows = []
        for row in contribution_rows:
            metric = row.get("metric", "")
            template_values = row.get("templates", {})
            table_rows.append(
                [
                    metric,
                    format_contribution_value(row.get("sum")),
                    *[format_contribution_value(template_values.get(item.get("template", ""))) for item in contribution_templates],
                ]
            )
        lines.append(markdown_table(headers, table_rows))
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
    validation_status = validation_row.get("status") if isinstance(validation_row, dict) else None
    validation_csv = validation_row.get("csv_path") if isinstance(validation_row, dict) else None
    validation_artifact = validation_row.get("artifact_stem") if isinstance(validation_row, dict) else None
    validation_repeat_multiplier = validation_row.get("repeat_multiplier") if isinstance(validation_row, dict) else None
    validation_error = validation_row.get("error") if isinstance(validation_row, dict) else None
    if validation_status or validation_error or validation_csv:
        lines.append("## Validation Status")
        lines.append("")
        if validation_status:
            lines.append(f"- status: {validation_status}")
        if validation_artifact:
            lines.append(f"- artifact_stem: {validation_artifact}")
        if validation_repeat_multiplier is not None:
            lines.append(f"- repeat_multiplier: {validation_repeat_multiplier}")
        if validation_csv:
            lines.append(f"- csv_path: {validation_csv}")
        if validation_error:
            lines.append(f"- error: {validation_error}")
        lines.append("")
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
