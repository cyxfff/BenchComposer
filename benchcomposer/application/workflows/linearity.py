from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from pathlib import Path

from benchcomposer.application.execution import ExecutionService
from benchcomposer.application.ports import ReportWriter
from benchcomposer.application.workflows.common import create_workflow_root
from benchcomposer.config.models import MetricProfile, TargetProfile, ToolchainProfile
from benchcomposer.domain.benchmark import BenchmarkSpec, validate_benchmark
from benchcomposer.domain.errors import ErrorContext, WorkflowError
from benchcomposer.domain.metrics import DERIVED_METRIC_ORDER, calculate_derived_metrics
from benchcomposer.domain.module import ModuleInstance, validate_module, validate_public_id
from benchcomposer.domain.requests import BenchmarkDefaults, RunOptions, RunRequest
from benchcomposer.domain.results import (
    LinearityCaseResult,
    LinearityCombinedResult,
    LinearityMetricComparison,
    LinearityResult,
)
from benchcomposer.suites.expansion import validate_benchmark_defaults


@dataclass(frozen=True, slots=True)
class CombinationCase:
    combination_id: str
    modules: tuple[ModuleInstance, ...]
    reorderings: tuple[tuple[int, ...], ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "modules", tuple(self.modules))
        object.__setattr__(self, "reorderings", tuple(tuple(order) for order in self.reorderings))


@dataclass(frozen=True, slots=True)
class LinearityRequest:
    cases: tuple[CombinationCase, ...]
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions

    def __post_init__(self) -> None:
        object.__setattr__(self, "cases", tuple(self.cases))


def _benchmark_id(combination_id: str, role: str, order: str) -> str:
    return "lin_" + hashlib.sha256(f"{combination_id}:{role}:{order}".encode("ascii")).hexdigest()[:20]


def validate_linearity_request(request: LinearityRequest) -> None:
    validate_benchmark_defaults(request.defaults)
    if not request.cases:
        raise WorkflowError("linearity cases must not be empty", context=ErrorContext(stage="request_validation"))
    seen: set[str] = set()
    for case in request.cases:
        validate_public_id(case.combination_id, "combination_id")
        if case.combination_id in seen:
            raise WorkflowError("combination_id must be unique", context=ErrorContext(stage="request_validation"))
        seen.add(case.combination_id)
        if len(case.modules) < 2:
            raise WorkflowError("combination must contain at least two modules", context=ErrorContext(stage="request_validation"))
        ids = [module.instance_id for module in case.modules]
        if len(set(ids)) != len(ids):
            raise WorkflowError("combination module instance_id must be unique", context=ErrorContext(stage="request_validation"))
        for module in case.modules:
            validate_module(module)
        original = tuple(range(len(case.modules)))
        if len(set(case.reorderings)) != len(case.reorderings):
            raise WorkflowError("reorderings must be unique", context=ErrorContext(stage="request_validation"))
        for order in case.reorderings:
            if order == original or sorted(order) != list(original):
                raise WorkflowError("each reordering must be a non-original full permutation", context=ErrorContext(stage="request_validation"))


class LinearityWorkflow:
    def __init__(self, execution: ExecutionService, reports: ReportWriter) -> None:
        self._execution = execution
        self._reports = reports

    def run(self, request: LinearityRequest, *, toolchain: ToolchainProfile, target: TargetProfile, metrics: MetricProfile) -> LinearityResult:
        validate_linearity_request(request)
        workflow_id, root = create_workflow_root(request.output_dir, "linearity")

        def execute(spec: BenchmarkSpec):
            return self._execution.run(
                RunRequest(spec, request.toolchain_profile_id, request.target_profile_id, request.metric_profile_id, root, request.options),
                workflow_id=workflow_id,
                toolchain=toolchain,
                target=target,
                metrics=metrics,
            )

        case_results = []
        try:
            for case in request.cases:
                singles = []
                for index, module in enumerate(case.modules):
                    spec = BenchmarkSpec(_benchmark_id(case.combination_id, "single", str(index)), (module,), request.defaults.memory, request.defaults.execution, request.defaults.seed)
                    validate_benchmark(spec)
                    singles.append(execute(spec))
                completed = {run.runtime.completed_iterations for run in singles}
                if len(completed) != 1:
                    raise WorkflowError("single runs disagree on completed iterations", context=ErrorContext(stage="linearity"))
                expected_raw = {
                    event: None if any(run.raw_counts.values.get(event) is None for run in singles) else sum(float(run.raw_counts.values[event]) for run in singles)
                    for event in metrics.canonical_events
                }
                expected_derived = calculate_derived_metrics(expected_raw)
                combined_results = []
                orders = (tuple(range(len(case.modules))), *case.reorderings)
                for order in orders:
                    order_text = ",".join(str(index) for index in order)
                    spec = BenchmarkSpec(_benchmark_id(case.combination_id, "combined", order_text), tuple(case.modules[index] for index in order), request.defaults.memory, request.defaults.execution, request.defaults.seed)
                    validate_benchmark(spec)
                    run = execute(spec)
                    if run.runtime.completed_iterations not in completed:
                        raise WorkflowError("combined run completed iterations differ", context=ErrorContext(stage="linearity"))
                    comparisons = []
                    for metric in (*metrics.canonical_events, *DERIVED_METRIC_ORDER):
                        expected = expected_raw.get(metric) if metric in expected_raw else expected_derived.get(metric)
                        observed = run.raw_counts.values.get(metric) if metric in run.raw_counts.values else run.derived_metrics.values.get(metric)
                        relative = None if expected is None or expected == 0 or observed is None else (float(observed) - float(expected)) / float(expected)
                        comparisons.append(LinearityMetricComparison(metric, expected, observed, relative))
                    combined_results.append(LinearityCombinedResult(order, run, tuple(comparisons)))
                case_results.append(LinearityCaseResult(case.combination_id, tuple(singles), tuple(combined_results)))
        except Exception as exc:
            if isinstance(exc, WorkflowError):
                raise
            raise WorkflowError("linearity workflow failed", context=ErrorContext(stage="linearity", workflow_id=workflow_id), cause=exc) from exc
        result = LinearityResult(1, workflow_id, tuple(case_results), None)
        reports = self._reports.render_linearity(result, root / "results")
        return replace(result, reports=reports)
