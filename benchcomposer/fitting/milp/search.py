from __future__ import annotations

import time
from dataclasses import dataclass

from benchcomposer.fitting.config import FitConfig
from benchcomposer.fitting.milp.evaluation import build_milp_solution, jaccard_distance
from benchcomposer.fitting.milp.matrices import MetricMatrices
from benchcomposer.fitting.milp.model import DiversityCut, build_milp_model, decode_solution
from benchcomposer.fitting.milp.pool import CandidatePoolResult
from benchcomposer.fitting.milp.scipy_solver import solve_milp
from benchcomposer.fitting.models import FitCandidate, FitSolution
from benchcomposer.fitting.target import FitTarget


@dataclass(frozen=True, slots=True)
class SearchOutcome:
    solutions: tuple[FitSolution, ...]
    statuses: tuple[str, ...]
    attempts: int
    minimum_pairwise_jaccard_distance: float | None


def search_diverse_solutions(
    candidates: tuple[FitCandidate, ...],
    target: FitTarget,
    target_raw,
    matrices: MetricMatrices,
    pool: CandidatePoolResult,
    config: FitConfig,
) -> SearchOutcome:
    started = time.monotonic()
    cuts: list[DiversityCut] = []
    solutions: list[FitSolution] = []
    statuses: list[str] = []
    attempts = 0
    while len(solutions) < config.search.top_k:
        remaining = config.search.total_time_limit_seconds - (time.monotonic() - started)
        if remaining <= 0:
            statuses.append("total_time_limit_exhausted")
            break
        model = build_milp_model(
            candidates,
            matrices,
            config,
            subset=pool.positions,
            diversity_cuts=tuple(cuts),
        )
        solved = solve_milp(
            model,
            time_limit_seconds=min(config.search.solve_time_limit_seconds, remaining),
            mip_relative_gap=config.search.mip_relative_gap,
        )
        attempts += 1
        statuses.append(f"{solved.feasibility}: {solved.status}")
        if solved.values is None or solved.objective is None:
            break
        positions, repeats = decode_solution(model, solved.values)
        if not positions:
            break
        solution = build_milp_solution(
            positions,
            repeats,
            candidates,
            matrices,
            target,
            target_raw,
            config,
            solver_objective=solved.objective,
            mip_gap=solved.mip_gap,
            dual_bound=solved.dual_bound,
        )
        if not solution.feasible:
            statuses.append("incumbent_failed_exact_hard_gate_check")
            break
        for previous in solutions:
            distance = jaccard_distance(previous.candidate_indices, positions)
            if distance + 1e-9 < config.search.diversity_jaccard_distance:
                raise RuntimeError(
                    "MILP Jaccard cut violation: "
                    f"{distance} < {config.search.diversity_jaccard_distance}"
                )
        solutions.append(solution)
        cuts.append(
            DiversityCut(
                selected_positions=positions,
                minimum_distance=config.search.diversity_jaccard_distance,
            )
        )

    distances = [
        jaccard_distance(left.candidate_indices, right.candidate_indices)
        for index, left in enumerate(solutions)
        for right in solutions[index + 1 :]
    ]
    return SearchOutcome(
        solutions=tuple(sorted(solutions, key=lambda item: item.objective)),
        statuses=tuple(statuses),
        attempts=attempts,
        minimum_pairwise_jaccard_distance=min(distances) if distances else None,
    )
