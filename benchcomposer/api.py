from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from benchcomposer.application.build import BuildService
from benchcomposer.application.ports import JsonDocumentStore
from benchcomposer.application.workflows.analysis import AnalysisRequest, AnalysisWorkflow
from benchcomposer.application.workflows.fitting import FitRequest, FittingWorkflow
from benchcomposer.application.workflows.library import LibraryRunRequest, ModuleLibraryWorkflow, validate_library_request
from benchcomposer.application.workflows.linearity import LinearityRequest, LinearityWorkflow, validate_linearity_request
from benchcomposer.application.workflows.offline import (
    OfflineBundleService,
    OfflineImportRequest,
    OfflineImportWorkflow,
    OfflinePrepareRequest,
    validate_offline_prepare_request,
)
from benchcomposer.application.workflows.run import BenchmarkRunWorkflow
from benchcomposer.application.workflows.validation import ValidationRequest, ValidationWorkflow
from benchcomposer.config.models import AppSettings, HdcTargetProfile, MetricProfile, TargetProfile, ToolchainProfile
from benchcomposer.config.benchmark_loader import load_benchmark_build_definition
from benchcomposer.domain.benchmark import validate_benchmark
from benchcomposer.domain.errors import ConfigError, ErrorContext
from benchcomposer.domain.requests import BuildRequest, RunOptions, RunRequest
from benchcomposer.domain.serialization import decode_candidate_library
from benchcomposer.fitting.serialization import decode_fit_result


def _config_error(message: str) -> ConfigError:
    return ConfigError(message, context=ErrorContext(stage="request_validation"))


def _validate_options(options: RunOptions) -> None:
    if options.iterations is not None and (isinstance(options.iterations, bool) or not isinstance(options.iterations, int) or options.iterations < 1):
        raise _config_error("options.iterations must be None or an integer >= 1")
    if options.warmup_iterations is not None and (isinstance(options.warmup_iterations, bool) or not isinstance(options.warmup_iterations, int) or options.warmup_iterations < 0):
        raise _config_error("options.warmup_iterations must be None or an integer >= 0")
    if isinstance(options.rounds, bool) or not isinstance(options.rounds, int) or options.rounds < 1:
        raise _config_error("options.rounds must be an integer >= 1")
    if isinstance(options.cpu_core, bool) or not isinstance(options.cpu_core, int) or options.cpu_core < 0:
        raise _config_error("options.cpu_core must be an integer >= 0")
    if options.timeout_seconds is not None and options.timeout_seconds <= 0:
        raise _config_error("options.timeout_seconds must be > 0")


