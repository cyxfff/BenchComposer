from __future__ import annotations

import statistics
from dataclasses import replace

from benchcomposer.application.build import BuildService
from benchcomposer.application.ports import BenchmarkRunner, RunLogParser
from benchcomposer.config.models import LocalTargetProfile, MetricProfile, TargetProfile, ToolchainProfile
from benchcomposer.domain.artifacts import BinaryArtifact, RawRunArtifact
from benchcomposer.domain.metrics import aggregate_rounds, calculate_derived_metrics
from benchcomposer.domain.requests import BuildRequest, RunRequest
from benchcomposer.domain.results import BenchmarkRunResult, MetricVector, RuntimeSummary


class ExecutionService:
    def __init__(
        self,
        build_service: BuildService,
        local_runner: BenchmarkRunner,
        hdc_runner: BenchmarkRunner,
        parser: RunLogParser,
    ) -> None:
        self._build_service = build_service
        self._local_runner = local_runner
        self._hdc_runner = hdc_runner
        self._parser = parser

    def run(
        self,
        request: RunRequest,
        *,
        workflow_id: str,
        toolchain: ToolchainProfile,
        target: TargetProfile,
        metrics: MetricProfile,
    ) -> BenchmarkRunResult:
        workflow_root = request.output_dir.resolve(strict=False)
        build_request = BuildRequest(
            benchmark=request.benchmark,
            toolchain_profile_id=request.toolchain_profile_id,
            output_dir=workflow_root / "benchmarks" / request.benchmark.benchmark_id,
            force_rebuild=request.force_rebuild,
        )
        build = self._build_service.build(build_request, toolchain)
        runner = self._local_runner if isinstance(target, LocalTargetProfile) else self._hdc_runner
        requested = request.options.iterations if request.options.iterations is not None else request.benchmark.execution.default_iterations
        warmup = request.options.warmup_iterations if request.options.warmup_iterations is not None else request.benchmark.execution.warmup_iterations
        resolved_options = replace(request.options, iterations=requested, warmup_iterations=warmup)
        raw_run = runner.run(build.binary, target, metrics, resolved_options, workflow_root / "runs")
        return self.assemble_result(
            benchmark=request.benchmark,
            binary=build.binary,
            raw_run=raw_run,
            metrics=metrics,
            workflow_id=workflow_id,
            requested_iterations=requested,
            warmup_iterations=warmup,
        )

    def assemble_result(
        self,
        *,
        benchmark,
        binary: BinaryArtifact,
        raw_run: RawRunArtifact,
        metrics: MetricProfile,
        workflow_id: str,
        requested_iterations: int,
        warmup_iterations: int,
    ) -> BenchmarkRunResult:
        parsed = self._parser.parse(raw_run, metrics)
        aggregated = aggregate_rounds(
            tuple(round_result.normalized_raw_counts for round_result in parsed.rounds),
            metrics.canonical_events,
        )
        completed = parsed.rounds[0].completed_iterations
        runtime = RuntimeSummary(
            requested_iterations=requested_iterations,
            warmup_iterations=warmup_iterations,
            completed_iterations=completed,
            rounds=len(parsed.rounds),
            groups_per_round=len(parsed.rounds[0].groups),
            median_bench_seconds=float(statistics.median(round_result.bench_seconds for round_result in parsed.rounds)),
        )
        return BenchmarkRunResult(
            schema_version=1,
            workflow_id=workflow_id,
            run_id=raw_run.run_id,
            benchmark=benchmark,
            binary=binary,
            raw_run=raw_run,
            raw_counts=MetricVector(aggregated),
            derived_metrics=MetricVector(calculate_derived_metrics(aggregated)),
            runtime=runtime,
            reports=None,
        )
