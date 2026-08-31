from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path

from benchcomposer.application.ports import Compiler
from benchcomposer.codegen.program import CProgramBuilder
from benchcomposer.codegen.writer import write_source_artifact
from benchcomposer.config.models import ToolchainProfile
from benchcomposer.domain.artifacts import BinaryArtifact, SourceArtifact
from benchcomposer.domain.requests import BuildRequest
from benchcomposer.domain.results import BuildResult


def _profile_payload(profile: ToolchainProfile) -> dict[str, object]:
    return {
        "profile_id": profile.profile_id,
        "compiler": profile.compiler,
        "target": profile.target,
        "sysroot": None if profile.sysroot is None else profile.sysroot.as_posix(),
        "optimization_level": profile.optimization_level,
        "cflags": list(profile.cflags),
        "ldflags": list(profile.ldflags),
    }


def _expected_compile_command(
    source: SourceArtifact,
    profile: ToolchainProfile,
    binary_path: Path,
) -> tuple[str, ...]:
    command = [profile.compiler]
    if profile.target is not None:
        command.append(f"--target={profile.target}")
    if profile.sysroot is not None:
        command.append(f"--sysroot={profile.sysroot.as_posix()}")
    command.extend(("-std=gnu11", f"-O{profile.optimization_level}"))
    command.extend(profile.cflags)
    command.extend(("-o", binary_path.as_posix(), source.source_path.as_posix()))
    command.extend(profile.ldflags)
    return tuple(command)


def _atomic_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


class BuildService:
    def __init__(
        self,
        program_builder: CProgramBuilder,
        compiler: Compiler,
    ) -> None:
        self._program_builder = program_builder
        self._compiler = compiler

    def generate_source(self, request: BuildRequest) -> SourceArtifact:
        program = self._program_builder.build(request.benchmark)
        return write_source_artifact(program, request.output_dir.resolve(strict=False) / "source")

    def build(self, request: BuildRequest, profile: ToolchainProfile) -> BuildResult:
        source = self.generate_source(request)
        build_dir = request.output_dir.resolve(strict=False) / "build"
        cached = None
        if not request.force_rebuild:
            metadata_path = build_dir / "build.json"
            binary_path = build_dir / "program"
            try:
                payload = json.loads(metadata_path.read_text(encoding="utf-8"))
                expected_command = _expected_compile_command(source, profile, binary_path)
                valid = (
                    set(payload) == {"schema_version", "build_id", "benchmark_id", "source_sha256", "binary_sha256", "toolchain", "compile_command"}
                    and payload["schema_version"] == 1
                    and payload["benchmark_id"] == source.benchmark_id
                    and payload["source_sha256"] == source.sha256
                    and payload["toolchain"] == _profile_payload(profile)
                    and tuple(payload["compile_command"]) == expected_command
                    and binary_path.is_file()
                    and hashlib.sha256(binary_path.read_bytes()).hexdigest() == payload["binary_sha256"]
                )
                if valid:
                    binary = BinaryArtifact(
                        source.benchmark_id,
                        binary_path,
                        payload["binary_sha256"],
                        source,
                        profile.profile_id,
                        expected_command,
                    )
                    cached = BuildResult(1, payload["build_id"], request.benchmark, binary)
            except Exception:
                cached = None
        if cached is not None:
            return cached
        binary = self._compiler.compile(source, profile, build_dir)
        build_id = str(uuid.uuid4())
        _atomic_json(
            build_dir / "build.json",
            {
                "schema_version": 1,
                "build_id": build_id,
                "benchmark_id": request.benchmark.benchmark_id,
                "source_sha256": source.sha256,
                "binary_sha256": binary.sha256,
                "toolchain": _profile_payload(profile),
                "compile_command": list(binary.compile_command),
            },
        )
        return BuildResult(1, build_id, request.benchmark, binary)
