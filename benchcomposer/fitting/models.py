from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Mapping

import numpy as np

from benchcomposer.domain.module import ModuleInstance
from benchcomposer.domain.results import ReportArtifacts

if TYPE_CHECKING:
    from benchcomposer.fitting.config import FitConfig
    from benchcomposer.fitting.target import FitTarget


def _mapping(value: Mapping[str, object]):
    return MappingProxyType(dict(value))


@dataclass(frozen=True, slots=True)
class MetricPartition:
    primary: tuple[str, ...]
    secondary: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "primary", tuple(self.primary))
        object.__setattr__(self, "secondary", tuple(self.secondary))


@dataclass(frozen=True, slots=True)
class FitCandidate:
    candidate_id: str
    module: ModuleInstance
    unit_instructions: float
    unit_counts: Mapping[str, float]
    per_instruction: Mapping[str, float]
    repeat_scaled: Mapping[str, bool]

    def __post_init__(self) -> None:
        object.__setattr__(self, "unit_counts", MappingProxyType(dict(self.unit_counts)))
        object.__setattr__(self, "per_instruction", MappingProxyType(dict(self.per_instruction)))
        object.__setattr__(self, "repeat_scaled", MappingProxyType(dict(self.repeat_scaled)))

    @property
    def family_key(self) -> str:
        return self.module.template_id

@dataclass(frozen=True, slots=True)
class CleaningStats:
    input_count: int
    valid_count: int
    output_count: int
    dominated_removed: int
    clustered_removed: int
    by_family_before: Mapping[str, int]
    by_family_after: Mapping[str, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "by_family_before", MappingProxyType(dict(self.by_family_before)))
        object.__setattr__(self, "by_family_after", MappingProxyType(dict(self.by_family_after)))


@dataclass(frozen=True, slots=True)
class CleaningResult:
    candidates: tuple[FitCandidate, ...]
    original_indices: tuple[int, ...]
    stats: CleaningStats

    def __post_init__(self) -> None:
        object.__setattr__(self, "candidates", tuple(self.candidates))
        object.__setattr__(self, "original_indices", tuple(self.original_indices))


@dataclass(frozen=True, slots=True)
class WeightedSystem:
    matrix: np.ndarray
    target: np.ndarray
    weights: np.ndarray
    denominators: np.ndarray

    def __post_init__(self) -> None:
        for field in ("matrix", "target", "weights", "denominators"):
            value = np.array(getattr(self, field), dtype=float, copy=True)
            value.setflags(write=False)
            object.__setattr__(self, field, value)


@dataclass(frozen=True, slots=True)
class FitSolution:
    candidate_indices: tuple[int, ...]
    candidates: tuple[FitCandidate, ...]
    repeats: tuple[int, ...]
    raw_prediction: Mapping[str, float]
    raw_relative_errors: Mapping[str, float]
    raw_box_violations: Mapping[str, float]
    target_metric_prediction: Mapping[str, float | None]
    feasible: bool
    max_hard_violation: float
    mean_relative_error: float
    objective: float
    solver_objective: float
    mip_gap: float | None
    dual_bound: float | None

    def __post_init__(self) -> None:
        object.__setattr__(self, "candidate_indices", tuple(self.candidate_indices))
        object.__setattr__(self, "candidates", tuple(self.candidates))
        object.__setattr__(self, "repeats", tuple(int(value) for value in self.repeats))
        for field in (
            "raw_prediction", "raw_relative_errors", "raw_box_violations", "target_metric_prediction",
        ):
            object.__setattr__(self, field, MappingProxyType(dict(getattr(self, field))))


@dataclass(frozen=True, slots=True)
class SearchStats:
    algorithm: str
    objective_mode: str
    input_candidate_count: int
    pool_candidate_count: int
    pool_channel_counts: Mapping[str, int]
    pricing_status: str
    solve_attempts: int
    solve_statuses: tuple[str, ...]
    minimum_pairwise_jaccard_distance: float | None

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "pool_channel_counts", MappingProxyType(dict(self.pool_channel_counts))
        )
        object.__setattr__(self, "solve_statuses", tuple(self.solve_statuses))


@dataclass(frozen=True, slots=True)
class FitComputationResult:
    target_raw: Mapping[str, float]
    partition: MetricPartition
    cleaning: CleaningStats
    search: SearchStats
    solutions: tuple[FitSolution, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "target_raw", MappingProxyType(dict(self.target_raw)))
        object.__setattr__(self, "solutions", tuple(self.solutions))


@dataclass(frozen=True, slots=True)
class FitResult:
    schema_version: int
    workflow_id: str
    target: "FitTarget"
    config: "FitConfig"
    computation: FitComputationResult
    reports: ReportArtifacts | None = None
