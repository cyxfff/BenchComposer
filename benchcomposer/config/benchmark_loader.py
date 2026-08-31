from __future__ import annotations

import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import TypeVar

from benchcomposer.domain.benchmark import BenchmarkSpec, ExecutionSpec, MemorySpec, validate_benchmark
from benchcomposer.domain.data import (
    DataSpec,
    LineShufflePointerChainSpec,
    LinearPointerChainSpec,
    NodeStridePointerChainSpec,
    PageStridePointerChainSpec,
    RandomPointerChainSpec,
)
from benchcomposer.domain.enums import BlockLayout, ItlbMode, MemoryAdvice, MemoryAllocator
from benchcomposer.domain.errors import ConfigError, ErrorContext, SpecValidationError
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    InstructionSpec,
    ItlbWalkSpec,
    ModuleInstance,
)


EnumT = TypeVar("EnumT", bound=Enum)


@dataclass(frozen=True, slots=True)
class BenchmarkBuildDefinition:
    benchmark: BenchmarkSpec
    toolchain_profile_id: str
    output_subdir: Path
    force_rebuild: bool = False


def _error(path: str, detail: str, cause: BaseException | None = None) -> ConfigError:
    return ConfigError(
        f"{path}: {detail}", context=ErrorContext(stage="benchmark_config"), cause=cause
    )


