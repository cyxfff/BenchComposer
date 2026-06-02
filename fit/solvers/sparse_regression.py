#!/usr/bin/env python3

import numpy as np

from fit.solvers.evaluation import build_sparse_result, result_sort_key
from fit.solvers.integer_solver import solve_integer_repeats
from fit.core.matrix import build_weighted_system
from fit.solvers.nnls import weighted_nnls


EPS = 1e-12


def _fit_selected(candidates, selected, A, y, target_raw, target, raw_vector_metrics, primary_metrics, secondary_metrics, search_config, config):
    if not selected:
        return None, np.zeros(0, dtype=float)
    sub_A = A[:, selected]
    coeffs = weighted_nnls(sub_A, y, max_iter=int(search_config.get("max_nnls_iter", 80000)))
    active = np.flatnonzero(coeffs > 0.0)
    if len(active) == 0:
        return None, coeffs

    active_indices = [selected[int(index)] for index in active]
    subset = [candidates[index] for index in active_indices]
    active_coeffs = coeffs[active]
    integer_repeats, _integer_state = solve_integer_repeats(
        subset,
        active_coeffs,
        target_raw,
        target,
        raw_vector_metrics,
        search_config,
        config=config,
    )
    result = build_sparse_result(
        tuple(active_indices),
        subset,
        active_coeffs,
        target_raw,
        target,
        raw_vector_metrics,
        primary_metrics,
        secondary_metrics,
        search_config,
        integer_repeats,
        config=config,
    )
    return result, coeffs


def orthogonal_matching_pursuit(
    candidates,
    raw_vector_metrics,
    target_raw,
    target,
    primary_metrics,
    secondary_metrics,
    search_config,
    config=None,
):
    A, y = build_weighted_system(candidates, raw_vector_metrics, target_raw, primary_metrics, secondary_metrics, config)
    if A.size == 0:
        return []

    max_steps = int(search_config.get("omp_steps", search_config.get("max_templates", 16)) or 16)
    top_k = int(search_config.get("top_k", 50) or 50)
    lambda_penalty = float(search_config.get("sparsity_lambda", 0.0) or 0.0)
    selected = []
    selected_set = set()
    residual = y.copy()
    results = []

    norms = np.maximum(np.linalg.norm(A, axis=0), EPS)
    for _step in range(max_steps):
        correlations = (A.T @ residual) / norms
        if lambda_penalty > 0.0:
            correlations = correlations - lambda_penalty
        for index in selected_set:
            correlations[index] = -np.inf
        best_index = int(np.argmax(correlations))
        if not np.isfinite(correlations[best_index]) or correlations[best_index] <= 0.0:
            break

        selected.append(best_index)
        selected_set.add(best_index)
        result, coeffs = _fit_selected(
            candidates,
            selected,
            A,
            y,
            target_raw,
            target,
            raw_vector_metrics,
            primary_metrics,
            secondary_metrics,
            search_config,
            config,
        )
        if result is None:
            continue
        pred = A[:, selected] @ coeffs
        residual = y - pred
        results.append(result)
        results.sort(key=result_sort_key)
        del results[top_k:]
        if result.feasible:
            break
    return results
