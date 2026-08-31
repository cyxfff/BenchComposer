from pathlib import Path

from benchcomposer.application.workflows.library import LibraryRunRequest, ModuleLibraryWorkflow
from benchcomposer.application.workflows.linearity import CombinationCase, LinearityRequest, LinearityWorkflow
from benchcomposer.application.workflows.validation import build_validation_benchmark
from benchcomposer.config.loader import load_settings
from benchcomposer.domain.artifacts import BinaryArtifact, RawRunArtifact, SourceArtifact
from benchcomposer.domain.benchmark import ExecutionSpec, MemorySpec
from benchcomposer.domain.enums import ItemStatus
from benchcomposer.domain.module import HotLoopSpec, ModuleInstance
from benchcomposer.domain.requests import BenchmarkDefaults, RunOptions
from benchcomposer.domain.results import BenchmarkRunResult, MetricVector, ReportArtifacts, RuntimeSummary
from benchcomposer.fitting.models import FitResult
from benchcomposer.fitting.serialization import decode_fit_result, encode_fit_result
from benchcomposer.fitting.solver import solve_fit
from benchcomposer.fitting.target import FitTarget
from benchcomposer.suites.definitions import ModuleSweep, SuiteDefinition
from tests.unit.test_fitting_math import fit_config, library, record
from tests.unit.test_parsing import PROFILE


class NoopReports:
    def _render(self, output_dir):
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / "result.json"
        path.write_text("{}\n")
        return ReportArtifacts(path)

    render_run = lambda self, result, output_dir: self._render(output_dir)
    render_library = lambda self, result, output_dir: self._render(output_dir)
    render_fit = lambda self, result, output_dir: self._render(output_dir)
    render_validation = lambda self, result, output_dir: self._render(output_dir)
    render_linearity = lambda self, result, output_dir: self._render(output_dir)
    render_analysis = lambda self, result, output_dir: self._render(output_dir)


class FakeExecution:
    def __init__(self, root, fail_size=None):
        self.root = root
        self.fail_size = fail_size

    def run(self, request, *, workflow_id, toolchain, target, metrics):
        if self.fail_size is not None and any(getattr(module.instruction, "size_bytes", None) == self.fail_size for module in request.benchmark.modules):
            raise RuntimeError("synthetic run failure")
        instructions = 0
        branches = 0
        for module in request.benchmark.modules:
            size = getattr(module.instruction, "size_bytes", 64)
            instructions += size
            branches += size // 64 * 10
        source = SourceArtifact(request.benchmark.benchmark_id, self.root / "program.c", self.root / "metadata.json", "0" * 64)
        binary = BinaryArtifact(request.benchmark.benchmark_id, self.root / "program", "1" * 64, source, toolchain.profile_id, (toolchain.compiler,))
        raw = RawRunArtifact("00000000-0000-4000-8000-000000000002", request.benchmark.benchmark_id, self.root, self.root / "combined.log", 0, 1.0)
        counts = {event: 0 for event in metrics.canonical_events}
        counts["instructions:u"] = instructions
        if "br_retired:u" in counts:
            counts["br_retired:u"] = branches
        derived = {"br_retired_mpki": branches / instructions * 1000}
        return BenchmarkRunResult(1, workflow_id, raw.run_id, request.benchmark, binary, raw, MetricVector(counts), MetricVector(derived), RuntimeSummary(request.options.iterations or request.benchmark.execution.default_iterations, request.options.warmup_iterations or 0, 1, request.options.rounds, len(metrics.event_groups), 1.0), None)


def profiles():
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config")
    return settings.toolchains["ohos_clang"], settings.targets["ohos_device"]


def test_library_workflow_preserves_suite_order_and_records_partial_failure(tmp_path):
    toolchain, target = profiles()
    suite = SuiteDefinition("workflow_library", (ModuleSweep("hot", (HotLoopSpec(64, 0), HotLoopSpec(128, 0))),))
    request = LibraryRunRequest(suite, BenchmarkDefaults(MemorySpec(), ExecutionSpec(1, 0), 1), toolchain.profile_id, target.profile_id, PROFILE.profile_id, tmp_path, RunOptions(iterations=1, warmup_iterations=0), jobs=2, cpu_cores=(0, 1))
    result = ModuleLibraryWorkflow(FakeExecution(tmp_path, fail_size=128), NoopReports()).run(request, toolchain=toolchain, target=target, metrics=PROFILE)
    assert [item.status for item in result.items] == [ItemStatus.SUCCESS, ItemStatus.FAILED]
    assert len(result.candidate_library.candidates) == 1


def test_linearity_expected_counts_are_summed_before_derived_metrics(tmp_path):
    toolchain, target = profiles()
    modules = (ModuleInstance("m0", "hot", HotLoopSpec(64, 0)), ModuleInstance("m1", "hot", HotLoopSpec(128, 0)))
    request = LinearityRequest((CombinationCase("combo", modules, ((1, 0),)),), BenchmarkDefaults(MemorySpec(), ExecutionSpec(1, 0), 1), toolchain.profile_id, target.profile_id, PROFILE.profile_id, tmp_path, RunOptions(iterations=1, warmup_iterations=0))
    result = LinearityWorkflow(FakeExecution(tmp_path), NoopReports()).run(request, toolchain=toolchain, target=target, metrics=PROFILE)
    case = result.cases[0]
    assert [item.module_order for item in case.combined_results] == [(0, 1), (1, 0)]
    comparison = next(item for item in case.combined_results[0].comparisons if item.metric == "br_retired:u")
    assert comparison.expected == 30
    assert comparison.observed == 30
    assert comparison.relative_error == 0


def test_loaded_fit_result_builds_identical_validation_benchmark():
    candidates = library(record(0, 100, 10), record(1, 100, 50))
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    config = fit_config()
    direct = FitResult(2, "target_20260101T000000000000Z_12345678", target, config, solve_fit(candidates, target, config))
    loaded = decode_fit_result(encode_fit_result(direct))
    defaults = BenchmarkDefaults(MemorySpec(), ExecutionSpec(10, 1), 1337)
    assert build_validation_benchmark(direct, solution_rank=0, defaults=defaults) == build_validation_benchmark(loaded, solution_rank=0, defaults=defaults)
