from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ErrorContext:
    stage: str
    workflow_id: str | None = None
    benchmark_id: str | None = None
    artifact_path: Path | None = None


class BenchComposerError(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        context: ErrorContext,
        cause: BaseException | None = None,
    ) -> None:
        self.context = context
        self.cause = cause
        super().__init__(message)


class ConfigError(BenchComposerError):
    pass


class SpecValidationError(BenchComposerError):
    pass


class CaseDecodeError(BenchComposerError):
    pass


class CodegenError(BenchComposerError):
    pass


class SourceWriteError(BenchComposerError):
    pass


class CompileError(BenchComposerError):
    def __init__(
        self,
        message: str,
        *,
        context: ErrorContext,
        argv: tuple[str, ...],
        stdout: str,
        stderr: str,
        cause: BaseException | None = None,
    ) -> None:
        self.argv = argv
        self.stdout = stdout
        self.stderr = stderr
        super().__init__(message, context=context, cause=cause)


class TransportError(BenchComposerError):
    pass


class RunError(BenchComposerError):
    pass


class LogProtocolError(BenchComposerError):
    pass


class MetricError(BenchComposerError):
    pass


class FitError(BenchComposerError):
    pass


class SerializationError(BenchComposerError):
    pass


class ReportError(BenchComposerError):
    pass


class WorkflowError(BenchComposerError):
    pass