def _table(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise _error(path, "must be a TOML table")
    return value


def _array(value: object, path: str) -> Sequence[object]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise _error(path, "must be an array of tables")
    return value


def _exact(value: Mapping[str, object], required: set[str], optional: set[str], path: str) -> None:
    missing = required - set(value)
    extra = set(value) - required - optional
    if missing or extra:
        raise _error(path, f"field mismatch missing={sorted(missing)} extra={sorted(extra)}")


def _text(value: object, path: str) -> str:
    if not isinstance(value, str) or not value:
        raise _error(path, "must be a non-empty string")
    return value


def _integer(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _error(path, "must be an integer")
    return value


def _boolean(value: object, path: str) -> bool:
    if not isinstance(value, bool):
        raise _error(path, "must be a boolean")
    return value


def _enum(enum_type: type[EnumT], value: object, path: str) -> EnumT:
    text = _text(value, path)
    try:
        return enum_type(text)
    except ValueError as exc:
        allowed = ", ".join(item.value for item in enum_type)
        raise _error(path, f"must be one of: {allowed}", exc) from exc


def _instruction(value: object, path: str) -> InstructionSpec:
    table = _table(value, path)
    family = _text(table.get("family"), f"{path}.family")
    if family == "hot_loop":
        _exact(table, {"family", "size_bytes"}, {"branch_pairs_per_unit"}, path)
        return HotLoopSpec(
            size_bytes=_integer(table["size_bytes"], f"{path}.size_bytes"),
            branch_pairs_per_unit=_integer(table.get("branch_pairs_per_unit", 3), f"{path}.branch_pairs_per_unit"),
        )
    if family == "block_chain":
        _exact(
            table,
            {"family", "block_count"},
            {"block_align_bytes", "direct_run_length", "branch_pairs_per_block", "layout"},
            path,
        )
        return BlockChainSpec(
            block_count=_integer(table["block_count"], f"{path}.block_count"),
            block_align_bytes=_integer(table.get("block_align_bytes", 64), f"{path}.block_align_bytes"),
            direct_run_length=_integer(table.get("direct_run_length", 1), f"{path}.direct_run_length"),
            branch_pairs_per_block=_integer(table.get("branch_pairs_per_block", 0), f"{path}.branch_pairs_per_block"),
            layout=_enum(BlockLayout, table.get("layout", "linear"), f"{path}.layout"),
        )
    if family == "itlb_walk":
        _exact(
            table,
            {"family", "function_count"},
            {"cache_lines_per_page", "mode", "direct_run_length"},
            path,
        )
        return ItlbWalkSpec(
            function_count=_integer(table["function_count"], f"{path}.function_count"),
            cache_lines_per_page=_integer(table.get("cache_lines_per_page", 1), f"{path}.cache_lines_per_page"),
            mode=_enum(ItlbMode, table.get("mode", "chain"), f"{path}.mode"),
            direct_run_length=_integer(table.get("direct_run_length", 0), f"{path}.direct_run_length"),
        )
    if family == "data_access_loop":
        _exact(table, {"family", "iteration_count"}, set(), path)
        return DataAccessLoopSpec(
            iteration_count=_integer(table["iteration_count"], f"{path}.iteration_count")
        )
    raise _error(f"{path}.family", f"unknown instruction family {family!r}")


def _data(value: object, path: str) -> DataSpec:
    table = _table(value, path)
    family = _text(table.get("family"), f"{path}.family")
    common = {"family", "page_count", "nodes_per_page"}
    if family == "node_stride_pointer_chain":
        _exact(table, common, {"node_stride"}, path)
    elif family == "page_stride_pointer_chain":
        _exact(table, common, {"page_stride"}, path)
    elif family in {"linear_pointer_chain", "line_shuffle_pointer_chain", "random_pointer_chain"}:
        _exact(table, common, set(), path)
    else:
        raise _error(f"{path}.family", f"unknown data family {family!r}")
    pages = _integer(table["page_count"], f"{path}.page_count")
    nodes = _integer(table["nodes_per_page"], f"{path}.nodes_per_page")
    if family == "linear_pointer_chain":
        return LinearPointerChainSpec(pages, nodes)
    if family == "node_stride_pointer_chain":
        return NodeStridePointerChainSpec(
            pages,
            nodes,
            _integer(table.get("node_stride", 1), f"{path}.node_stride"),
        )
    if family == "page_stride_pointer_chain":
        return PageStridePointerChainSpec(
            pages,
            nodes,
            _integer(table.get("page_stride", 1), f"{path}.page_stride"),
        )
    if family == "line_shuffle_pointer_chain":
        return LineShufflePointerChainSpec(pages, nodes)
    return RandomPointerChainSpec(pages, nodes)


def _module(value: object, path: str) -> ModuleInstance:
    table = _table(value, path)
    _exact(
        table,
        {"instance_id", "template_id", "instruction"},
        {"repeat_count", "data"},
        path,
    )
    data_value = table.get("data")
    return ModuleInstance(
        instance_id=_text(table["instance_id"], f"{path}.instance_id"),
        template_id=_text(table["template_id"], f"{path}.template_id"),
        instruction=_instruction(table["instruction"], f"{path}.instruction"),
        repeat_count=_integer(table.get("repeat_count", 1), f"{path}.repeat_count"),
        data=None if data_value is None else _data(data_value, f"{path}.data"),
    )


def load_benchmark_build_definition(path: Path) -> BenchmarkBuildDefinition:
    requested_path = Path(path)
    try:
        config_path = requested_path.resolve(strict=True)
        with config_path.open("rb") as handle:
            document = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise _error(str(requested_path), "could not read TOML", exc) from exc
    _exact(document, {"schema_version", "build", "benchmark"}, set(), str(config_path))
    if _integer(document["schema_version"], "schema_version") != 1:
        raise _error("schema_version", "must be integer 1")

    build = _table(document["build"], "build")
    _exact(build, {"toolchain_profile_id"}, {"output_subdir", "force_rebuild"}, "build")
    benchmark = _table(document["benchmark"], "benchmark")
    _exact(benchmark, {"benchmark_id", "modules"}, {"seed", "memory", "execution"}, "benchmark")

    benchmark_id = _text(benchmark["benchmark_id"], "benchmark.benchmark_id")
    raw_modules = _array(benchmark["modules"], "benchmark.modules")
    modules = tuple(_module(item, f"benchmark.modules[{index}]") for index, item in enumerate(raw_modules))

    memory_value = _table(benchmark.get("memory", {}), "benchmark.memory")
    _exact(memory_value, set(), {"allocator", "advice", "arena_gap_bytes", "arena_hint_address", "prefault"}, "benchmark.memory")
    hint_value = memory_value.get("arena_hint_address")
    memory = MemorySpec(
        allocator=_enum(MemoryAllocator, memory_value.get("allocator", "posix"), "benchmark.memory.allocator"),
        advice=_enum(MemoryAdvice, memory_value.get("advice", "default"), "benchmark.memory.advice"),
        arena_gap_bytes=_integer(memory_value.get("arena_gap_bytes", 0), "benchmark.memory.arena_gap_bytes"),
        arena_hint_address=None if hint_value is None else _integer(hint_value, "benchmark.memory.arena_hint_address"),
        prefault=_boolean(memory_value.get("prefault", False), "benchmark.memory.prefault"),
    )

    execution_value = _table(benchmark.get("execution", {}), "benchmark.execution")
    _exact(execution_value, set(), {"default_iterations", "warmup_iterations"}, "benchmark.execution")
    execution = ExecutionSpec(
        default_iterations=_integer(execution_value.get("default_iterations", 10_000), "benchmark.execution.default_iterations"),
        warmup_iterations=_integer(execution_value.get("warmup_iterations", 0), "benchmark.execution.warmup_iterations"),
    )
    spec = BenchmarkSpec(
        benchmark_id=benchmark_id,
        modules=modules,
        memory=memory,
        execution=execution,
        seed=_integer(benchmark.get("seed", 1337), "benchmark.seed"),
    )
    try:
        validate_benchmark(spec)
    except SpecValidationError as exc:
        raise _error("benchmark", str(exc), exc) from exc

    output_text = _text(build.get("output_subdir", benchmark_id), "build.output_subdir")
    output_subdir = Path(output_text)
    if output_subdir.is_absolute() or ".." in output_subdir.parts or output_subdir == Path("."):
        raise _error("build.output_subdir", "must be a safe relative path")
    return BenchmarkBuildDefinition(
        benchmark=spec,
        toolchain_profile_id=_text(build["toolchain_profile_id"], "build.toolchain_profile_id"),
        output_subdir=output_subdir,
        force_rebuild=_boolean(build.get("force_rebuild", False), "build.force_rebuild"),
    )
