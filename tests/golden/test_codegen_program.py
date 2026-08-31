import json
import subprocess
from pathlib import Path

import pytest

from benchcomposer.codegen.program import CProgramBuilder
from benchcomposer.codegen.data.registry import create_default_data_registry
from benchcomposer.codegen.instructions.registry import create_default_instruction_registry
from benchcomposer.codegen.writer import write_source_artifact
from benchcomposer.domain.benchmark import BenchmarkSpec, ExecutionSpec
from benchcomposer.domain.enums import BlockLayout, ItlbMode
from benchcomposer.domain.data import RandomPointerChainSpec
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    ItlbWalkSpec,
    ModuleInstance,
)


def modules():
    return (
        ModuleInstance("m0", "hot", HotLoopSpec(128, 1)),
        ModuleInstance("m1", "cold_chain", BlockChainSpec(4, 64, 2, 1, BlockLayout.FULL_SHUFFLE)),
        ModuleInstance("m2", "itlb", ItlbWalkSpec(4, 1, ItlbMode.CHAIN, 2)),
        ModuleInstance(
            "m3",
            "data_pressure",
            DataAccessLoopSpec(8),
            data=RandomPointerChainSpec(2, 8),
        ),
    )


def test_program_is_deterministic_and_metadata_has_sixteen_slots(tmp_path):
    spec = BenchmarkSpec("golden", modules(), execution=ExecutionSpec(3, 1))
    builder = CProgramBuilder(create_default_instruction_registry(), create_default_data_registry())
    first = builder.build(spec)
    second = builder.build(spec)
    assert first.source == second.source
    assert first.metadata == second.metadata
    assert "BCLOG" in first.source
    assert "run_m0_once" in first.source
    assert "ldr x11, [x11]" in first.source
    for instance in first.metadata["instances"]:
        for kernel in instance["kernels"]:
            for unit in kernel["units"]:
                assert len(unit["slots"]) == 16
    artifact = write_source_artifact(first, tmp_path)
    payload = json.loads(artifact.metadata_path.read_text())
    assert payload["source_sha256"] == artifact.sha256


def test_generated_program_compiles_with_migrated_aarch64_toolchain(tmp_path):
    compiler = Path("/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/native/llvm/bin/clang")
    sysroot = Path("/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/native/sysroot")
    if not compiler.exists() or not sysroot.exists():
        pytest.skip("migrated DevEco toolchain is unavailable")
    source = CProgramBuilder(create_default_instruction_registry(), create_default_data_registry()).build(BenchmarkSpec("compile_smoke", modules())).source
    source_path = tmp_path / "program.c"
    binary_path = tmp_path / "program"
    source_path.write_text(source, encoding="ascii")
    result = subprocess.run(
        [
            str(compiler),
            "--target=aarch64-linux-ohos",
            f"--sysroot={sysroot}",
            "-std=gnu11",
            "-O0",
            "-o",
            str(binary_path),
            str(source_path),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert binary_path.exists()
