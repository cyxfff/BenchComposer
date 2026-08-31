import json
from pathlib import Path

from benchcomposer.application.build import BuildService
from benchcomposer.codegen.program import CProgramBuilder
from benchcomposer.codegen.data.registry import create_default_data_registry
from benchcomposer.codegen.instructions.registry import create_default_instruction_registry
from benchcomposer.config.loader import load_settings
from benchcomposer.domain.benchmark import BenchmarkSpec
from benchcomposer.domain.module import HotLoopSpec, ModuleInstance
from benchcomposer.domain.requests import BuildRequest
from benchcomposer.infrastructure.compiler import CCompiler
from benchcomposer.infrastructure.process import SubprocessExecutor


def test_build_service_compiles_and_hits_verified_cache(tmp_path):
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config")
    profile = settings.toolchains["ohos_clang"]
    service = BuildService(
        CProgramBuilder(create_default_instruction_registry(), create_default_data_registry()),
        CCompiler(SubprocessExecutor()),
    )
    spec = BenchmarkSpec("build_cache", (ModuleInstance("m0", "hot", HotLoopSpec(64, 0)),))
    request = BuildRequest(spec, profile.profile_id, tmp_path)
    first = service.build(request, profile)
    second = service.build(request, profile)
    assert first.build_id == second.build_id
    assert first.binary.sha256 == second.binary.sha256
    assert second.binary.binary_path.is_file()
    assert (tmp_path / "build" / "build.json").is_file()

    metadata_path = tmp_path / "build" / "build.json"
    payload = json.loads(metadata_path.read_text(encoding="utf-8"))
    payload["compile_command"].append("-DBROKEN_CACHE_RECORD=1")
    metadata_path.write_text(json.dumps(payload), encoding="utf-8")
    rebuilt = service.build(request, profile)
    assert rebuilt.build_id != first.build_id
