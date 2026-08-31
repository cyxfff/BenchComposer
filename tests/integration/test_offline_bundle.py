import hashlib
import subprocess
from pathlib import Path

import pytest

from benchcomposer.application.build import BuildService
from benchcomposer.application.ports import OfflinePackCase
from benchcomposer.codegen.program import CProgramBuilder
from benchcomposer.codegen.data.registry import create_default_data_registry
from benchcomposer.codegen.instructions.registry import create_default_instruction_registry
from benchcomposer.config.loader import load_settings
from benchcomposer.domain.benchmark import ExecutionSpec, MemorySpec
from benchcomposer.domain.module import HotLoopSpec
from benchcomposer.domain.requests import BenchmarkDefaults, BuildRequest, RunOptions
from benchcomposer.infrastructure.compiler import CCompiler
from benchcomposer.infrastructure.offline.bundle import FilesystemOfflineBundlePackager
from benchcomposer.infrastructure.offline.importer import FilesystemOfflineBundleReader
from benchcomposer.infrastructure.process import SubprocessExecutor
from benchcomposer.suites.definitions import ModuleSweep, SuiteDefinition
from benchcomposer.suites.expansion import iter_suite_cases
from tests.unit.test_parsing import PROFILE


def build_bundle(tmp_path):
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config")
    toolchain = settings.toolchains["ohos_clang"]
    target = settings.targets["ohos_device"]
    case = next(
        iter_suite_cases(
            SuiteDefinition("offline_fixture", (ModuleSweep("hot", (HotLoopSpec(64, 0),)),)),
            defaults=BenchmarkDefaults(MemorySpec(), ExecutionSpec(5, 1), 1337),
        )
    )
    build = BuildService(CProgramBuilder(create_default_instruction_registry(), create_default_data_registry()), CCompiler(SubprocessExecutor())).build(
        BuildRequest(case.benchmark, toolchain.profile_id, tmp_path / "build"),
        toolchain,
    )
    bundle = FilesystemOfflineBundlePackager().package(
        bundle_id="00000000-0000-4000-8000-000000000001",
        suite_id="offline_fixture",
        cases=(OfflinePackCase(case.case_id, case.artifact_key, case.benchmark, build.binary, 0),),
        metrics=PROFILE,
        target=target,
        options=RunOptions(iterations=5, warmup_iterations=1, rounds=2, cpu_core=0),
        output_dir=tmp_path / "bundle",
    )
    return bundle, case


def test_offline_bundle_is_self_describing_and_missing_log_is_item_failure(tmp_path):
    bundle, case = build_bundle(tmp_path)
    imported = FilesystemOfflineBundleReader().read(bundle.bundle_dir)
    assert imported.suite_id == "offline_fixture"
    assert imported.cases[0].error is not None
    assert imported.cases[0].raw_run is None
    assert (bundle.bundle_dir / "run.sh").is_file()
    assert (bundle.bundle_dir / "settings.snapshot.json").is_file()


def test_offline_reader_accepts_verified_log_and_rejects_corrupt_binary(tmp_path):
    bundle, case = build_bundle(tmp_path)
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "combined_perf.log"
    text = fixture.read_text(encoding="utf-8").replace("fixture_bench", case.benchmark.benchmark_id)
    log = bundle.bundle_dir / "logs" / f"{case.artifact_key}.log"
    log.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(log.read_bytes()).hexdigest()
    (bundle.bundle_dir / "logs" / f"{case.artifact_key}.sha256").write_text(f"{digest}  {log.name}\n", encoding="utf-8")
    imported = FilesystemOfflineBundleReader().read(bundle.bundle_dir)
    assert imported.cases[0].error is None
    assert imported.cases[0].raw_run is not None
    binary = bundle.bundle_dir / "bin" / case.artifact_key / "program"
    binary.write_bytes(binary.read_bytes() + b"corrupt")
    with pytest.raises(Exception, match="binary checksum mismatch"):
        FilesystemOfflineBundleReader().read(bundle.bundle_dir)


def test_target_script_writes_importer_compatible_basename_checksum(tmp_path):
    bundle, _ = build_bundle(tmp_path)
    manifest_tsv = bundle.bundle_dir / "manifest.tsv"
    rows = manifest_tsv.read_text(encoding="utf-8").splitlines()
    fields = rows[1].split("\t")
    fields[7] = "0"  # Exercise packaging/checksum without launching the AArch64 binary.
    manifest_tsv.write_text("\n".join((rows[0], "\t".join(fields))) + "\n", encoding="utf-8")
    completed = subprocess.run(
        ["/bin/sh", "run.sh"],
        cwd=bundle.bundle_dir,
        text=True,
        capture_output=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    imported = FilesystemOfflineBundleReader().read(bundle.bundle_dir)
    assert imported.cases[0].error is None
    assert imported.cases[0].raw_run is not None
    checksum = (bundle.bundle_dir / "logs" / f"{imported.cases[0].artifact_key}.sha256").read_text(encoding="utf-8")
    assert "/" not in checksum.split("  ", 1)[1]
