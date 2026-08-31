from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from benchcomposer.domain.benchmark import BenchmarkSpec, ExecutionSpec, MemorySpec


@dataclass(frozen=True, slots=True)
class BuildRequest:
    benchmark: BenchmarkSpec
    toolchain_profile_id: str
    output_dir: Path
    force_rebuild: bool = False


@dataclass(frozen=True, slots=True)
class RunOptions:
    iterations: int | None = None
    warmup_iterations: int | None = None
    rounds: int = 1
    cpu_core: int = 0
    timeout_seconds: float | None = None


@dataclass(frozen=True, slots=True)
class RunRequest:
    benchmark: BenchmarkSpec
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions = RunOptions()
    force_rebuild: bool = False


@dataclass(frozen=True, slots=True)
class BenchmarkDefaults:
    memory: MemorySpec
    execution: ExecutionSpec
    seed: int

