from __future__ import annotations

from dataclasses import replace

from benchcomposer.domain.errors import ErrorContext, FitError
from benchcomposer.domain.results import CandidateLibrary
from benchcomposer.fitting.candidate import prepare_fit_candidates
from benchcomposer.fitting.cleaning import clean_candidates
from benchcomposer.fitting.config import FitConfig, validate_fit_config
from benchcomposer.fitting.milp.matrices import build_metric_matrices
from benchcomposer.fitting.milp.pool import assemble_candidate_pool
from benchcomposer.fitting.milp.search import search_diverse_solutions
from benchcomposer.fitting.models import FitComputationResult, SearchStats
from benchcomposer.fitting.target import (
    FitTarget,
    build_target_raw_counts,
    resolve_metric_partition,
    validate_fit_target,
)


def solve_fit(
    library: CandidateLibrary,
    target: FitTarget,
    config: FitConfig,
) -> FitComputationResult:
    validate_fit_target(target)
    validate_fit_config(config)
    if not library.candidates:
        raise FitError(
            "candidate library is empty", context=ErrorContext(stage="fit")
        )
    target_raw = build_target_raw_counts(target, config)
    partition = resolve_metric_partition(tuple(target_raw), target_raw, config)
    candidates = prepare_fit_candidates(library, target_raw, config)
    cleaning = clean_candidates(
        candidates,
        target_raw,
        partition,
        config.cleaning,
        fit_config=config,
    )
    if not cleaning.candidates:
        raise FitError(
            "candidate cleaning removed every candidate",
            context=ErrorContext(stage="fit"),
        )
    matrices = build_metric_matrices(cleaning.candidates, target_raw)
    pool = assemble_candidate_pool(cleaning.candidates, matrices, config)
    outcome = search_diverse_solutions(
        cleaning.candidates,
        target,
        target_raw,
        matrices,
        pool,
        config,
    )
    if not outcome.solutions:
        raise FitError(
            "MILP solver produced no feasible solution; "
            + (outcome.statuses[-1] if outcome.statuses else "no solver status"),
            context=ErrorContext(stage="fit"),
        )
    solutions = tuple(
        replace(
            solution,
            candidate_indices=tuple(
                cleaning.original_indices[index] for index in solution.candidate_indices
            ),
        )
        for solution in outcome.solutions
    )
    return FitComputationResult(
        target_raw=target_raw,
        partition=partition,
        cleaning=cleaning.stats,
        search=SearchStats(
            algorithm="milp_v2",
            objective_mode=config.search.objective_mode,
            input_candidate_count=len(candidates),
            pool_candidate_count=len(pool.positions),
            pool_channel_counts=pool.channel_counts,
            pricing_status=pool.pricing_status,
            solve_attempts=outcome.attempts,
            solve_statuses=outcome.statuses,
            minimum_pairwise_jaccard_distance=outcome.minimum_pairwise_jaccard_distance,
        ),
        solutions=solutions,
    )
