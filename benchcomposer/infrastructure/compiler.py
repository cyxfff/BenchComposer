from __future__ import annotations

import hashlib
from pathlib import Path

from benchcomposer.application.ports import ProcessExecutor, ProcessRequest
from benchcomposer.config.models import ToolchainProfile
from benchcomposer.domain.artifacts import BinaryArtifact, SourceArtifact
from benchcomposer.domain.errors import CompileError, ErrorContext


def compile_command(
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


class CCompiler:
    def __init__(self, executor: ProcessExecutor) -> None:
        self._executor = executor

    def compile(
        self,
        source: SourceArtifact,
        profile: ToolchainProfile,
        output_dir: Path,
    ) -> BinaryArtifact:
        root = Path(output_dir).resolve(strict=False)
        root.mkdir(parents=True, exist_ok=True)
        binary_path = root / "program"
        command = compile_command(source, profile, binary_path)
        try:
            result = self._executor.execute(ProcessRequest(argv=command, cwd=root))
        except Exception as exc:
            raise CompileError(
                "compiler process failed",
                context=ErrorContext(stage="compile", benchmark_id=source.benchmark_id, artifact_path=source.source_path),
                argv=command,
                stdout="",
                stderr="",
                cause=exc,
            ) from exc
        if result.return_code != 0 or not binary_path.is_file():
            raise CompileError(
                f"compiler exited with status {result.return_code}",
                context=ErrorContext(stage="compile", benchmark_id=source.benchmark_id, artifact_path=source.source_path),
                argv=command,
                stdout=result.stdout,
                stderr=result.stderr,
            )
        digest = hashlib.sha256(binary_path.read_bytes()).hexdigest()
        return BinaryArtifact(
            benchmark_id=source.benchmark_id,
            binary_path=binary_path,
            sha256=digest,
            source=source,
            toolchain_profile_id=profile.profile_id,
            compile_command=command,
        )

