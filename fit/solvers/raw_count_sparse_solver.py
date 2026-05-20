#!/usr/bin/env python3

import argparse
import json
import math
import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import METRIC_KEYS
from fit.core.candidate_pool import (
    MISS_RATE_SPECS,
    RAW_METRIC_SET,
    TARGET_KEY_ALIASES,
    display_source_ref,
    effective_repeat_amount,
    ensure_target,
    format_metric_value,
    load_candidates,
    metric_display_order,
    resolve_repeat_scaled_metric_set,
    normalized_metric_name_set,
    predictions_from_totals,
    relative_error,
    totals_from_repeat_amounts,
)
from fit.reporting.report_builder import write_fit_report
from fit.settings.fit_config import FIT_CONFIG
from fit.validation.validate_fitted_bench import validate_plan_record


EPS = 1e-12
# Candidate raw-count dimensions. The active solve vector is selected from
# this list by the target: old I-side-only targets stay 11-D, while targets
# that include D-cache / D-TLB / LLC metrics automatically become wider.
DEFAULT_RAW_VECTOR_METRICS = [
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
RAW_VECTOR_METRICS = list(DEFAULT_RAW_VECTOR_METRICS)
PRIMARY_RAW_METRICS = []
SECONDARY_RAW_METRICS = []


# Loaded from fit/settings/fit_config.json; populated in main() before use.
SEARCH_CONFIG = dict(FIT_CONFIG.get("search_config", {
    "max_templates": 100,
    "seed_beam": 96,
    "beam_size": 128,
    "expand_per_state": 48,
    "max_nnls_iter": 8000,
    "tolerance": 0.01,
    "top_k": 50,
    "parallel_workers": 128,
    "parallel_batch_size": 16,
    "prefilter_top_candidates": 0,
    "prefilter_keep_per_module": 0,
    "continue_after_feasible_depths": 0,
    "integer_refine_steps": 0,
    "integer_compress_steps": 64,
    "integer_compress_box_slack": 1e-4,
    "integer_compress_mean_slack": 1e-4,
    "log_path": "output/raw_count_sparse_solver.log",
    "result_json": "output/raw_count_sparse_solver_results.json",
    "best_result_json": "output/raw_count_sparse_solver_best.json",
}))


def parse_args():
    parser = argparse.ArgumentParser(description="Sparse search in target-selected raw count space.")
    parser.add_argument("--max-templates", type=int, default=SEARCH_CONFIG["max_templates"])
    parser.add_argument("--seed-beam", type=int, default=SEARCH_CONFIG["seed_beam"])
    parser.add_argument("--beam-size", type=int, default=SEARCH_CONFIG["beam_size"])
    parser.add_argument("--expand-per-state", type=int, default=SEARCH_CONFIG["expand_per_state"])
    parser.add_argument("--max-nnls-iter", type=int, default=SEARCH_CONFIG["max_nnls_iter"])
    parser.add_argument("--tolerance", type=float, default=SEARCH_CONFIG["tolerance"])
    parser.add_argument("--top-k", type=int, default=SEARCH_CONFIG["top_k"])
    parser.add_argument("--parallel-workers", type=int, default=SEARCH_CONFIG["parallel_workers"])
    parser.add_argument("--parallel-batch-size", type=int, default=SEARCH_CONFIG["parallel_batch_size"])
    parser.add_argument(
        "--stable-low-mpki-threshold",
        type=float,
        default=None,
        help="Override FIT_CONFIG['stable_low_mpki_threshold'] for repeat count stability behavior.",
    )
    return parser.parse_args()


@dataclass
class SparseResult:
    indices: tuple
    candidates: list
    coefficients: np.ndarray
    totals: dict
    raw_prediction: dict
    raw_rel_errors: dict
    raw_box_violations: dict
    target_metrics_prediction: dict
    feasible: bool
    max_box_violation: float
    mean_rel_error: float
    objective: float
    integer_repeats: np.ndarray
    integer_prediction: dict
    integer_rel_errors: dict
    integer_box_violations: dict
    integer_target_metrics_prediction: dict
    integer_feasible: bool
    integer_max_box_violation: float


_WORKER_CANDIDATES = None
_WORKER_TARGET_RAW = None
_WORKER_TARGET = None
_WORKER_CONFIG = None


def _init_worker(candidates, target_raw, target, config=None):
    global _WORKER_CANDIDATES, _WORKER_TARGET_RAW, _WORKER_TARGET, _WORKER_CONFIG
    _WORKER_CANDIDATES = candidates
    _WORKER_TARGET_RAW = target_raw
    _WORKER_TARGET = target
    _WORKER_CONFIG = config


def raw_metric_to_mpki(raw_key):
    if raw_key == "instructions:u":
        return None
    if not raw_key.endswith(":u"):
        return None
    return raw_key[: -len(":u")] + "_mpki"


def derive_target_raw_counts(target, fit_total_instructions):
    if "ipc" in target:
        raise ValueError(
            "raw_count_sparse_solver only supports raw-count dimensions; "
            "remove 'ipc' from FIT_CONFIG['target'] for this solver."
        )

    counts = {"instructions:u": float(target.get("instructions:u", fit_total_instructions))}

    for metric, value in target.items():
        canonical = TARGET_KEY_ALIASES.get(metric, metric)
        if canonical in RAW_METRIC_SET:
            counts[canonical] = float(value)
            continue
        if canonical.endswith("_mpki"):
            raw_key = canonical[: -len("_mpki")] + ":u"
            if raw_key in RAW_METRIC_SET and raw_key != "instructions:u":
                counts[raw_key] = float(value) * counts["instructions:u"] / 1000.0

    changed = True
    while changed:
        changed = False
        for rate_metric, (numerator_key, denominator_key) in MISS_RATE_SPECS.items():
            if rate_metric not in target:
                continue
            rate_value = float(target[rate_metric])
            numerator = counts.get(numerator_key)
            denominator = counts.get(denominator_key)
            if numerator is None and denominator is not None:
                counts[numerator_key] = denominator * rate_value
                changed = True
            elif denominator is None and numerator is not None and rate_value > EPS:
                counts[denominator_key] = numerator / rate_value
                changed = True

    return counts


def resolve_raw_vector_metrics(config, target_counts):
    configured = config.get("raw_vector_metrics", "auto")
    if configured in (None, "", "auto"):
        metrics = [metric for metric in DEFAULT_RAW_VECTOR_METRICS if metric in target_counts]
    elif configured == "all":
        metrics = list(DEFAULT_RAW_VECTOR_METRICS)
    else:
        metrics = [TARGET_KEY_ALIASES.get(metric, metric) for metric in configured]

    if "instructions:u" not in metrics:
        metrics.insert(0, "instructions:u")

    unknown = [metric for metric in metrics if metric not in RAW_METRIC_SET and metric != "instructions:u"]
    if unknown:
        raise ValueError(f"raw_vector_metrics contains unsupported raw events: {unknown}")
    return metrics


def build_target_raw_counts(target, fit_total_instructions, config=None):
    counts = derive_target_raw_counts(target, fit_total_instructions)
    raw_vector_metrics = resolve_raw_vector_metrics(config or {}, counts)

    missing = [metric for metric in raw_vector_metrics if metric not in counts]
    if missing:
        raise ValueError(
            "unable to derive all raw target counts from FIT_CONFIG['target']; "
            f"missing={missing}"
        )
    return {metric: counts[metric] for metric in raw_vector_metrics}


def metric_target_mpki(metric, target_raw):
    if metric == "instructions:u":
        return float("inf")
    instructions = max(float(target_raw.get("instructions:u", 0.0)), 1.0)
    return float(target_raw.get(metric, 0.0)) / instructions * 1000.0


def metric_scales_with_repeat(metric, target_raw, config=None):
    threshold = float((config or {}).get("count_scale_mpki_threshold", 0.5))
    return metric == "instructions:u" or metric_target_mpki(metric, target_raw) >= threshold


def resolve_metric_partition(target_raw, config=None):
    config = config or {}
    configured_primary = config.get("primary_metrics", "auto")
    configured_secondary = config.get("secondary_metrics", "auto")
    threshold = float(config.get("primary_count_mpki_threshold", config.get("count_scale_mpki_threshold", 0.5)))

    if configured_primary in (None, "", "auto"):
        primary = [
            metric
            for metric in RAW_VECTOR_METRICS
            if metric == "instructions:u" or metric_target_mpki(metric, target_raw) >= threshold
        ]
    else:
        primary_set = {TARGET_KEY_ALIASES.get(metric, metric) for metric in configured_primary}
        primary = [metric for metric in RAW_VECTOR_METRICS if metric in primary_set]

    if "instructions:u" not in primary:
        primary.insert(0, "instructions:u")

    if configured_secondary in (None, "", "auto"):
        secondary = [metric for metric in RAW_VECTOR_METRICS if metric not in set(primary)]
    else:
        secondary_set = {TARGET_KEY_ALIASES.get(metric, metric) for metric in configured_secondary}
        secondary = [metric for metric in RAW_VECTOR_METRICS if metric in secondary_set and metric not in set(primary)]

    if not primary:
        primary = list(RAW_VECTOR_METRICS)
        secondary = []
    return primary, secondary


def _normalized_target_and_denominators(target_raw, metrics=None):
    metrics = metrics or RAW_VECTOR_METRICS
    target_vec = np.array([target_raw[metric] for metric in metrics], dtype=float)
    denominators = np.maximum(np.abs(target_vec), 1.0)
    return target_vec / denominators, denominators


def single_candidate_seed_residual(candidate, normalized_target, denominators, metrics=None):
    metrics = metrics or RAW_VECTOR_METRICS
    column = np.array([candidate.unit_counts[metric] for metric in metrics], dtype=float) / denominators
    column_norm_sq = float(column @ column)
    if not np.isfinite(column_norm_sq) or column_norm_sq <= EPS:
        return float("inf")

    alpha = max(float(column @ normalized_target) / column_norm_sq, 0.0)
    prediction = alpha * column
    residual = float(np.linalg.norm(prediction - normalized_target))
    overshoot = float(np.maximum(prediction - normalized_target, 0.0).sum())
    return residual + 0.25 * overshoot


def prefilter_candidates(candidates, target_raw, config=None):
    top_n = int(SEARCH_CONFIG.get("prefilter_top_candidates", 0) or 0)
    keep_per_module = int(SEARCH_CONFIG.get("prefilter_keep_per_module", 0) or 0)
    if top_n <= 0 or top_n >= len(candidates):
        return candidates

    metrics = [
        metric
        for metric in (PRIMARY_RAW_METRICS or RAW_VECTOR_METRICS)
        if metric_scales_with_repeat(metric, target_raw, config=config or FIT_CONFIG)
    ]
    if "instructions:u" not in metrics:
        metrics.insert(0, "instructions:u")
    normalized_target, denominators = _normalized_target_and_denominators(target_raw, metrics=metrics)
    scored = []
    for index, candidate in enumerate(candidates):
        residual = single_candidate_seed_residual(candidate, normalized_target, denominators, metrics=metrics)
        scored.append((residual, index, candidate.module))
    scored.sort(key=lambda item: (item[0], item[1]))

    selected_rows = scored[:top_n]
    selected = {index for _score, index, _module in selected_rows}
    if keep_per_module > 0:
        per_module_counts = {}
        selected_modules = set()
        for _score, index, module in selected_rows:
            per_module_counts[module] = per_module_counts.get(module, 0) + 1
            selected_modules.add(module)
        for _score, index, module in scored:
            if index in selected or module not in selected_modules:
                continue
            count = per_module_counts.get(module, 0)
            if count >= keep_per_module:
                continue
            selected.add(index)
            per_module_counts[module] = count + 1

    selected_indices = sorted(selected)
    return [candidates[index] for index in selected_indices]


def weighted_nnls(A, y, max_iter, warm_start=None):
    if A.size == 0:
        return np.zeros(0, dtype=float)

    n = A.shape[1]
    if warm_start is None or len(warm_start) != n:
        x = np.zeros(n, dtype=float)
    else:
        x = np.maximum(np.asarray(warm_start, dtype=float), 0.0)

    gram = A.T @ A
    rhs = A.T @ y
    step_denom = np.linalg.norm(gram, ord=2)
    if not np.isfinite(step_denom) or step_denom <= EPS:
        step_denom = 1.0
    step = 1.0 / step_denom

    for _ in range(max_iter):
        grad = gram @ x - rhs
        next_x = np.maximum(x - step * grad, 0.0)
        if np.linalg.norm(next_x - x) <= 1e-9 * max(1.0, np.linalg.norm(x)):
            x = next_x
            break
        x = next_x

    x[x < 1e-10] = 0.0
    active = np.flatnonzero(x > 0.0)
    if 0 < len(active) < n:
        reduced = weighted_nnls(A[:, active], y, max_iter=max_iter // 2, warm_start=x[active])
        full = np.zeros(n, dtype=float)
        full[active] = reduced
        full[full < 1e-10] = 0.0
        return full
    return x


def raw_prediction_from_coefficients(candidates, coefficients, config=None):
    return {
        metric: float(
            sum(
                effective_repeat_amount(candidate, metric, coeff, config)
                * candidate.unit_counts[metric]
                for coeff, candidate in zip(coefficients, candidates)
            )
        )
        for metric in RAW_VECTOR_METRICS
    }


def integer_prediction_from_repeats(candidates, repeat_amounts, config=None):
    return totals_from_repeat_amounts(candidates, repeat_amounts, config=config)


def evaluate_raw_prediction(raw_prediction, target_raw, target_metric_view):
    raw_rel_errors = {}
    raw_box_violations = {}
    tolerance = float(SEARCH_CONFIG["tolerance"])
    max_box_violation = 0.0
    rel_values = []

    for metric in RAW_VECTOR_METRICS:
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
        if box_violation > max_box_violation:
            max_box_violation = box_violation

    totals = {metric: 0.0 for metric in METRIC_KEYS}
    totals.update(raw_prediction)
    predictions, _ = predictions_from_totals(totals, target_metric_view)
    mean_rel_error = math.sqrt(sum(rel_values) / len(rel_values))
    return (
        totals,
        predictions,
        raw_rel_errors,
        raw_box_violations,
        max_box_violation,
        mean_rel_error,
    )


def quantize_coefficients(coeffs):
    coeffs = np.asarray(coeffs, dtype=float)
    integer_repeats = np.rint(coeffs).astype(int)
    positive_mask = coeffs > 0.0
    integer_repeats[positive_mask] = np.maximum(integer_repeats[positive_mask], 1)
    if positive_mask.any() and not np.any(integer_repeats > 0):
        integer_repeats[int(np.argmax(coeffs))] = 1
    return integer_repeats


def evaluate_integer_repeats(subset, repeat_amounts, target_raw, target_metric_view, config=None):
    prediction = integer_prediction_from_repeats(subset, repeat_amounts, config=config)
    (
        _totals,
        target_metric_prediction,
        rel_errors,
        box_violations,
        max_box_violation,
        mean_rel_error,
    ) = evaluate_raw_prediction(prediction, target_raw, target_metric_view)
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


def integer_state_sort_key(state):
    return (
        0 if state["max_box_violation"] <= EPS else 1,
        state["max_box_violation"],
        state["mean_rel_error"],
        state["active_templates"],
    )


def refine_integer_repeats(subset, integer_repeats, target_raw, target_metric_view, config=None):
    max_steps = int(SEARCH_CONFIG.get("integer_refine_steps", 0) or 0)
    if max_steps <= 0 or not subset or len(integer_repeats) == 0:
        state = evaluate_integer_repeats(subset, integer_repeats, target_raw, target_metric_view, config=config)
        return np.asarray(integer_repeats, dtype=int), state

    current = np.maximum(np.asarray(integer_repeats, dtype=int), 0)
    current_state = evaluate_integer_repeats(subset, current, target_raw, target_metric_view, config=config)

    for _ in range(max_steps):
        best_repeats = None
        best_state = None
        for index in range(len(current)):
            for delta in (-1, 1):
                proposal = current.copy()
                proposal[index] += delta
                if proposal[index] < 0 or not np.any(proposal > 0):
                    continue
                proposal_state = evaluate_integer_repeats(
                    subset,
                    proposal,
                    target_raw,
                    target_metric_view,
                    config=config,
                )
                if integer_state_sort_key(proposal_state) < integer_state_sort_key(current_state):
                    if best_state is None or integer_state_sort_key(proposal_state) < integer_state_sort_key(best_state):
                        best_repeats = proposal
                        best_state = proposal_state
        if best_state is None:
            break
        current = best_repeats
        current_state = best_state

    return current, current_state


def compress_integer_repeats(subset, integer_repeats, target_raw, target_metric_view, config=None):
    max_steps = int(SEARCH_CONFIG.get("integer_compress_steps", 0) or 0)
    if max_steps <= 0 or len(subset) <= 1 or len(integer_repeats) <= 1:
        state = evaluate_integer_repeats(subset, integer_repeats, target_raw, target_metric_view, config=config)
        return np.asarray(integer_repeats, dtype=int), state

    box_slack = float(SEARCH_CONFIG.get("integer_compress_box_slack", 1e-4) or 0.0)
    mean_slack = float(SEARCH_CONFIG.get("integer_compress_mean_slack", 1e-4) or 0.0)

    current = np.maximum(np.asarray(integer_repeats, dtype=int), 0)
    current_state = evaluate_integer_repeats(subset, current, target_raw, target_metric_view, config=config)

    for _ in range(max_steps):
        best_repeats = None
        best_state = None
        active_indices = [index for index, repeat in enumerate(current) if repeat > 0]
        if len(active_indices) <= 1:
            break

        for src_index in active_indices:
            for dst_index in active_indices:
                if src_index == dst_index:
                    continue
                proposal = current.copy()
                proposal[dst_index] += proposal[src_index]
                proposal[src_index] = 0
                proposal_state = evaluate_integer_repeats(
                    subset,
                    proposal,
                    target_raw,
                    target_metric_view,
                    config=config,
                )
                if proposal_state["active_templates"] >= current_state["active_templates"]:
                    continue
                if proposal_state["max_box_violation"] > current_state["max_box_violation"] + box_slack:
                    continue
                if proposal_state["mean_rel_error"] > current_state["mean_rel_error"] + mean_slack:
                    continue
                candidate_key = (
                    proposal_state["active_templates"],
                    proposal_state["max_box_violation"],
                    proposal_state["mean_rel_error"],
                )
                best_key = None if best_state is None else (
                    best_state["active_templates"],
                    best_state["max_box_violation"],
                    best_state["mean_rel_error"],
                )
                if best_state is None or candidate_key < best_key:
                    best_repeats = proposal
                    best_state = proposal_state

        if best_state is None:
            break
        current = best_repeats
        current_state = best_state

    return current, current_state


def aggregate_metric_errors(raw_prediction, target_raw, metrics):
    if not metrics:
        return 0.0, 0.0

    rel_values = []
    max_box_violation = 0.0
    tolerance = float(SEARCH_CONFIG["tolerance"])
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


def evaluate_subset(candidates, indices, target_raw, target_metric_view, config=None):
    full_subset = [candidates[index] for index in indices]
    threshold = float((config or {}).get("count_scale_mpki_threshold", 0.5))
    solve_metrics = [
        metric
        for metric in (PRIMARY_RAW_METRICS or list(RAW_VECTOR_METRICS))
        if metric_scales_with_repeat(metric, target_raw, config=config)
    ]
    if "instructions:u" not in solve_metrics:
        solve_metrics.insert(0, "instructions:u")

    # Determine per-metric whether it's "large count" (MPKI >= threshold).
    # For NNLS: large-count columns are divided by 10000 (and target divided by 10000).
    # Small-count columns are used as-is.
    large_mask = np.array([
        metric_scales_with_repeat(metric, target_raw, config=config)
        for metric in solve_metrics
    ], dtype=float)  # 1.0 = large, 0.0 = small
    scale = np.where(large_mask, 1.0 / 10000.0, 1.0)

    matrix = np.column_stack(
        [
            np.array([candidate.unit_counts[metric] for metric in solve_metrics], dtype=float)
            for candidate in full_subset
        ]
    )
    target_vec = np.array([target_raw[metric] for metric in solve_metrics], dtype=float)

    # Apply large/small scaling to both matrix and target before NNLS
    matrix_scaled = matrix * scale[:, None]
    target_scaled = target_vec * scale

    scales = np.maximum(np.abs(target_scaled), 1.0)
    A = matrix_scaled / scales[:, None]
    y = target_scaled / scales
    coeffs = weighted_nnls(A, y, max_iter=int(SEARCH_CONFIG["max_nnls_iter"]))

    active = np.flatnonzero(coeffs > 0.0)
    if len(active) == 0:
        subset = []
        indices = tuple()
        coeffs = np.zeros(0, dtype=float)
        totals = {metric: 0.0 for metric in METRIC_KEYS}
        raw_prediction = {metric: 0.0 for metric in RAW_VECTOR_METRICS}
    else:
        subset = [full_subset[index] for index in active]
        indices = tuple(int(indices[index]) for index in active)
        coeffs = coeffs[active]
        raw_prediction = raw_prediction_from_coefficients(subset, coeffs, config=config)
        totals = {metric: 0.0 for metric in METRIC_KEYS}
        totals.update(raw_prediction)
    (
        totals,
        predictions,
        raw_rel_errors,
        raw_box_violations,
        max_box_violation,
        mean_rel_error,
    ) = evaluate_raw_prediction(raw_prediction, target_raw, target_metric_view)

    integer_repeats = quantize_coefficients(coeffs)
    integer_repeats, integer_state = refine_integer_repeats(
        subset,
        integer_repeats,
        target_raw,
        target_metric_view,
        config=config,
    )
    integer_repeats, integer_state = compress_integer_repeats(
        subset,
        integer_repeats,
        target_raw,
        target_metric_view,
        config=config,
    )
    integer_prediction = integer_state["prediction"]
    integer_target_metrics_prediction = integer_state["target_metric_prediction"]
    integer_rel_errors = integer_state["rel_errors"]
    integer_box_violations = integer_state["box_violations"]
    integer_max_box_violation = integer_state["max_box_violation"]

    primary_max_box_violation, primary_mean_rel_error = aggregate_metric_errors(
        raw_prediction,
        target_raw,
        PRIMARY_RAW_METRICS or list(RAW_VECTOR_METRICS),
    )
    secondary_max_box_violation, secondary_mean_rel_error = aggregate_metric_errors(
        raw_prediction,
        target_raw,
        SECONDARY_RAW_METRICS,
    )
    secondary_weight = float(SEARCH_CONFIG.get("secondary_metric_weight", 0.05) or 0.05)
    objective = (
        primary_max_box_violation * 1000.0
        + primary_mean_rel_error
        + secondary_weight * (secondary_max_box_violation * 100.0 + secondary_mean_rel_error)
    )

    return SparseResult(
        indices=tuple(indices),
        candidates=subset,
        coefficients=coeffs,
        totals=totals,
        raw_prediction=raw_prediction,
        raw_rel_errors=raw_rel_errors,
        raw_box_violations=raw_box_violations,
        target_metrics_prediction=predictions,
        feasible=max_box_violation <= EPS,
        max_box_violation=max_box_violation,
        mean_rel_error=mean_rel_error,
        objective=objective,
        integer_repeats=integer_repeats,
        integer_prediction=integer_prediction,
        integer_rel_errors=integer_rel_errors,
        integer_box_violations=integer_box_violations,
        integer_target_metrics_prediction=integer_target_metrics_prediction,
        integer_feasible=integer_max_box_violation <= EPS,
        integer_max_box_violation=integer_max_box_violation,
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


def result_signature(result):
    return tuple(
        (
            candidate.module,
            candidate.case,
            Path(candidate.source_csv).name,
            int(candidate.source_row),
        )
        for candidate, coefficient in zip(result.candidates, result.coefficients)
        if coefficient > 0.0
    )


def append_top(results, candidate, top_k):
    candidate_signature = result_signature(candidate)
    for index, existing in enumerate(results):
        if result_signature(existing) == candidate_signature:
            if result_sort_key(candidate) < result_sort_key(existing):
                results[index] = candidate
            results.sort(key=result_sort_key)
            del results[top_k:]
            return
    results.append(candidate)
    results.sort(key=result_sort_key)
    del results[top_k:]


def subset_signature(indices):
    return tuple(sorted(int(index) for index in indices))


def chunked(items, size):
    size = max(1, int(size))
    for start in range(0, len(items), size):
        yield items[start : start + size]


def _evaluate_subset_batch(subset_batch):
    return [
        evaluate_subset(_WORKER_CANDIDATES, indices, _WORKER_TARGET_RAW, _WORKER_TARGET, config=_WORKER_CONFIG)
        for indices in subset_batch
    ]


def evaluate_subsets_parallel(candidates, subset_list, target_raw, target, max_workers, batch_size, executor=None, config=None):
    if not subset_list:
        return []

    max_workers = int(max_workers)
    if max_workers <= 1:
        return [evaluate_subset(candidates, indices, target_raw, target, config=config) for indices in subset_list]

    batches = list(chunked(subset_list, batch_size))
    results = []
    try:
        if executor is not None:
            for partial in executor.map(_evaluate_subset_batch, batches):
                results.extend(partial)
        else:
            executor_kwargs = {
                "max_workers": max_workers,
                "initializer": _init_worker,
                "initargs": (candidates, target_raw, target, config),
            }
            if "fork" in mp.get_all_start_methods():
                executor_kwargs["mp_context"] = mp.get_context("fork")
            with ProcessPoolExecutor(**executor_kwargs) as local_executor:
                for partial in local_executor.map(_evaluate_subset_batch, batches):
                    results.extend(partial)
    except Exception as exc:
        print(
            f"[raw_count_sparse_solver] parallel evaluation failed, falling back to serial: {exc}",
            file=sys.stderr,
        )
        return [evaluate_subset(candidates, indices, target_raw, target, config=config) for indices in subset_list]
    return results


def expand_scores(candidates, result, target_raw, config=None):
    scores = []
    focus_metrics = [
        metric
        for metric in (PRIMARY_RAW_METRICS or RAW_VECTOR_METRICS)
        if metric_scales_with_repeat(metric, target_raw, config=config or FIT_CONFIG)
    ]
    if "instructions:u" not in focus_metrics:
        focus_metrics.insert(0, "instructions:u")
    deficits = {
        metric: max(0.0, target_raw[metric] - result.raw_prediction[metric]) / max(abs(target_raw[metric]), 1.0)
        for metric in focus_metrics
    }
    overs = {
        metric: max(0.0, result.raw_prediction[metric] - target_raw[metric]) / max(abs(target_raw[metric]), 1.0)
        for metric in focus_metrics
    }

    current = set(result.indices)
    for index, candidate in enumerate(candidates):
        if index in current:
            continue
        gain = 0.0
        penalty = 0.0
        for metric in focus_metrics:
            value = candidate.unit_counts[metric] / max(abs(target_raw[metric]), 1.0)
            gain += deficits[metric] * value
            penalty += overs[metric] * value
        scores.append((gain - 1.5 * penalty, index))
    scores.sort(reverse=True)
    return [index for _, index in scores]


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


def raw_rows(result, target_raw):
    rows = []
    for metric in RAW_VECTOR_METRICS:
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


def derived_rows(result, target):
    rows = []
    for metric in metric_display_order(target):
        target_value = target[metric]
        predicted = result.target_metrics_prediction.get(metric)
        delta = None if predicted is None else predicted - target_value
        rel = relative_error(target_value, predicted)
        rows.append(
            [
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, predicted),
                "NA" if delta is None else format_metric_value(metric, delta),
                "NA" if rel is None else f"{rel * 100.0:.2f}%",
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


def integer_contribution_breakdown(result, config=None):
    headers = ["metric", "sum"]
    rows = []
    active_templates = []
    for template_index, (candidate, integer_repeat) in enumerate(
        zip(result.candidates, result.integer_repeats),
        start=1,
    ):
        if int(integer_repeat) <= 0:
            continue
        active_templates.append((template_index, candidate, int(integer_repeat)))
        headers.append(f"T{template_index}")

    for metric in RAW_VECTOR_METRICS:
        contribution_values = []
        total_value = 0.0
        for _template_index, candidate, integer_repeat in active_templates:
            contribution = (
                effective_repeat_amount(candidate, metric, integer_repeat, config)
                * candidate.unit_counts[metric]
            )
            contribution_values.append(contribution)
            total_value += contribution
        rows.append(
            [
                metric,
                format_contribution_value(total_value),
                *[format_contribution_value(value) for value in contribution_values],
            ]
        )
    return headers, rows


def integer_contribution_payload(result, config=None):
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

    for metric in RAW_VECTOR_METRICS:
        entry = {
            "metric": metric,
            "sum": 0.0,
            "templates": {},
        }
        for template_index, candidate, integer_repeat in active_templates:
            contribution = (
                effective_repeat_amount(candidate, metric, integer_repeat, config)
                * candidate.unit_counts[metric]
            )
            entry["templates"][f"T{template_index}"] = contribution
            entry["sum"] += contribution
        rows.append(entry)
    return {
        "templates": templates,
        "rows": rows,
    }


def result_json_record(rank, result, target_raw, target, config=None):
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
            for candidate, coefficient, integer_repeat in zip(
                result.candidates, result.coefficients, result.integer_repeats
            )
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
        "integer_template_contributions": integer_contribution_payload(result, config=config or FIT_CONFIG),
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


def maybe_validate_best_record(best_record):
    validation_config = FIT_CONFIG.get("validation_config", {}) or {}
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


def main():
    global RAW_VECTOR_METRICS, SEARCH_CONFIG, PRIMARY_RAW_METRICS, SECONDARY_RAW_METRICS

    # Load SEARCH_CONFIG from fit/settings/fit_config.json (already in FIT_CONFIG)
    SEARCH_CONFIG = dict(FIT_CONFIG.get("search_config", SEARCH_CONFIG))

    args = parse_args()
    SEARCH_CONFIG["max_templates"] = int(args.max_templates)
    SEARCH_CONFIG["seed_beam"] = int(args.seed_beam)
    SEARCH_CONFIG["beam_size"] = int(args.beam_size)
    SEARCH_CONFIG["expand_per_state"] = int(args.expand_per_state)
    SEARCH_CONFIG["max_nnls_iter"] = int(args.max_nnls_iter)
    SEARCH_CONFIG["tolerance"] = float(args.tolerance)
    SEARCH_CONFIG["top_k"] = int(args.top_k)
    SEARCH_CONFIG["parallel_workers"] = int(args.parallel_workers)
    SEARCH_CONFIG["parallel_batch_size"] = int(args.parallel_batch_size)

    config = dict(FIT_CONFIG)
    if args.stable_low_mpki_threshold is not None:
        FIT_CONFIG["stable_low_mpki_threshold"] = float(args.stable_low_mpki_threshold)
        config["stable_low_mpki_threshold"] = float(args.stable_low_mpki_threshold)

    target = ensure_target(config)
    ignored = normalized_metric_name_set(config.get("ignored_metrics", []))
    if ignored:
        target = {metric: value for metric, value in target.items() if metric not in ignored}

    target_raw = build_target_raw_counts(target, float(config["fit_total_instructions"]), config=config)
    RAW_VECTOR_METRICS = list(target_raw.keys())
    PRIMARY_RAW_METRICS, SECONDARY_RAW_METRICS = resolve_metric_partition(target_raw, config=config)
    all_candidates = load_candidates(config)
    candidates = prefilter_candidates(all_candidates, target_raw, config=config)
    candidate_pool_size_before_prefilter = len(all_candidates)

    log_path = PROJECT_ROOT / SEARCH_CONFIG["log_path"]
    result_json_path = PROJECT_ROOT / SEARCH_CONFIG["result_json"]
    best_json_path = PROJECT_ROOT / SEARCH_CONFIG["best_result_json"]
    log_path.parent.mkdir(parents=True, exist_ok=True)

    executor = None
    try:
        if int(SEARCH_CONFIG["parallel_workers"]) > 1:
            executor_kwargs = {
                "max_workers": int(SEARCH_CONFIG["parallel_workers"]),
                "initializer": _init_worker,
                "initargs": (candidates, target_raw, target, config),
            }
            if "fork" in mp.get_all_start_methods():
                executor_kwargs["mp_context"] = mp.get_context("fork")
            executor = ProcessPoolExecutor(**executor_kwargs)
    except Exception as exc:
        print(
            f"[raw_count_sparse_solver] failed to create persistent process pool, using serial: {exc}",
            file=sys.stderr,
        )
        executor = None

    try:
        print(
            f"[raw_count_sparse_solver.py] evaluating seed candidates: {len(candidates)}",
            file=sys.stderr,
        )
        seed_scores = evaluate_subsets_parallel(
            candidates,
            [(index,) for index in range(len(candidates))],
            target_raw,
            target,
            SEARCH_CONFIG["parallel_workers"],
            SEARCH_CONFIG["parallel_batch_size"],
            executor=executor,
            config=config,
        )
        seed_scores.sort(key=result_sort_key)
        beam = seed_scores[: int(SEARCH_CONFIG["seed_beam"])]
        best_results = beam[: int(SEARCH_CONFIG["top_k"])]
        print(
            f"[raw_count_sparse_solver.py] seed complete: beam={len(beam)} top_k={len(best_results)}",
            file=sys.stderr,
        )

        seen = {subset_signature(result.indices) for result in beam}
        best_feasible = next((result for result in beam if result.feasible), None)
        feasible_depth = 1 if best_feasible is not None else None
        extra_depth_budget = int(SEARCH_CONFIG.get("continue_after_feasible_depths", 0) or 0)

        for depth in range(2, int(SEARCH_CONFIG["max_templates"]) + 1):
            next_seen = set()
            subset_list = []
            for state in beam:
                ranked_indices = expand_scores(candidates, state, target_raw, config=config)
                for candidate_index in ranked_indices[: int(SEARCH_CONFIG["expand_per_state"])]:
                    new_indices = subset_signature(state.indices + (candidate_index,))
                    if new_indices in seen or new_indices in next_seen:
                        continue
                    next_seen.add(new_indices)
                    subset_list.append(new_indices)

            print(
                f"[raw_count_sparse_solver.py] depth={depth} expand={len(subset_list)}",
                file=sys.stderr,
            )

            batch_results = evaluate_subsets_parallel(
                candidates,
                subset_list,
                target_raw,
                target,
                SEARCH_CONFIG["parallel_workers"],
                SEARCH_CONFIG["parallel_batch_size"],
                executor=executor,
                config=config,
            )

            next_beam = []
            for result in batch_results:
                append_top(next_beam, result, int(SEARCH_CONFIG["beam_size"]))
                append_top(best_results, result, int(SEARCH_CONFIG["top_k"]))
                if result.feasible:
                    if best_feasible is None or result_sort_key(result) < result_sort_key(best_feasible):
                        best_feasible = result
            if not next_beam:
                print(
                    f"[raw_count_sparse_solver.py] depth={depth} produced no next beam; stop",
                    file=sys.stderr,
                )
                break
            beam = next_beam
            seen.update(next_seen)
            print(
                f"[raw_count_sparse_solver.py] depth={depth} beam={len(beam)} top_k={len(best_results)} feasible={'yes' if best_feasible is not None else 'no'}",
                file=sys.stderr,
            )
            if best_feasible is not None and feasible_depth is None:
                feasible_depth = depth
            if feasible_depth is not None and depth >= feasible_depth + extra_depth_budget:
                print(
                    f"[raw_count_sparse_solver.py] depth={depth} reached feasible continuation limit; stop",
                    file=sys.stderr,
                )
                break
    finally:
        if executor is not None:
            executor.shutdown(wait=True)

    best_results.sort(key=result_sort_key)
    best = best_feasible or best_results[0]

    with log_path.open("w", encoding="utf-8") as handle:
        handle.write("== Raw Count Sparse Solver ==\n")
        handle.write(f"candidate_pool_size_before_prefilter={candidate_pool_size_before_prefilter}\n")
        handle.write(f"candidate_pool_size={len(candidates)}\n")
        handle.write(f"primary_metrics={','.join(PRIMARY_RAW_METRICS)}\n")
        handle.write(f"secondary_metrics={','.join(SECONDARY_RAW_METRICS)}\n")
        handle.write(f"max_templates={SEARCH_CONFIG['max_templates']}\n")
        handle.write(f"tolerance={SEARCH_CONFIG['tolerance']:.2%}\n\n")

        handle.write("== Raw Target Counts ==\n")
        handle.write(render_table(["metric", "target"], [[metric, format_metric_value(metric, value)] for metric, value in target_raw.items()]))
        handle.write("\n\n")

        handle.write("== Best Results ==\n")
        for rank, result in enumerate(best_results, start=1):
            handle.write(
                f"[{rank}] feasible={result.feasible} max_box_violation={result.max_box_violation:.6f} "
                f"mean_rel_error={result.mean_rel_error:.6f} objective={result.objective:.6f}\n"
            )
            handle.write(
                render_table(
                    ["template", "module", "coefficient", "repeat_count", "unit_instructions", "source"],
                    contribution_rows(result),
                )
            )
            handle.write("\n")
            handle.write("continuous_prediction:\n")
            handle.write(render_table(["metric", "target", "pred", "delta", "rel_err", "box_violation"], raw_rows(result, target_raw)))
            handle.write("\n")
            handle.write("integer_prediction:\n")
            handle.write(
                render_table(
                    ["metric", "target", "pred", "delta", "rel_err", "box_violation"],
                    raw_rows(
                        SparseResult(
                            indices=result.indices,
                            candidates=result.candidates,
                            coefficients=result.coefficients,
                            totals=result.totals,
                            raw_prediction=result.integer_prediction,
                            raw_rel_errors=result.integer_rel_errors,
                            raw_box_violations=result.integer_box_violations,
                            target_metrics_prediction=result.integer_target_metrics_prediction,
                            feasible=result.integer_feasible,
                            max_box_violation=result.integer_max_box_violation,
                            mean_rel_error=result.mean_rel_error,
                            objective=result.objective,
                            integer_repeats=result.integer_repeats,
                            integer_prediction=result.integer_prediction,
                            integer_rel_errors=result.integer_rel_errors,
                            integer_box_violations=result.integer_box_violations,
                            integer_target_metrics_prediction=result.integer_target_metrics_prediction,
                            integer_feasible=result.integer_feasible,
                            integer_max_box_violation=result.integer_max_box_violation,
                        ),
                        target_raw,
                    ),
                )
            )
            handle.write("\n")
            contribution_headers, contribution_table = integer_contribution_breakdown(result, config=config)
            handle.write("integer_template_contributions:\n")
            handle.write(render_table(contribution_headers, contribution_table))
            handle.write("\n")
            handle.write(render_table(["metric", "target", "pred", "delta", "rel_err"], derived_rows(result, target)))
            handle.write("\n\n")

    best_record = result_json_record(1, best, target_raw, target, config=config)
    validation_summary = maybe_validate_best_record(best_record)
    if validation_summary:
        best_record["validation"] = validation_summary

    payload = {
        "config": {
            "candidate_pool_size_before_prefilter": candidate_pool_size_before_prefilter,
            "candidate_pool_size": len(candidates),
            "primary_metrics": PRIMARY_RAW_METRICS,
            "secondary_metrics": SECONDARY_RAW_METRICS,
            "max_templates": SEARCH_CONFIG["max_templates"],
            "tolerance": SEARCH_CONFIG["tolerance"],
        },
        "results": [result_json_record(rank, result, target_raw, target, config=config) for rank, result in enumerate(best_results, start=1)],
    }
    result_json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    best_json_path.write_text(json.dumps({"best_result": best_record, "config": payload["config"]}, ensure_ascii=False, indent=2), encoding="utf-8")
    write_fit_report(
        path=result_json_path.with_name("raw_count_sparse_solver_report.md"),
        best_record=best_record,
        solver_config=payload["config"],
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

    print(f"raw count sparse solver log written to {log_path}")
    print(f"raw count sparse solver results written to {result_json_path}")
    print(f"raw count sparse solver best result written to {best_json_path}")


if __name__ == "__main__":
    main()
