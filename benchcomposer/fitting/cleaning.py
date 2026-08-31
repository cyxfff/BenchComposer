from __future__ import annotations

import math
from collections import Counter, defaultdict

import numpy as np

from benchcomposer.fitting.candidate import effective_repeat_amount
from benchcomposer.fitting.config import CandidateCleaningConfig, FitConfig
from benchcomposer.fitting.models import (
    CleaningResult,
    CleaningStats,
    FitCandidate,
    MetricPartition,
    WeightedSystem,
)


def _valid(candidate: FitCandidate, metrics: tuple[str, ...]) -> bool:
    return candidate.unit_counts.get("instructions:u", 0.0) > 1e-12 and all(
        math.isfinite(float(candidate.unit_counts.get(metric, 0.0)))
        and float(candidate.unit_counts.get(metric, 0.0)) >= 0
        for metric in metrics
    )


def _single_residual(column: np.ndarray, target: np.ndarray) -> float:
    norm_sq = float(column @ column)
    if not math.isfinite(norm_sq) or norm_sq <= 1e-12:
        return float("inf")
    alpha = max(float(column @ target) / norm_sq, 0.0)
    prediction = alpha * column
    return float(np.linalg.norm(prediction - target)) + 0.25 * float(np.maximum(prediction - target, 0.0).sum())


def _pareto(indices: list[int], matrix: np.ndarray, target: np.ndarray, max_checks: int) -> tuple[list[int], set[int]]:
    if len(indices) <= 1 or max_checks <= 0:
        return indices, set()
    sub = matrix[:, indices]
    shape = sub / np.maximum(np.sum(np.abs(sub), axis=0), 1e-12)
    target_shape = target / max(float(np.sum(np.abs(target))), 1e-12)
    distances = np.linalg.norm(shape - target_shape[:, None], axis=0)
    order = list(np.argsort(distances, kind="stable"))
    removed: set[int] = set()
    checks = 0
    for position, local_i in enumerate(order):
        if checks >= max_checks:
            break
        global_i = indices[local_i]
        if global_i in removed:
            continue
        for local_j in order[position + 1 :]:
            if checks >= max_checks:
                break
            global_j = indices[local_j]
            if global_j in removed:
                continue
            checks += 1
            if distances[local_i] <= distances[local_j] and np.all(shape[:, local_i] <= shape[:, local_j] + 1e-9):
                removed.add(global_j)
    return [index for index in indices if index not in removed], removed


def _cluster(indices: list[int], matrix: np.ndarray, target: np.ndarray, threshold: float, min_keep: int) -> tuple[list[int], set[int]]:
    if len(indices) <= max(1, min_keep):
        return indices, set()
    sub = matrix[:, indices]
    norms = np.linalg.norm(sub, axis=0)
    normalized = np.zeros_like(sub)
    valid = norms > 1e-12
    normalized[:, valid] = sub[:, valid] / norms[valid]
    residuals = [_single_residual(matrix[:, index], target) for index in indices]
    order = sorted(range(len(indices)), key=lambda local: (residuals[local], indices[local]))
    representatives: list[int] = []
    removed: set[int] = set()
    for local in order:
        global_index = indices[local]
        if not valid[local]:
            removed.add(global_index)
            continue
        if len(representatives) < min_keep:
            representatives.append(local)
            continue
        if any(float(normalized[:, local] @ normalized[:, representative]) >= threshold for representative in representatives):
            removed.add(global_index)
        else:
            representatives.append(local)
    return [index for index in indices if index not in removed], removed


def clean_candidates(
    candidates: tuple[FitCandidate, ...],
    target_raw,
    partition: MetricPartition,
    config: CandidateCleaningConfig,
    *,
    fit_config: FitConfig | None = None,
) -> CleaningResult:
    metrics = tuple(target_raw)
    valid_indices = [index for index, candidate in enumerate(candidates) if _valid(candidate, metrics)]
    valid_candidates = tuple(candidates[index] for index in valid_indices)
    before = Counter(candidate.family_key for candidate in candidates)
    if not config.enabled:
        stats = CleaningStats(len(candidates), len(valid_candidates), len(valid_candidates), 0, 0, before, Counter(candidate.family_key for candidate in valid_candidates))
        return CleaningResult(valid_candidates, tuple(valid_indices), stats)
    primary = set(partition.primary)
    secondary = set(partition.secondary)
    default_primary = 1.0 if fit_config is None else fit_config.search.counter_weight
    weights = np.asarray(
        [
            (
                fit_config.metric_weights.get(metric, default_primary)
                if fit_config is not None
                else default_primary
                if metric in primary
                else 0.05
                if metric in secondary
                else 0.25
            )
            * (
                0.25
                if metric != "instructions:u"
                and any(
                    not candidate.repeat_scaled.get(metric, True)
                    for candidate in valid_candidates
                )
                else 1.0
            )
            for metric in metrics
        ],
        dtype=float,
    )
    denominators = np.asarray(
        [max(abs(float(target_raw[metric])), 1.0) for metric in metrics], dtype=float
    )
    target = (
        np.asarray([float(target_raw[metric]) for metric in metrics], dtype=float)
        / denominators
        * weights
    )
    columns = [
        np.asarray(
            [
                effective_repeat_amount(candidate, metric, 1.0)
                * candidate.unit_counts.get(metric, 0.0)
                for metric in metrics
            ],
            dtype=float,
        )
        / denominators
        * weights
        for candidate in valid_candidates
    ]
    matrix = (
        np.column_stack(columns)
        if columns
        else np.zeros((len(metrics), 0), dtype=float)
    )
    system = WeightedSystem(matrix, target, weights, denominators)
    buckets: dict[str, list[int]] = defaultdict(list)
    for index, candidate in enumerate(valid_candidates):
        buckets[candidate.family_key].append(index)
    kept = set(range(len(valid_candidates)))
    dominated: set[int] = set()
    if config.pareto_enabled:
        for indices in buckets.values():
            _kept, removed = _pareto(indices, system.matrix, system.target, config.pareto_max_checks_per_family)
            kept.difference_update(removed)
            dominated.update(removed)
    clustered: set[int] = set()
    if config.cluster_enabled:
        for indices in buckets.values():
            active = [index for index in indices if index in kept]
            _kept, removed = _cluster(active, system.matrix, system.target, config.cosine_similarity_threshold, config.min_keep_per_family)
            kept.difference_update(removed)
            clustered.update(removed)
    ordered = sorted(kept)
    cleaned = tuple(valid_candidates[index] for index in ordered)
    original = tuple(valid_indices[index] for index in ordered)
    stats = CleaningStats(
        input_count=len(candidates),
        valid_count=len(valid_candidates),
        output_count=len(cleaned),
        dominated_removed=len(dominated),
        clustered_removed=len(clustered),
        by_family_before=before,
        by_family_after=Counter(candidate.family_key for candidate in cleaned),
    )
    return CleaningResult(cleaned, original, stats)
