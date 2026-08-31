from __future__ import annotations

import uuid
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, replace
from pathlib import Path

from benchcomposer.application.build import BuildService
from benchcomposer.application.execution import ExecutionService
from benchcomposer.application.ports import OfflineBundlePackager, OfflineBundleReader, OfflinePackCase, ReportWriter
from benchcomposer.application.workflows.common import create_workflow_root, error_info
from benchcomposer.config.models import HdcTargetProfile, MetricProfile, ToolchainProfile
from benchcomposer.domain.case import blueprint_from_module, encode_case_id
from benchcomposer.domain.enums import ItemStatus
from benchcomposer.domain.errors import ErrorContext, WorkflowError
from benchcomposer.domain.requests import BenchmarkDefaults, BuildRequest, RunOptions
from benchcomposer.domain.results import CandidateLibrary, CandidateRecord, LibraryItemResult, LibraryRunResult, OfflinePrepareResult
from benchcomposer.suites.definitions import BenchmarkCase, SuiteDefinition
from benchcomposer.suites.expansion import iter_suite_cases, validate_benchmark_defaults, validate_suite


@dataclass(frozen=True, slots=True)
class OfflinePrepareRequest:
    suite: SuiteDefinition
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions
    cpu_cores: tuple[int, ...]
    jobs: int = 1

    def __post_init__(self) -> None:
        object.__setattr__(self, "cpu_cores", tuple(self.cpu_cores))


@dataclass(frozen=True, slots=True)
class OfflineImportRequest:
    bundle_dir: Path
    output_dir: Path


def validate_offline_prepare_request(request: OfflinePrepareRequest) -> None:
    validate_suite(request.suite)
    validate_benchmark_defaults(request.defaults)
    if not request.cpu_cores or len(set(request.cpu_cores)) != len(request.cpu_cores) or any(isinstance(core, bool) or not isinstance(core, int) or core < 0 for core in request.cpu_cores):
        raise WorkflowError("offline cpu_cores must be unique non-negative integers", context=ErrorContext(stage="request_validation"))
    if request.jobs < 1 or request.jobs > len(request.cpu_cores):
        raise WorkflowError("offline jobs must be in [1, len(cpu_cores)]", context=ErrorContext(stage="request_validation"))


class OfflineBundleService:
    def __init__(self, build_service: BuildService, packager: OfflineBundlePackager) -> None:
        self._build_service = build_service
        self._packager = packager

    def prepare(
        self,
        request: OfflinePrepareRequest,
        *,
        toolchain: ToolchainProfile,
        target: HdcTargetProfile,
        metrics: MetricProfile,
    ) -> OfflinePrepareResult:
        validate_offline_prepare_request(request)
        workflow_id, root = create_workflow_root(request.output_dir, request.suite.suite_id)
        resolved_options = replace(
            request.options,
            iterations=request.options.iterations if request.options.iterations is not None else request.defaults.execution.default_iterations,
            warmup_iterations=request.options.warmup_iterations if request.options.warmup_iterations is not None else request.defaults.execution.warmup_iterations,
        )

        def worker(index: int, case: BenchmarkCase) -> OfflinePackCase:
            build = self._build_service.build(
                BuildRequest(case.benchmark, request.toolchain_profile_id, root / "builds" / case.artifact_key),
                toolchain,
            )
            return OfflinePackCase(
                case.case_id,
                case.artifact_key,
                case.benchmark,
                build.binary,
                request.cpu_cores[index % len(request.cpu_cores)],
            )

        iterator = enumerate(iter_suite_cases(request.suite, defaults=request.defaults))
        packed_by_index: dict[int, OfflinePackCase] = {}
        with ThreadPoolExecutor(max_workers=request.jobs) as executor:
            pending: dict[Future[OfflinePackCase], tuple[int, BenchmarkCase]] = {}
            for _ in range(request.jobs):
                try:
                    index, case = next(iterator)
                except StopIteration:
                    break
                pending[executor.submit(worker, index, case)] = (index, case)
            while pending:
                done, _ = wait(tuple(pending), return_when=FIRST_COMPLETED)
                for future in done:
                    index, case = pending.pop(future)
                    try:
                        packed_by_index[index] = future.result()
                    except Exception as exc:
                        for remaining in pending:
                            remaining.cancel()
                        raise WorkflowError(
                            "offline build failed",
                            context=ErrorContext(
                                stage="offline_prepare",
                                workflow_id=workflow_id,
                                benchmark_id=case.benchmark.benchmark_id,
                            ),
                            cause=exc,
                        ) from exc
                    try:
                        next_index, next_case = next(iterator)
                    except StopIteration:
                        continue
                    pending[executor.submit(worker, next_index, next_case)] = (next_index, next_case)
        packed = tuple(packed_by_index[index] for index in sorted(packed_by_index))
        bundle_id = str(uuid.uuid4())
        bundle = self._packager.package(
            bundle_id=bundle_id,
            suite_id=request.suite.suite_id,
            cases=packed,
            metrics=metrics,
            target=target,
            options=resolved_options,
            output_dir=root / "bundle",
        )
        return OfflinePrepareResult(1, workflow_id, bundle, len(packed))


class OfflineImportWorkflow:
    def __init__(self, reader: OfflineBundleReader, execution: ExecutionService, reports: ReportWriter) -> None:
        self._reader = reader
        self._execution = execution
        self._reports = reports

    def run(self, request: OfflineImportRequest) -> LibraryRunResult:
        imported = self._reader.read(request.bundle_dir)
        bundle_id = request.bundle_dir.resolve(strict=True).name
        try:
            manifest = request.bundle_dir.resolve(strict=True) / "manifest.json"
            import json

            bundle_id = str(json.loads(manifest.read_text(encoding="utf-8"))["bundle_id"])
        except Exception:
            pass
        workflow_id, root = create_workflow_root(request.output_dir, bundle_id)
        items = []
        candidates = []
        requested = imported.options.iterations
        warmup = imported.options.warmup_iterations
        if requested is None or warmup is None:
            raise WorkflowError("offline bundle does not contain resolved iterations", context=ErrorContext(stage="offline_import"))
        for case in imported.cases:
            if case.error is not None or case.raw_run is None:
                items.append(LibraryItemResult(case.case_id, case.artifact_key, ItemStatus.FAILED, None, case.error))
                continue
            try:
                run = self._execution.assemble_result(
                    benchmark=case.benchmark,
                    binary=case.binary,
                    raw_run=case.raw_run,
                    metrics=imported.metrics,
                    workflow_id=workflow_id,
                    requested_iterations=requested,
                    warmup_iterations=warmup,
                )
                module = case.benchmark.modules[0]
                if encode_case_id(blueprint_from_module(module)) != case.case_id:
                    raise WorkflowError("offline case and module differ", context=ErrorContext(stage="offline_import", benchmark_id=case.benchmark.benchmark_id))
                candidates.append(CandidateRecord(case.case_id, module, case.benchmark.benchmark_id, run.raw_counts, run.runtime.completed_iterations))
                items.append(LibraryItemResult(case.case_id, case.artifact_key, ItemStatus.SUCCESS, run, None))
            except Exception as exc:
                items.append(LibraryItemResult(case.case_id, case.artifact_key, ItemStatus.FAILED, None, error_info(exc, case.benchmark.benchmark_id)))
        library = CandidateLibrary(1, imported.suite_id, imported.metrics.canonical_events, tuple(candidates))
        result = LibraryRunResult(1, workflow_id, imported.suite_id, tuple(items), library, None)
        reports = self._reports.render_library(result, root / "results")
        return replace(result, reports=reports)
