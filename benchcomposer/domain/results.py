from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Mapping, TypeVar

from benchcomposer.domain.artifacts import BinaryArtifact, OfflineBundleArtifact, RawRunArtifact
from benchcomposer.domain.benchmark import BenchmarkSpec
from benchcomposer.domain.enums import ItemStatus
from benchcomposer.domain.module import ModuleInstance


K = TypeVar("K")
V = TypeVar("V")


def frozen_mapping(value: Mapping[K, V]) -> Mapping[K, V]:
    return MappingProxyType(dict(value))


@dataclass(frozen=True, slots=True)
class ErrorInfo:
    error_type: str
    stage: str
    message: str
    benchmark_id: str | None = None
    cause_type: str | None = None


@dataclass(frozen=True, slots=True)
class ReportFailure:
    format: str
    message: str


@dataclass(frozen=True, slots=True)
class ReportArtifacts:
    json_path: Path
    auxiliary_json_paths: tuple[Path, ...] = ()
    csv_paths: tuple[Path, ...] = ()
    markdown_path: Path | None = None
    png_paths: tuple[Path, ...] = ()
    failures: tuple[ReportFailure, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "auxiliary_json_paths", tuple(self.auxiliary_json_paths))
        object.__setattr__(self, "csv_paths", tuple(self.csv_paths))
        object.__setattr__(self, "png_paths", tuple(self.png_paths))
        object.__setattr__(self, "failures", tuple(self.failures))


@dataclass(frozen=True, slots=True)
class MetricVector:
    values: Mapping[str, int | float | None]

    def __post_init__(self) -> None:
        object.__setattr__(self, "values", frozen_mapping(self.values))


@dataclass(frozen=True, slots=True)
class BuildResult:
    schema_version: int
    build_id: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact

    @property
    def source(self):
        return self.binary.source


@dataclass(frozen=True, slots=True)
class RuntimeSummary:
    requested_iterations: int
    warmup_iterations: int
    completed_iterations: int
    rounds: int
    groups_per_round: int
    median_bench_seconds: float


@dataclass(frozen=True, slots=True)
class BenchmarkRunResult:
    schema_version: int
    workflow_id: str
    run_id: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact
    raw_run: RawRunArtifact
    raw_counts: MetricVector
    derived_metrics: MetricVector
    runtime: RuntimeSummary
    reports: ReportArtifacts | None = None


@dataclass(frozen=True, slots=True)
class CandidateRecord:
    candidate_id: str
    module: ModuleInstance
    benchmark_id: str
    observed_raw_counts: MetricVector
    completed_iterations: int


@dataclass(frozen=True, slots=True)
class CandidateLibrary:
    schema_version: int
    suite_id: str
    canonical_events: tuple[str, ...]
    candidates: tuple[CandidateRecord, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "canonical_events", tuple(self.canonical_events))
        object.__setattr__(self, "candidates", tuple(self.candidates))


@dataclass(frozen=True, slots=True)
class LibraryItemResult:
    case_id: str
    artifact_key: str
    status: ItemStatus
    run: BenchmarkRunResult | None
    error: ErrorInfo | None


@dataclass(frozen=True, slots=True)
class LibraryRunResult:
    schema_version: int
    workflow_id: str
    suite_id: str
    items: tuple[LibraryItemResult, ...]
    candidate_library: CandidateLibrary
    reports: ReportArtifacts | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "items", tuple(self.items))


@dataclass(frozen=True, slots=True)
class OfflinePrepareResult:
    schema_version: int
    workflow_id: str
    bundle: OfflineBundleArtifact
    case_count: int


@dataclass(frozen=True, slots=True)
class LinearityMetricComparison:
    metric: str
    expected: float | None
    observed: float | None
    relative_error: float | None


@dataclass(frozen=True, slots=True)
class LinearityCombinedResult:
    module_order: tuple[int, ...]
    run: BenchmarkRunResult
    comparisons: tuple[LinearityMetricComparison, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "module_order", tuple(self.module_order))
        object.__setattr__(self, "comparisons", tuple(self.comparisons))


