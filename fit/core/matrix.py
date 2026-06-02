#!/usr/bin/env python3

import numpy as np

from fit.core.candidate_pool import effective_repeat_amount
from fit.core.target import metric_target_mpki


def metric_weight(metric, primary_metrics, secondary_metrics, config, target_raw):
    weights = (config or {}).get("metric_weights", {}) or {}
    if metric in weights:
        return float(weights[metric])

    if metric in set(primary_metrics):
        base = 1.0
    elif metric in set(secondary_metrics):
        base = float((config or {}).get("search_config", {}).get("secondary_metric_weight", 0.05) or 0.05)
    else:
        base = 0.25

    floor = float((config or {}).get("count_scale_mpki_threshold", 0.5))
    if metric != "instructions:u" and metric_target_mpki(metric, target_raw) < floor:
        base *= 0.25
    return base


def build_weighted_system(candidates, metrics, target_raw, primary_metrics, secondary_metrics, config=None):
    weights = np.array(
        [metric_weight(metric, primary_metrics, secondary_metrics, config or {}, target_raw) for metric in metrics],
        dtype=float,
    )
    denominators = np.array([max(abs(float(target_raw[metric])), 1.0) for metric in metrics], dtype=float)
    y_raw = np.array([float(target_raw[metric]) for metric in metrics], dtype=float)
    y = y_raw / denominators * weights

    columns = []
    for candidate in candidates:
        values = [
            effective_repeat_amount(candidate, metric, 1.0, config)
            * float(candidate.unit_counts.get(metric, 0.0))
            for metric in metrics
        ]
        columns.append(np.array(values, dtype=float) / denominators * weights)
    A = np.column_stack(columns) if columns else np.zeros((len(metrics), 0), dtype=float)
    return A, y


def raw_matrix(candidates, metrics, config=None):
    columns = []
    for candidate in candidates:
        columns.append(
            np.array(
                [
                    effective_repeat_amount(candidate, metric, 1.0, config)
                    * float(candidate.unit_counts.get(metric, 0.0))
                    for metric in metrics
                ],
                dtype=float,
            )
        )
    return np.column_stack(columns) if columns else np.zeros((len(metrics), 0), dtype=float)
