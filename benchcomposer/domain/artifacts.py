from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class SourceArtifact:
    benchmark_id: str
    source_path: Path
    metadata_path: Path
    sha256: str


@dataclass(frozen=True, slots=True)
class BinaryArtifact:
    benchmark_id: str
    binary_path: Path
    sha256: str
    source: SourceArtifact
    toolchain_profile_id: str
    compile_command: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "compile_command", tuple(self.compile_command))


@dataclass(frozen=True, slots=True)
class RawRunArtifact:
    run_id: str
    benchmark_id: str
    run_dir: Path
    combined_log_path: Path
    exit_code: int
    duration_seconds: float | None


@dataclass(frozen=True, slots=True)
class OfflineBundleArtifact:
    bundle_id: str
    bundle_dir: Path
    manifest_path: Path
    manifest_sha256: str

