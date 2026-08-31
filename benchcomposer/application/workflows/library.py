from __future__ import annotations

from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, replace
from pathlib import Path

from benchcomposer.application.execution import ExecutionService
from benchcomposer.application.ports import ReportWriter
from benchcomposer.application.workflows.common import create_workflow_root, error_info
from benchcomposer.config.models import MetricProfile, TargetProfile, ToolchainProfile
from benchcomposer.domain.case import blueprint_from_module, encode_case_id
from benchcomposer.domain.enums import ItemStatus
from benchcomposer.domain.errors import ErrorContext, WorkflowError
from benchcomposer.domain.requests import BenchmarkDefaults, RunOptions, RunRequest
from benchcomposer.domain.results import (
    CandidateLibrary,
    CandidateRecord,
    LibraryItemResult,
    LibraryRunResult,
)
from benchcomposer.suites.definitions import BenchmarkCase, SuiteDefinition
from benchcomposer.suites.expansion import iter_suite_cases, validate_benchmark_defaults, validate_suite


@dataclass(frozen=True, slots=True)
class LibraryRunRequest:
    suite: SuiteDefinition
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions
    jobs: int = 1
    cpu_cores: tuple[int, ...] = (0,)
    continue_on_error: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(self, "cpu_cores", tuple(self.cpu_cores))


def validate_library_request(request: LibraryRunRequest) -> None:
    validate_suite(request.suite)
    validate_benchmark_defaults(request.defaults)
    if not request.cpu_cores or any(isinstance(core, bool) or not isinstance(core, int) or core < 0 for core in request.cpu_cores):
        raise WorkflowError("cpu_cores must be non-empty non-negative integers", context=ErrorContext(stage="request_validation"))
    if len(set(request.cpu_cores)) != len(request.cpu_cores):
        raise WorkflowError("cpu_cores must be unique", context=ErrorContext(stage="request_validation"))
    if request.jobs < 1 or request.jobs > len(request.cpu_cores):
        raise WorkflowError("jobs must be in [1, len(cpu_cores)]", context=ErrorContext(stage="request_validation"))


class ModuleLibraryWorkflow:
    def __init__(self, execution: ExecutionService, reports: ReportWriter) -> None:
        self._execution = execution
        self._reports = reports

    def run(
        self,
        request: LibraryRunRequest,
        *,
        toolchain: ToolchainProfile,
        target: TargetProfile,
        metrics: MetricProfile,
    ) -> LibraryRunResult:
        validate_library_request(request)
        workflow_id, root = create_workflow_root(request.output_dir, request.suite.suite_id)

        def worker(index: int, case: BenchmarkCase):
            core = request.cpu_cores[index % len(request.cpu_cores)]
            options = replace(request.options, cpu_core=core)
            run_request = RunRequest(
                benchmark=case.benchmark,
                toolchain_profile_id=request.toolchain_profile_id,
                target_profile_id=request.target_profile_id,
                metric_profile_id=request.metric_profile_id,
                output_dir=root / "cases" / case.artifact_key,
                options=options,
            )
            run = self._execution.run(run_request, workflow_id=workflow_id, toolchain=toolchain, target=target, metrics=metrics)
            if len(run.benchmark.modules) != 1:
                raise WorkflowError("library candidate benchmark must contain one module", context=ErrorContext(stage="library", benchmark_id=case.benchmark.benchmark_id))
            module = run.benchmark.modules[0]
            if encode_case_id(blueprint_from_module(module)) != case.case_id:
                raise WorkflowError("library case_id and measured module differ", context=ErrorContext(stage="library", benchmark_id=case.benchmark.benchmark_id))
            candidate = CandidateRecord(case.case_id, module, case.benchmark.benchmark_id, run.raw_counts, run.runtime.completed_iterations)
            return LibraryItemResult(case.case_id, case.artifact_key, ItemStatus.SUCCESS, run, None), candidate

        iterator = enumerate(iter_suite_cases(request.suite, defaults=request.defaults))
        item_by_index: dict[int, LibraryItemResult] = {}
        candidate_by_index: dict[int, CandidateRecord] = {}
        with ThreadPoolExecutor(max_workers=request.jobs) as executor:
            pending: dict[Future, tuple[int, BenchmarkCase]] = {}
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
                        item, candidate = future.result()
                        item_by_index[index] = item
                        candidate_by_index[index] = candidate
                    except Exception as exc:
                        if not request.continue_on_error:
                            for remaining in pending:
                                remaining.cancel()
                            raise WorkflowError("library case failed", context=ErrorContext(stage="library", workflow_id=workflow_id, benchmark_id=case.benchmark.benchmark_id), cause=exc) from exc
                        item_by_index[index] = LibraryItemResult(case.case_id, case.artifact_key, ItemStatus.FAILED, None, error_info(exc, case.benchmark.benchmark_id))
                    try:
                        next_index, next_case = next(iterator)
                    except StopIteration:
                        continue
                    pending[executor.submit(worker, next_index, next_case)] = (next_index, next_case)
        items = tuple(item_by_index[index] for index in sorted(item_by_index))
        candidates = tuple(candidate_by_index[index] for index in sorted(candidate_by_index))
        library = CandidateLibrary(1, request.suite.suite_id, metrics.canonical_events, candidates)
        result = LibraryRunResult(1, workflow_id, request.suite.suite_id, items, library, None)
        reports = self._reports.render_library(result, root / "results")
        return replace(result, reports=reports)