class Application:
    def __init__(
        self,
        *,
        settings: AppSettings,
        build_service: BuildService,
        run_workflow: BenchmarkRunWorkflow,
        library_workflow: ModuleLibraryWorkflow,
        offline_prepare: OfflineBundleService,
        offline_import: OfflineImportWorkflow,
        fitting_workflow: FittingWorkflow,
        validation_workflow: ValidationWorkflow,
        linearity_workflow: LinearityWorkflow,
        analysis_workflow: AnalysisWorkflow,
        json_store: JsonDocumentStore,
    ) -> None:
        self._settings = settings
        self._build_service = build_service
        self._run_workflow = run_workflow
        self._library_workflow = library_workflow
        self._offline_prepare = offline_prepare
        self._offline_import = offline_import
        self._fitting_workflow = fitting_workflow
        self._validation_workflow = validation_workflow
        self._linearity_workflow = linearity_workflow
        self._analysis_workflow = analysis_workflow
        self._json_store = json_store

    @property
    def settings(self) -> AppSettings:
        return self._settings

    def _output(self, value: Path) -> Path:
        output = Path(value).resolve(strict=False)
        try:
            output.relative_to(self._settings.artifact_root)
        except ValueError:
            raise _config_error(f"output_dir must be inside artifact_root: {output}") from None
        return output

    def _toolchain(self, profile_id: str) -> ToolchainProfile:
        try:
            return self._settings.toolchains[profile_id]
        except KeyError:
            raise _config_error(f"unknown toolchain profile {profile_id!r}") from None

    def _target(self, profile_id: str) -> TargetProfile:
        try:
            return self._settings.targets[profile_id]
        except KeyError:
            raise _config_error(f"unknown target profile {profile_id!r}") from None

    def _metrics(self, profile_id: str) -> MetricProfile:
        try:
            return self._settings.metrics[profile_id]
        except KeyError:
            raise _config_error(f"unknown metric profile {profile_id!r}") from None

    def build(self, request: BuildRequest):
        validate_benchmark(request.benchmark)
        output = self._output(request.output_dir)
        toolchain = self._toolchain(request.toolchain_profile_id)
        return self._build_service.build(replace(request, output_dir=output), toolchain)

    def build_from_config(self, path: Path):
        definition = load_benchmark_build_definition(Path(path))
        return self.build(
            BuildRequest(
                benchmark=definition.benchmark,
                toolchain_profile_id=definition.toolchain_profile_id,
                output_dir=self._settings.artifact_root / definition.output_subdir,
                force_rebuild=definition.force_rebuild,
            )
        )

    def run(self, request: RunRequest):
        validate_benchmark(request.benchmark)
        _validate_options(request.options)
        return self._run_workflow.run(
            replace(request, output_dir=self._output(request.output_dir)),
            toolchain=self._toolchain(request.toolchain_profile_id),
            target=self._target(request.target_profile_id),
            metrics=self._metrics(request.metric_profile_id),
        )

    def run_library(self, request: LibraryRunRequest):
        _validate_options(request.options)
        validate_library_request(request)
        return self._library_workflow.run(
            replace(request, output_dir=self._output(request.output_dir)),
            toolchain=self._toolchain(request.toolchain_profile_id),
            target=self._target(request.target_profile_id),
            metrics=self._metrics(request.metric_profile_id),
        )

    def prepare_offline_library(self, request: OfflinePrepareRequest):
        _validate_options(request.options)
        validate_offline_prepare_request(request)
        target = self._target(request.target_profile_id)
        if not isinstance(target, HdcTargetProfile):
            raise _config_error("offline prepare requires an HDC target profile")
        return self._offline_prepare.prepare(
            replace(request, output_dir=self._output(request.output_dir)),
            toolchain=self._toolchain(request.toolchain_profile_id),
            target=target,
            metrics=self._metrics(request.metric_profile_id),
        )

    def import_offline_library(self, request: OfflineImportRequest):
        return self._offline_import.run(replace(request, bundle_dir=Path(request.bundle_dir).resolve(strict=True), output_dir=self._output(request.output_dir)))

    def fit(self, request: FitRequest):
        return self._fitting_workflow.run(replace(request, output_dir=self._output(request.output_dir)))

    def validate(self, request: ValidationRequest):
        _validate_options(request.options)
        return self._validation_workflow.run(
            replace(request, output_dir=self._output(request.output_dir)),
            toolchain=self._toolchain(request.toolchain_profile_id),
            target_profile=self._target(request.target_profile_id),
            metrics=self._metrics(request.metric_profile_id),
        )

    def run_linearity(self, request: LinearityRequest):
        _validate_options(request.options)
        validate_linearity_request(request)
        return self._linearity_workflow.run(
            replace(request, output_dir=self._output(request.output_dir)),
            toolchain=self._toolchain(request.toolchain_profile_id),
            target=self._target(request.target_profile_id),
            metrics=self._metrics(request.metric_profile_id),
        )

    def analyze_library(self, request: AnalysisRequest):
        return self._analysis_workflow.run(replace(request, output_dir=self._output(request.output_dir)))

    def load_candidate_library(self, path: Path):
        return decode_candidate_library(self._json_store.read(Path(path).resolve(strict=True)))

    def load_fit_result(self, path: Path):
        return decode_fit_result(self._json_store.read(Path(path).resolve(strict=True)))


def create_application(settings: AppSettings) -> Application:
    from benchcomposer.bootstrap import build_application

    return build_application(settings)
