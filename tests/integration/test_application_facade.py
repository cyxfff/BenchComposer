from pathlib import Path

import pytest

from benchcomposer.api import create_application
from benchcomposer.application.workflows.analysis import AnalysisRequest
from benchcomposer.application.workflows.fitting import FitRequest
from benchcomposer.application.workflows.offline import OfflinePrepareRequest
from benchcomposer.config.loader import load_settings
from benchcomposer.config.models import AppSettings
from benchcomposer.domain.benchmark import BenchmarkSpec, ExecutionSpec, MemorySpec
from benchcomposer.domain.module import HotLoopSpec, ModuleInstance
from benchcomposer.domain.requests import BenchmarkDefaults, BuildRequest, RunOptions
from benchcomposer.fitting.target import FitTarget
from benchcomposer.suites.definitions import ModuleSweep, SuiteDefinition
from tests.unit.test_fitting_math import fit_config, library, record
from tests.unit.test_parsing import PROFILE


def application(tmp_path):
    root = Path(__file__).resolve().parents[2]
    original = load_settings(root / "config")
    settings = AppSettings(
        project_root=tmp_path,
        artifact_root=tmp_path / "artifacts",
        matplotlib_style="default",
        toolchains=original.toolchains,
        targets=original.targets,
        metrics={PROFILE.profile_id: PROFILE},
    )
    return create_application(settings)


def test_facade_build_fit_load_and_analysis(tmp_path):
    app = application(tmp_path)
    spec = BenchmarkSpec("facade_build", (ModuleInstance("m0", "hot", HotLoopSpec(64, 0)),))
    build = app.build(BuildRequest(spec, "ohos_clang", tmp_path / "artifacts" / "build"))
    assert build.binary.binary_path.is_file()
    candidates = library(record(0, 100, 10), record(1, 100, 50))
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    fitted = app.fit(FitRequest(candidates, target, fit_config(), tmp_path / "artifacts" / "fit"))
    loaded = app.load_fit_result(fitted.reports.json_path)
    assert loaded.computation.solutions[0].candidate_indices == fitted.computation.solutions[0].candidate_indices
    analysis = app.analyze_library(AnalysisRequest(candidates, None, None, tmp_path / "artifacts" / "analysis"))
    assert analysis.clusters
    assert analysis.reports.json_path.is_file()
    with pytest.raises(Exception, match="inside artifact_root"):
        app.build(BuildRequest(spec, "ohos_clang", tmp_path / "outside"))


def test_facade_builds_multi_module_file_without_manual_domain_construction(tmp_path):
    root = Path(__file__).resolve().parents[2]
    app = application(tmp_path)
    result = app.build_from_config(root / "config" / "benchmarks" / "multi_module.toml")
    assert len(result.benchmark.modules) == 3
    assert result.binary.binary_path == tmp_path / "artifacts" / "multi_module" / "build" / "program"
    assert result.binary.binary_path.is_file()


def test_facade_prepares_offline_bundle_without_connecting_device(tmp_path):
    app = application(tmp_path)
    request = OfflinePrepareRequest(
        suite=SuiteDefinition("facade_offline", (ModuleSweep("hot", (HotLoopSpec(64, 0),)),)),
        defaults=BenchmarkDefaults(MemorySpec(), ExecutionSpec(5, 1), 1337),
        toolchain_profile_id="ohos_clang",
        target_profile_id="ohos_device",
        metric_profile_id=PROFILE.profile_id,
        output_dir=tmp_path / "artifacts" / "offline",
        options=RunOptions(rounds=1),
        cpu_cores=(0,),
    )
    result = app.prepare_offline_library(request)
    assert result.case_count == 1
    assert result.bundle.manifest_path.is_file()
    assert (result.bundle.bundle_dir / "run.sh").is_file()
