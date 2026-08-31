from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from pathlib import Path

from benchcomposer.application.execution import ExecutionService
from benchcomposer.application.ports import ReportWriter
from benchcomposer.application.workflows.common import create_workflow_root
from benchcomposer.config.models import MetricProfile, TargetProfile, ToolchainProfile
from benchcomposer.domain.benchmark import BenchmarkSpec, validate_benchmark
from benchcomposer.domain.case import blueprint_from_module, decode_case_id, instantiate_blueprint
from benchcomposer.domain.errors import ErrorContext, WorkflowError
from benchcomposer.domain.requests import BenchmarkDefaults, RunOptions, RunRequest
from benchcomposer.domain.results import ValidationMetricComparison, ValidationResult
from benchcomposer.fitting.models import FitResult
from benchcomposer.fitting.target import ACCESS_PROXY_SPECS


@dataclass(frozen=True, slots=True)
class ValidationRequest:
    fit_result: FitResult
    solution_rank: int
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions


def build_validation_benchmark(
    fit_result: FitResult,
    *,
    solution_rank: int,
    defaults: BenchmarkDefaults,
) -> BenchmarkSpec:
    solutions = fit_result.computation.solutions
    if isinstance(solution_rank, bool) or not isinstance(solution_rank, int) or not 0 <= solution_rank < len(solutions):
        raise WorkflowError("solution_rank is out of range", context=ErrorContext(stage="validation"))
    solution = solutions[solution_rank]
    modules = []
    for position, (candidate, repeat_count) in enumerate(zip(solution.candidates, solution.repeats)):
        blueprint = decode_case_id(candidate.candidate_id)
        if blueprint != blueprint_from_module(candidate.module):
            raise WorkflowError("fit candidate case_id and module differ", context=ErrorContext(stage="validation"))
        if repeat_count == 0:
            continue
        instance_id = f"v{position}_{hashlib.sha256(candidate.candidate_id.encode('ascii')).hexdigest()[:12]}"
        modules.append(instantiate_blueprint(blueprint, instance_id=instance_id, repeat_count=repeat_count))
    if not modules:
        raise WorkflowError("selected integer solution has no nonzero candidate", context=ErrorContext(stage="validation"))
    benchmark_id = "validation_" + hashlib.sha256(f"{fit_result.workflow_id}:{solution_rank}".encode("utf-8")).hexdigest()[:16]
    benchmark = BenchmarkSpec(benchmark_id, tuple(modules), defaults.memory, defaults.execution, defaults.seed)
    validate_benchmark(benchmark)
    return benchmark


def _measured(metric: str, run) -> float | None:
    if metric in run.raw_counts.values:
        value = run.raw_counts.values[metric]
        return None if value is None else float(value)
    if metric in run.derived_metrics.values:
        value = run.derived_metrics.values[metric]
        return None if value is None else float(value)
    if metric in ACCESS_PROXY_SPECS:
        _raw, refill, rate = ACCESS_PROXY_SPECS[metric]
        refill_value = run.derived_metrics.values.get(refill)
        rate_value = run.derived_metrics.values.get(rate)
        if refill_value is None or rate_value in (None, 0):
            return None
        return float(refill_value) / float(rate_value)
    return None


class ValidationWorkflow:
    def __init__(self, execution: ExecutionService, reports: ReportWriter) -> None:
        self._execution = execution
        self._reports = reports

    def run(
        self,
        request: ValidationRequest,
        *,
        toolchain: ToolchainProfile,
        target_profile: TargetProfile,
        metrics: MetricProfile,
    ) -> ValidationResult:
        benchmark = build_validation_benchmark(request.fit_result, solution_rank=request.solution_rank, defaults=request.defaults)
        workflow_id, root = create_workflow_root(request.output_dir, "validation")
        run = self._execution.run(
            RunRequest(benchmark, request.toolchain_profile_id, request.target_profile_id, request.metric_profile_id, root, request.options),
            workflow_id=workflow_id,
            toolchain=toolchain,
            target=target_profile,
            metrics=metrics,
        )
        solution = request.fit_result.computation.solutions[request.solution_rank]
        comparisons = []
        for metric, target_value in request.fit_result.target.metrics.items():
            predicted = solution.target_metric_prediction.get(metric)
            measured = _measured(metric, run)
            relative = None if measured is None or target_value == 0 else (measured - target_value) / target_value
            comparisons.append(ValidationMetricComparison(metric, target_value, predicted, measured, relative))
        result = ValidationResult(1, workflow_id, request.solution_rank, run, tuple(comparisons), None)
        reports = self._reports.render_validation(result, root / "results")
        return replace(result, reports=reports)
