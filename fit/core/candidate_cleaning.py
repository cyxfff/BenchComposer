#!/usr/bin/env python3

import math
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from fit.core.matrix import build_weighted_system


EPS = 1e-12


@dataclass
class CleaningStats:
    input_count: int
    valid_count: int
    dominated_removed: int
    clustered_removed: int
    output_count: int
    by_module_before: dict
    by_module_after: dict


def _is_valid_candidate(candidate, metrics):
    for metric in metrics:
        value = float(candidate.unit_counts.get(metric, 0.0))
        if not math.isfinite(value) or value < 0.0:
            return False
    return float(candidate.unit_counts.get("instructions:u", 0.0)) > EPS


def _single_fit_residual(column, target):
    norm_sq = float(column @ column)
    if not math.isfinite(norm_sq) or norm_sq <= EPS:
        return float("inf")
    alpha = max(float(column @ target) / norm_sq, 0.0)
    pred = alpha * column
    residual = float(np.linalg.norm(pred - target))
    overshoot = float(np.maximum(pred - target, 0.0).sum())
    return residual + 0.25 * overshoot


def _normed_columns(matrix):
    norms = np.linalg.norm(matrix, axis=0)
    out = np.zeros_like(matrix)
    valid = norms > EPS
    out[:, valid] = matrix[:, valid] / norms[valid]
    return out, valid


def _pareto_prune(indices, matrix, target, max_checks):
    # Conservative dominated pruning: only prune within a module bucket after
    # normalizing each column by its own total weighted mass. This treats rows as
    # a shape comparison, not as absolute "more is better" counts.
    if len(indices) <= 1 or max_checks <= 0:
        return list(indices), set()

    sub = matrix[:, indices]
    col_sums = np.maximum(np.sum(np.abs(sub), axis=0), EPS)
    shape = sub / col_sums
    target_shape = target / max(float(np.sum(np.abs(target))), EPS)
    distances = np.linalg.norm(shape - target_shape[:, None], axis=0)
    order = list(np.argsort(distances))
    removed = set()
    checks = 0

    for pos_i, local_i in enumerate(order):
        if checks >= max_checks:
            break
        global_i = indices[local_i]
        if global_i in removed:
            continue
        for local_j in order[pos_i + 1 :]:
            if checks >= max_checks:
                break
            global_j = indices[local_j]
            if global_j in removed:
                continue
            checks += 1
            # j is dominated if i is no worse in every shape dimension and is
            # closer to the target shape. The small tolerance keeps this very
            # conservative.
            if distances[local_i] <= distances[local_j] and np.all(shape[:, local_i] <= shape[:, local_j] + 1e-9):
                removed.add(global_j)
    kept = [index for index in indices if index not in removed]
    return kept, removed


def _cluster_prune(indices, matrix, target, threshold, min_keep):
    if len(indices) <= max(1, min_keep):
        return list(indices), set()

    normed, valid = _normed_columns(matrix[:, indices])
    residuals = [_single_fit_residual(matrix[:, index], target) for index in indices]
    order = sorted(range(len(indices)), key=lambda local: (residuals[local], indices[local]))
    representatives = []
    removed = set()

    for local in order:
        global_index = indices[local]
        if not valid[local]:
            removed.add(global_index)
            continue
        if len(representatives) < min_keep:
            representatives.append(local)
            continue
        too_similar = False
        for rep_local in representatives:
            similarity = float(normed[:, local] @ normed[:, rep_local])
            if similarity >= threshold:
                too_similar = True
                break
        if too_similar:
            removed.add(global_index)
        else:
            representatives.append(local)
    kept = [index for index in indices if index not in removed]
    return kept, removed


def clean_candidates(candidates, metrics, target_raw, primary_metrics, secondary_metrics, config=None):
    config = config or {}
    cleaning = config.get("candidate_cleaning", {}) or {}
    enabled = bool(cleaning.get("enabled", True))
    if not enabled:
        stats = CleaningStats(
            input_count=len(candidates),
            valid_count=len(candidates),
            dominated_removed=0,
            clustered_removed=0,
            output_count=len(candidates),
            by_module_before=dict(Counter(candidate.module for candidate in candidates)),
            by_module_after=dict(Counter(candidate.module for candidate in candidates)),
        )
        return candidates, list(range(len(candidates))), stats

    valid_indices = [index for index, candidate in enumerate(candidates) if _is_valid_candidate(candidate, metrics)]
    valid_candidates = [candidates[index] for index in valid_indices]
    matrix, target = build_weighted_system(valid_candidates, metrics, target_raw, primary_metrics, secondary_metrics, config)

    buckets = defaultdict(list)
    for local_index, candidate in enumerate(valid_candidates):
        buckets[candidate.module].append(local_index)

    kept = set(range(len(valid_candidates)))
    dominated_removed = set()
    if bool(cleaning.get("pareto_enabled", True)):
        max_checks = int(cleaning.get("pareto_max_checks_per_module", 20000) or 0)
        for bucket_indices in buckets.values():
            bucket_kept, removed = _pareto_prune(bucket_indices, matrix, target, max_checks=max_checks)
            kept.intersection_update(set(bucket_kept) | (set(range(len(valid_candidates))) - set(bucket_indices)))
            dominated_removed.update(removed)

    cluster_removed = set()
    threshold = float(cleaning.get("cosine_similarity_threshold", 0.995))
    min_keep = int(cleaning.get("min_keep_per_module", 8) or 0)
    if bool(cleaning.get("cluster_enabled", True)):
        for module, bucket_indices in buckets.items():
            active_bucket = [index for index in bucket_indices if index in kept]
            bucket_kept, removed = _cluster_prune(active_bucket, matrix, target, threshold=threshold, min_keep=min_keep)
            kept.difference_update(removed)
            cluster_removed.update(removed)

    ordered_local = sorted(kept)
    cleaned = [valid_candidates[index] for index in ordered_local]
    original_indices = [valid_indices[index] for index in ordered_local]
    stats = CleaningStats(
        input_count=len(candidates),
        valid_count=len(valid_candidates),
        dominated_removed=len(dominated_removed),
        clustered_removed=len(cluster_removed),
        output_count=len(cleaned),
        by_module_before=dict(Counter(candidate.module for candidate in candidates)),
        by_module_after=dict(Counter(candidate.module for candidate in cleaned)),
    )
    return cleaned, original_indices, stats