@dataclass(frozen=True, slots=True)
class LinearityCaseResult:
    combination_id: str
    single_runs: tuple[BenchmarkRunResult, ...]
    combined_results: tuple[LinearityCombinedResult, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "single_runs", tuple(self.single_runs))
        object.__setattr__(self, "combined_results", tuple(self.combined_results))


@dataclass(frozen=True, slots=True)
class LinearityResult:
    schema_version: int
    workflow_id: str
    cases: tuple[LinearityCaseResult, ...]
    reports: ReportArtifacts | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "cases", tuple(self.cases))


@dataclass(frozen=True, slots=True)
class ValidationMetricComparison:
    metric: str
    target: float
    predicted: float | None
    measured: float | None
    measured_relative_error: float | None


@dataclass(frozen=True, slots=True)
class ValidationResult:
    schema_version: int
    workflow_id: str
    solution_rank: int
    benchmark_run: BenchmarkRunResult
    comparisons: tuple[ValidationMetricComparison, ...]
    reports: ReportArtifacts | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "comparisons", tuple(self.comparisons))


@dataclass(frozen=True, slots=True)
class ClusterSummary:
    cluster_id: int
    template_id: str
    candidate_ids: tuple[str, ...]
    representative_id: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "candidate_ids", tuple(self.candidate_ids))


@dataclass(frozen=True, slots=True)
class FamilyMetricSummary:
    template_id: str
    metric: str
    candidate_count: int
    minimum_per_instruction: float
    median_per_instruction: float
    maximum_per_instruction: float


@dataclass(frozen=True, slots=True)
class DimensionCoverage:
    metric: str
    minimum_per_instruction: float
    median_per_instruction: float
    maximum_per_instruction: float
    target_per_instruction: float | None
    target_in_range: bool | None


@dataclass(frozen=True, slots=True)
class TargetResidual:
    metric: str
    target_per_instruction: float
    nearest_candidate_id: str
    nearest_per_instruction: float
    absolute_residual: float
    relative_residual: float | None


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    schema_version: int
    workflow_id: str
    clusters: tuple[ClusterSummary, ...]
    family_summary: tuple[FamilyMetricSummary, ...]
    dimension_coverage: tuple[DimensionCoverage, ...]
    target_residuals: tuple[TargetResidual, ...]
    reports: ReportArtifacts | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "clusters", tuple(self.clusters))
        object.__setattr__(self, "family_summary", tuple(self.family_summary))
        object.__setattr__(self, "dimension_coverage", tuple(self.dimension_coverage))
        object.__setattr__(self, "target_residuals", tuple(self.target_residuals))


ProtocolScalar = str | int | float | bool | None


@dataclass(frozen=True, slots=True)
class ProtocolRecord:
    schema_version: int
    record_type: str
    benchmark_id: str
    line_number: int
    fields: Mapping[str, ProtocolScalar]

    def __post_init__(self) -> None:
        object.__setattr__(self, "fields", frozen_mapping(self.fields))


@dataclass(frozen=True, slots=True)
class ParsedEventGroup:
    round_index: int
    group_index: int
    expected_events: tuple[str, ...]
    raw_counts: Mapping[str, int | None]
    runtime_records: tuple[ProtocolRecord, ...]
    benchmark_exit_code: int
    collector_exit_code: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "expected_events", tuple(self.expected_events))
        object.__setattr__(self, "raw_counts", frozen_mapping(self.raw_counts))
        object.__setattr__(self, "runtime_records", tuple(self.runtime_records))


@dataclass(frozen=True, slots=True)
class ParsedRound:
    round_index: int
    groups: tuple[ParsedEventGroup, ...]
    normalized_raw_counts: Mapping[str, int | None]
    completed_iterations: int
    bench_seconds: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "groups", tuple(self.groups))
        object.__setattr__(self, "normalized_raw_counts", frozen_mapping(self.normalized_raw_counts))


@dataclass(frozen=True, slots=True)
class ParsedRun:
    run_id: str
    benchmark_id: str
    rounds: tuple[ParsedRound, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "rounds", tuple(self.rounds))
