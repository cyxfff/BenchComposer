from __future__ import annotations

from dataclasses import replace

from benchcomposer.application.execution import ExecutionService
from benchcomposer.application.ports import ReportWriter
from benchcomposer.config.models import MetricProfile, TargetProfile, ToolchainProfile
from benchcomposer.domain.requests import RunRequest
from benchcomposer.domain.results import BenchmarkRunResult
from benchcomposer.application.workflows.common import create_workflow_root


class BenchmarkRunWorkflow:
    def __init__(self, execution: ExecutionService, reports: ReportWriter) -> None:
        self._execution = execution
        self._reports = reports

    def run(
        self,
        request: RunRequest,
        *,
        toolchain: ToolchainProfile,
        target: TargetProfile,
        metrics: MetricProfile,
    ) -> BenchmarkRunResult:
        workflow_id, root = create_workflow_root(request.output_dir, request.benchmark.benchmark_id)
        result = self._execution.run(
            replace(request, output_dir=root),
            workflow_id=workflow_id,
            toolchain=toolchain,
            target=target,
            metrics=metrics,
        )
        reports = self._reports.render_run(result, root / "results")
        return replace(result, reports=reports)

