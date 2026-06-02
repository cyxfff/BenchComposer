#!/usr/bin/env python3

import numpy as np

from fit.solvers.evaluation import evaluate_integer_repeats


EPS = 1e-12


def quantize_coefficients(coeffs):
    coeffs = np.asarray(coeffs, dtype=float)
    integer_repeats = np.rint(coeffs).astype(int)
    positive_mask = coeffs > 0.0
    integer_repeats[positive_mask] = np.maximum(integer_repeats[positive_mask], 1)
    if positive_mask.any() and not np.any(integer_repeats > 0):
        integer_repeats[int(np.argmax(coeffs))] = 1
    return integer_repeats


def integer_state_sort_key(state):
    return (
        0 if state["max_box_violation"] <= EPS else 1,
        state["max_box_violation"],
        state["mean_rel_error"],
        state["active_templates"],
    )


def local_integer_refine(subset, integer_repeats, target_raw, target, raw_vector_metrics, search_config, config=None):
    max_steps = int(search_config.get("integer_refine_steps", 64) or 0)
    current = np.maximum(np.asarray(integer_repeats, dtype=int), 0)
    current_state = evaluate_integer_repeats(
        subset, current, target_raw, target, raw_vector_metrics, float(search_config.get("tolerance", 0.01)), config=config
    )
    if max_steps <= 0 or not subset or len(current) == 0:
        return current, current_state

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
                    target,
                    raw_vector_metrics,
                    float(search_config.get("tolerance", 0.01)),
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


def compress_integer_repeats(subset, integer_repeats, target_raw, target, raw_vector_metrics, search_config, config=None):
    max_steps = int(search_config.get("integer_compress_steps", 64) or 0)
    current = np.maximum(np.asarray(integer_repeats, dtype=int), 0)
    current_state = evaluate_integer_repeats(
        subset, current, target_raw, target, raw_vector_metrics, float(search_config.get("tolerance", 0.01)), config=config
    )
    if max_steps <= 0 or len(subset) <= 1:
        return current, current_state

    box_slack = float(search_config.get("integer_compress_box_slack", 1e-4) or 0.0)
    mean_slack = float(search_config.get("integer_compress_mean_slack", 1e-4) or 0.0)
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
                    target,
                    raw_vector_metrics,
                    float(search_config.get("tolerance", 0.01)),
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


def _try_scipy_milp(subset, coefficients, target_raw, raw_vector_metrics, search_config, config=None):
    # Optional path: scipy is not required in this repo, but if present this
    # gives an explicit integer optimization stage instead of plain rounding.
    try:
        from scipy.optimize import Bounds, LinearConstraint, milp
    except Exception:
        return None

    from fit.core.matrix import raw_matrix

    if len(subset) == 0:
        return np.zeros(0, dtype=int)
    metrics = list(raw_vector_metrics)
    A = raw_matrix(subset, metrics, config=config)
    target = np.array([float(target_raw[metric]) for metric in metrics], dtype=float)
    denom = np.maximum(np.abs(target), 1.0)
    tol = float(search_config.get("tolerance", 0.01))
    lower = np.maximum((1.0 - tol) * target, 0.0)
    upper = (1.0 + tol) * target

    # Keep the objective simple and stable: minimize normalized total error
    # proxy plus a tiny repeat penalty.
    c = np.sum(A / denom[:, None], axis=0) * 1e-6
    constraints = LinearConstraint(A, lb=lower, ub=upper)
    guess_upper = np.maximum(np.ceil(np.asarray(coefficients, dtype=float) * 4.0 + 16.0), 1.0)
    result = milp(
        c=c,
        integrality=np.ones(len(subset)),
        bounds=Bounds(np.zeros(len(subset)), guess_upper),
        constraints=constraints,
        options={"time_limit": float(search_config.get("integer_time_limit", 30.0) or 30.0)},
    )
    if not result.success or result.x is None:
        return None
    repeats = np.rint(result.x).astype(int)
    if not np.any(repeats > 0):
        return None
    return repeats


def solve_integer_repeats(subset, coefficients, target_raw, target, raw_vector_metrics, search_config, config=None):
    method = str(search_config.get("integer_solver", "auto"))
    repeats = None
    if method in ("auto", "milp"):
        repeats = _try_scipy_milp(subset, coefficients, target_raw, raw_vector_metrics, search_config, config=config)
        if repeats is None and method == "milp":
            # Fall through rather than failing hard; the output log/report will
            # still show the local-search integer plan.
            pass
    if repeats is None:
        repeats = quantize_coefficients(coefficients)

    repeats, state = local_integer_refine(subset, repeats, target_raw, target, raw_vector_metrics, search_config, config=config)
    repeats, state = compress_integer_repeats(subset, repeats, target_raw, target, raw_vector_metrics, search_config, config=config)
    return repeats, state
