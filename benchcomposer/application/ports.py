from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, Mapping, Protocol

from benchcomposer.config.models import HdcTargetProfile, MetricProfile, TargetProfile, ToolchainProfile
from benchcomposer.domain.artifacts import BinaryArtifact, OfflineBundleArtifact, RawRunArtifact, SourceArtifact
from benchcomposer.domain.benchmark import BenchmarkSpec
from benchcomposer.domain.requests import RunOptions
from benchcomposer.domain.results import (
    AnalysisResult,
    BenchmarkRunResult,
    ErrorInfo,
    LibraryRunResult,
    LinearityResult,
    ParsedRun,
    ReportArtifacts,
    ValidationResult,
)

if TYPE_CHECKING:
    from benchcomposer.fitting.models import FitResult


@dataclass(frozen=True, slots=True)
class ProcessRequest:
    argv: tuple[str, ...]
    cwd: Path | None = None
    env: Mapping[str, str] | None = None
    timeout_seconds: float | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "argv", tuple(self.argv))
        if self.env is not None:
            object.__setattr__(self, "env", MappingProxyType(dict(self.env)))


@dataclass(frozen=True, slots=True)
class ProcessResult:
    return_code: int
    stdout: str
    stderr: str
    duration_seconds: float


class ProcessExecutor(Protocol):
    def execute(self, request: ProcessRequest) -> ProcessResult: ...


class Compiler(Protocol):
    def compile(
        self,
        source: SourceArtifact,
        profile: ToolchainProfile,
        output_dir: Path,
    ) -> BinaryArtifact: ...


class BenchmarkRunner(Protocol):
    def run(
        self,
        binary: BinaryArtifact,
        target: TargetProfile,
        metrics: MetricProfile,
        options: RunOptions,
        output_dir: Path,
    ) -> RawRunArtifact: ...


class HdcTransport(Protocol):
    def ensure_dir(self, remote_dir: str) -> None: ...
    def send(self, local_path: Path, remote_path: str) -> None: ...
    def fetch(self, remote_path: str, local_path: Path) -> None: ...
    def chmod_executable(self, remote_path: str) -> None: ...
    def execute(self, remote_argv: tuple[str, ...], *, cwd: str) -> ProcessResult: ...


class RunLogParser(Protocol):
    def parse(self, raw_run: RawRunArtifact, metrics: MetricProfile) -> ParsedRun: ...


class ReportWriter(Protocol):
    def render_run(self, result: BenchmarkRunResult, output_dir: Path) -> ReportArtifacts: ...
    def render_library(self, result: LibraryRunResult, output_dir: Path) -> ReportArtifacts: ...
    def render_fit(self, result: "FitResult", output_dir: Path) -> ReportArtifacts: ...
    def render_validation(self, result: ValidationResult, output_dir: Path) -> ReportArtifacts: ...
    def render_linearity(self, result: LinearityResult, output_dir: Path) -> ReportArtifacts: ...
    def render_analysis(self, result: AnalysisResult, output_dir: Path) -> ReportArtifacts: ...


class JsonDocumentStore(Protocol):
    def write(self, value: object, path: Path) -> Path: ...
    def read(self, path: Path) -> Mapping[str, object]: ...


class CsvTableStore(Protocol):
    def write_rows(
        self,
        headers: tuple[str, ...],
        rows: tuple[Mapping[str, object], ...],
        path: Path,
    ) -> Path: ...


@dataclass(frozen=True, slots=True)
class OfflinePackCase:
    case_id: str
    artifact_key: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact
    cpu_core: int


@dataclass(frozen=True, slots=True)
class OfflineImportedCase:
    case_id: str
    artifact_key: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact
    raw_run: RawRunArtifact | None
    error: ErrorInfo | None


@dataclass(frozen=True, slots=True)
class OfflineBundleReadResult:
    suite_id: str
    metrics: MetricProfile
    options: RunOptions
    cases: tuple[OfflineImportedCase, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "cases", tuple(self.cases))


class OfflineBundlePackager(Protocol):
    def package(
        self,
        *,
        bundle_id: str,
        suite_id: str,
        cases: tuple[OfflinePackCase, ...],
        metrics: MetricProfile,
        target: HdcTargetProfile,
        options: RunOptions,
        output_dir: Path,
    ) -> OfflineBundleArtifact: ...


class OfflineBundleReader(Protocol):
    def read(self, bundle_dir: Path) -> OfflineBundleReadResult: ...
