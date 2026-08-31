from __future__ import annotations

from dataclasses import dataclass

from benchcomposer.domain.enums import MemoryAdvice, MemoryAllocator
from benchcomposer.domain.errors import ErrorContext, SpecValidationError
from benchcomposer.domain.module import ModuleInstance, validate_module, validate_public_id


@dataclass(frozen=True, slots=True)
class MemorySpec:
    allocator: MemoryAllocator = MemoryAllocator.POSIX
    advice: MemoryAdvice = MemoryAdvice.DEFAULT
    arena_gap_bytes: int = 0
    arena_hint_address: int | None = None
    prefault: bool = False


@dataclass(frozen=True, slots=True)
class ExecutionSpec:
    default_iterations: int = 10_000
    warmup_iterations: int = 0


@dataclass(frozen=True, slots=True)
class BenchmarkSpec:
    benchmark_id: str
    modules: tuple[ModuleInstance, ...]
    memory: MemorySpec = MemorySpec()
    execution: ExecutionSpec = ExecutionSpec()
    seed: int = 1337

    def __post_init__(self) -> None:
        object.__setattr__(self, "modules", tuple(self.modules))


def _invalid(path: str, detail: str) -> SpecValidationError:
    return SpecValidationError(
        f"{path}: {detail}", context=ErrorContext(stage="spec_validation")
    )


def validate_memory(spec: MemorySpec, path: str = "memory") -> None:
    if not isinstance(spec, MemorySpec):
        raise _invalid(path, "must be MemorySpec")
    if isinstance(spec.arena_gap_bytes, bool) or not isinstance(spec.arena_gap_bytes, int):
        raise _invalid(f"{path}.arena_gap_bytes", "must be an integer")
    if spec.arena_gap_bytes < 0 or spec.arena_gap_bytes % 64:
        raise _invalid(f"{path}.arena_gap_bytes", "must be >= 0 and divisible by 64")
    hint = spec.arena_hint_address
    if hint is not None:
        if isinstance(hint, bool) or not isinstance(hint, int) or hint <= 0 or hint % 4096:
            raise _invalid(f"{path}.arena_hint_address", "must be positive and 4096-aligned")
    if spec.allocator is MemoryAllocator.POSIX:
        if spec.arena_gap_bytes != 0:
            raise _invalid(f"{path}.arena_gap_bytes", "must be 0 for posix allocator")
        if hint is not None:
            raise _invalid(f"{path}.arena_hint_address", "must be None for posix allocator")
    if not isinstance(spec.prefault, bool):
        raise _invalid(f"{path}.prefault", "must be bool")


def validate_execution(spec: ExecutionSpec, path: str = "execution") -> None:
    if not isinstance(spec, ExecutionSpec):
        raise _invalid(path, "must be ExecutionSpec")
    if isinstance(spec.default_iterations, bool) or not isinstance(spec.default_iterations, int) or spec.default_iterations < 1:
        raise _invalid(f"{path}.default_iterations", "must be an integer >= 1")
    if isinstance(spec.warmup_iterations, bool) or not isinstance(spec.warmup_iterations, int) or spec.warmup_iterations < 0:
        raise _invalid(f"{path}.warmup_iterations", "must be an integer >= 0")


def validate_benchmark(spec: BenchmarkSpec) -> None:
    if not isinstance(spec, BenchmarkSpec):
        raise _invalid("benchmark", "must be BenchmarkSpec")
    validate_public_id(spec.benchmark_id, "benchmark_id")
    if not spec.modules:
        raise _invalid("modules", "must not be empty")
    seen: set[str] = set()
    for index, module in enumerate(spec.modules):
        validate_module(module, f"modules[{index}]")
        if module.instance_id in seen:
            raise _invalid(f"modules[{index}].instance_id", "must be unique")
        seen.add(module.instance_id)
    validate_memory(spec.memory)
    validate_execution(spec.execution)
    if isinstance(spec.seed, bool) or not isinstance(spec.seed, int) or not 0 <= spec.seed <= 2**32 - 1:
        raise _invalid("seed", "must be an integer in [0, 2**32-1]")

