from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

import numpy as np

from benchcomposer.fitting.config import FitConfig
from benchcomposer.fitting.milp.matrices import MetricMatrices
from benchcomposer.fitting.milp.model import build_milp_model
from benchcomposer.fitting.milp.scipy_solver import solve_linear_relaxation
from benchcomposer.fitting.models import FitCandidate


@dataclass(frozen=True, slots=True)
class CandidatePoolResult:
    positions: tuple[int, ...]
    pricing_status: str
    channel_counts: Mapping[str, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "positions", tuple(self.positions))
        object.__setattr__(self, "channel_counts", MappingProxyType(dict(self.channel_counts)))


def assemble_candidate_pool(
    candidates: tuple[FitCandidate, ...],
    matrices: MetricMatrices,
    config: FitConfig,
) -> CandidatePoolResult:
    pool_size = min(config.search.candidate_pool_size, len(candidates))
    if len(candidates) <= pool_size:
        return CandidatePoolResult(
            positions=tuple(range(len(candidates))),
            pricing_status="not_required",
            channel_counts={"all_candidates": len(candidates)},
        )

    full_model = build_milp_model(candidates, matrices, config)
    pricing = solve_linear_relaxation(
        full_model,
        time_limit_seconds=config.search.pricing_time_limit_seconds,
    )
    chosen: list[int] = []
    provenance: set[int] = set()
    counts: dict[str, int] = defaultdict(int)

    def take(position: int, channel: str) -> bool:
        position = int(position)
        if position in provenance or len(chosen) >= pool_size:
            return False
        provenance.add(position)
        chosen.append(position)
        counts[channel] += 1
        return True

    if pricing.values is not None:
        for local, position in enumerate(full_model.subset):
            if (
                pricing.values[full_model.repeat_column(local)] > 1e-9
                or pricing.values[full_model.selection_column(local)] > 1e-9
            ):
                take(position, "pricing_support")
    reduced_costs = pricing.reduced_costs
    if reduced_costs is not None:
        ranked = sorted(
            full_model.subset,
            key=lambda position: reduced_costs[full_model.selection_column(position)],
        )
        pricing_quota = pool_size // 2
        for position in ranked:
            if len(chosen) >= pricing_quota:
                break
            take(position, "pricing_reduced_cost")

    rate_quota = pool_size // 4
    hard_rates = tuple(rate for rate in matrices.rate_specs if not rate.is_tlb)
    per_rate = max(2, rate_quota // max(1, len(hard_rates)))
    for rate in hard_rates:
        numerator = (
            matrices.repeat[:, rate.numerator_index]
            + matrices.selected_once[:, rate.numerator_index]
        )
        denominator = (
            matrices.repeat[:, rate.denominator_index]
            + matrices.selected_once[:, rate.denominator_index]
        )
        with np.errstate(divide="ignore", invalid="ignore"):
            candidate_rate = np.where(denominator > 0, numerator / denominator, np.nan)
        difference = candidate_rate - rate.target_rate
        above = np.argsort(np.where(difference >= 0, difference, np.inf))
        below = np.argsort(np.where(difference < 0, -difference, np.inf))
        accepted = 0
        for high, low in zip(above, below):
            if accepted >= per_rate:
                break
            if np.isfinite(difference[high]) and difference[high] >= 0:
                accepted += int(take(int(high), "rate_tails"))
            if accepted < per_rate and np.isfinite(difference[low]) and difference[low] < 0:
                accepted += int(take(int(low), "rate_tails"))

    instruction_index = matrices.metric_index["instructions:u"]
    instruction_density = np.maximum(
        matrices.repeat[:, instruction_index] + matrices.selected_once[:, instruction_index],
        1.0,
    )
    density_quota = max(1, pool_size // 6)
    per_metric = max(2, density_quota // max(1, len(matrices.metrics)))
    for metric_index, metric in enumerate(matrices.metrics):
        if metric == "instructions:u":
            continue
        density = (
            matrices.repeat[:, metric_index] + matrices.selected_once[:, metric_index]
        ) / instruction_density
        for position in np.argsort(-density)[: per_metric * 3]:
            if counts["counter_density"] >= density_quota:
                break
            if density[position] > 0:
                take(int(position), "counter_density")

    family_members: dict[str, list[int]] = defaultdict(list)
    mass = (
        matrices.repeat.sum(axis=1) + matrices.selected_once.sum(axis=1)
    ) / instruction_density
    for position in np.argsort(-mass):
        family_members[candidates[int(position)].family_key].append(int(position))
    family_quota = max(1, pool_size // 10)
    families = sorted(family_members)
    family_cursor = 0
    while counts["family_reserve"] < family_quota and families:
        family = families[family_cursor % len(families)]
        while family_members[family]:
            if take(family_members[family].pop(0), "family_reserve"):
                break
        else:
            families.remove(family)
            continue
        family_cursor += 1

    rng = np.random.default_rng(config.search.candidate_pool_seed)
    for position in rng.permutation(len(candidates)):
        if len(chosen) >= pool_size:
            break
        take(int(position), "random_explore")
    return CandidatePoolResult(
        positions=tuple(chosen),
        pricing_status=pricing.status,
        channel_counts=dict(counts),
    )
