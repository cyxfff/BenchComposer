from __future__ import annotations

from benchcomposer.api import Application
from benchcomposer.application.build import BuildService
from benchcomposer.application.execution import ExecutionService
from benchcomposer.application.workflows.analysis import AnalysisWorkflow
from benchcomposer.application.workflows.fitting import FittingWorkflow
from benchcomposer.application.workflows.library import ModuleLibraryWorkflow
from benchcomposer.application.workflows.linearity import LinearityWorkflow
from benchcomposer.application.workflows.offline import OfflineBundleService, OfflineImportWorkflow
from benchcomposer.application.workflows.run import BenchmarkRunWorkflow
from benchcomposer.application.workflows.validation import ValidationWorkflow
from benchcomposer.codegen.program import CProgramBuilder
from benchcomposer.codegen.data.registry import create_default_data_registry
from benchcomposer.codegen.instructions.registry import create_default_instruction_registry
from benchcomposer.config.models import HdcTargetProfile, AppSettings, validate_settings
from benchcomposer.infrastructure.compiler import CCompiler
from benchcomposer.infrastructure.hdc import CommandHdcTransport
from benchcomposer.infrastructure.offline.bundle import FilesystemOfflineBundlePackager
from benchcomposer.infrastructure.offline.importer import FilesystemOfflineBundleReader
from benchcomposer.infrastructure.parsing.run_log import CombinedRunLogParser
from benchcomposer.infrastructure.process import SubprocessExecutor
from benchcomposer.infrastructure.runners.hdc_perf import DispatchingHdcPerfRunner, HdcPerfRunner
from benchcomposer.infrastructure.runners.local_perf import LocalPerfRunner
from benchcomposer.infrastructure.storage.csv_store import AtomicCsvStore
from benchcomposer.infrastructure.storage.json_store import AtomicJsonStore
from benchcomposer.reporting.reports import ReportService


def build_application(settings: AppSettings) -> Application:
    validate_settings(settings)
    process = SubprocessExecutor()
    instruction_registry = create_default_instruction_registry()
    data_registry = create_default_data_registry()
    program_builder = CProgramBuilder(instruction_registry, data_registry)
    compiler = CCompiler(process)
    build_service = BuildService(program_builder, compiler)
    local_runner = LocalPerfRunner()
    hdc_runners = {
        profile_id: HdcPerfRunner(CommandHdcTransport(profile, process), profile_id)
        for profile_id, profile in settings.targets.items()
        if isinstance(profile, HdcTargetProfile)
    }
    hdc_runner = DispatchingHdcPerfRunner(hdc_runners)
    parser = CombinedRunLogParser()
    execution = ExecutionService(build_service, local_runner, hdc_runner, parser)
    json_store = AtomicJsonStore()
    csv_store = AtomicCsvStore()
    reports = ReportService(settings.matplotlib_style, json_store, csv_store)
    run_workflow = BenchmarkRunWorkflow(execution, reports)
    library_workflow = ModuleLibraryWorkflow(execution, reports)
    offline_prepare = OfflineBundleService(build_service, FilesystemOfflineBundlePackager())
    offline_import = OfflineImportWorkflow(FilesystemOfflineBundleReader(), execution, reports)
    fitting_workflow = FittingWorkflow(reports)
    validation_workflow = ValidationWorkflow(execution, reports)
    linearity_workflow = LinearityWorkflow(execution, reports)
    analysis_workflow = AnalysisWorkflow(reports)
    return Application(
        settings=settings,
        build_service=build_service,
        run_workflow=run_workflow,
        library_workflow=library_workflow,
        offline_prepare=offline_prepare,
        offline_import=offline_import,
        fitting_workflow=fitting_workflow,
        validation_workflow=validation_workflow,
        linearity_workflow=linearity_workflow,
        analysis_workflow=analysis_workflow,
        json_store=json_store,
    )
