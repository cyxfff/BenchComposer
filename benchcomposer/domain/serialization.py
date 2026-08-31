from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

from benchcomposer.domain.benchmark import (
    BenchmarkSpec,
    ExecutionSpec,
    MemorySpec,
    validate_benchmark,
)
from benchcomposer.domain.case import blueprint_from_module, decode_case_id, encode_case_id
from benchcomposer.domain.data import (
    DataSpec,
    LineShufflePointerChainSpec,
    LinearPointerChainSpec,
    NodeStridePointerChainSpec,
    PageStridePointerChainSpec,
    RandomPointerChainSpec,
    data_family,
)
from benchcomposer.domain.enums import BlockLayout, ItlbMode, MemoryAdvice, MemoryAllocator
from benchcomposer.domain.errors import ErrorContext, SerializationError
from benchcomposer.domain.metrics import CANONICAL_RAW_EVENTS
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    ItlbWalkSpec,
    ModuleInstance,
    validate_module,
    validate_public_id,
)
from benchcomposer.domain.results import CandidateLibrary, CandidateRecord, MetricVector


def _error(message: str, cause: BaseException | None = None) -> SerializationError:
    return SerializationError(
        message,
        context=ErrorContext(stage="serialization"),
        cause=cause,
    )


def _object(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise _error(f"{path}: expected an object with string keys")
    return value


def _fields(value: Mapping[str, object], expected: set[str], path: str) -> None:
    actual = set(value)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise _error(f"{path}: field mismatch missing={missing} extra={extra}")


def _string(value: object, path: str) -> str:
    if not isinstance(value, str):
        raise _error(f"{path}: expected string")
    return value


def _integer(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _error(f"{path}: expected integer")
    return value


def _number(value: object, path: str) -> int | float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _error(f"{path}: expected number")
    if not math.isfinite(float(value)):
        raise _error(f"{path}: expected finite number")
    return value


def encode_instruction(spec: object) -> Mapping[str, object]:
    if isinstance(spec, HotLoopSpec):
        return {
            "family": "hot_loop",
            "size_bytes": spec.size_bytes,
            "branch_pairs_per_unit": spec.branch_pairs_per_unit,
        }
    if isinstance(spec, BlockChainSpec):
        return {
            "family": "block_chain",
            "block_count": spec.block_count,
            "block_align_bytes": spec.block_align_bytes,
            "direct_run_length": spec.direct_run_length,
            "branch_pairs_per_block": spec.branch_pairs_per_block,
            "layout": spec.layout.value,
        }
    if isinstance(spec, ItlbWalkSpec):
        return {
            "family": "itlb_walk",
            "function_count": spec.function_count,
            "cache_lines_per_page": spec.cache_lines_per_page,
            "mode": spec.mode.value,
            "direct_run_length": spec.direct_run_length,
        }
    if isinstance(spec, DataAccessLoopSpec):
        return {"family": "data_access_loop", "iteration_count": spec.iteration_count}
    raise _error(f"instruction: unsupported type {type(spec).__name__}")


def decode_instruction(payload: object, path: str = "instruction"):
    value = _object(payload, path)
    family = _string(value.get("family"), f"{path}.family")
    try:
        if family == "hot_loop":
            _fields(value, {"family", "size_bytes", "branch_pairs_per_unit"}, path)
            return HotLoopSpec(
                _integer(value["size_bytes"], f"{path}.size_bytes"),
                _integer(value["branch_pairs_per_unit"], f"{path}.branch_pairs_per_unit"),
            )
        if family == "block_chain":
            _fields(
                value,
                {"family", "block_count", "block_align_bytes", "direct_run_length", "branch_pairs_per_block", "layout"},
                path,
            )
            return BlockChainSpec(
                block_count=_integer(value["block_count"], f"{path}.block_count"),
                block_align_bytes=_integer(value["block_align_bytes"], f"{path}.block_align_bytes"),
                direct_run_length=_integer(value["direct_run_length"], f"{path}.direct_run_length"),
                branch_pairs_per_block=_integer(value["branch_pairs_per_block"], f"{path}.branch_pairs_per_block"),
                layout=BlockLayout(_string(value["layout"], f"{path}.layout")),
            )
        if family == "itlb_walk":
            _fields(value, {"family", "function_count", "cache_lines_per_page", "mode", "direct_run_length"}, path)
            return ItlbWalkSpec(
                function_count=_integer(value["function_count"], f"{path}.function_count"),
                cache_lines_per_page=_integer(value["cache_lines_per_page"], f"{path}.cache_lines_per_page"),
                mode=ItlbMode(_string(value["mode"], f"{path}.mode")),
                direct_run_length=_integer(value["direct_run_length"], f"{path}.direct_run_length"),
            )
        if family == "data_access_loop":
            _fields(value, {"family", "iteration_count"}, path)
            return DataAccessLoopSpec(_integer(value["iteration_count"], f"{path}.iteration_count"))
    except (ValueError, TypeError) as exc:
        raise _error(f"{path}: invalid instruction field ({exc})", exc) from exc
    raise _error(f"{path}.family: unknown discriminator {family!r}")


def encode_data(spec: DataSpec) -> Mapping[str, object]:
    value: dict[str, object] = {
        "family": data_family(spec),
        "page_count": spec.page_count,
        "nodes_per_page": spec.nodes_per_page,
    }
    if isinstance(spec, NodeStridePointerChainSpec):
        value["node_stride"] = spec.node_stride
    elif isinstance(spec, PageStridePointerChainSpec):
        value["page_stride"] = spec.page_stride
    return value


def decode_data(payload: object, path: str = "data") -> DataSpec:
    value = _object(payload, path)
    family = _string(value.get("family"), f"{path}.family")
    common = {"family", "page_count", "nodes_per_page"}
    if family == "node_stride_pointer_chain":
        _fields(value, common | {"node_stride"}, path)
    elif family == "page_stride_pointer_chain":
        _fields(value, common | {"page_stride"}, path)
    elif family in {"linear_pointer_chain", "line_shuffle_pointer_chain", "random_pointer_chain"}:
        _fields(value, common, path)
    else:
        raise _error(f"{path}.family: unknown discriminator {family!r}")
    pages = _integer(value["page_count"], f"{path}.page_count")
    nodes = _integer(value["nodes_per_page"], f"{path}.nodes_per_page")
    if family == "linear_pointer_chain":
        return LinearPointerChainSpec(pages, nodes)
    if family == "node_stride_pointer_chain":
        return NodeStridePointerChainSpec(pages, nodes, _integer(value["node_stride"], f"{path}.node_stride"))
    if family == "page_stride_pointer_chain":
        return PageStridePointerChainSpec(pages, nodes, _integer(value["page_stride"], f"{path}.page_stride"))
    if family == "line_shuffle_pointer_chain":
        return LineShufflePointerChainSpec(pages, nodes)
    return RandomPointerChainSpec(pages, nodes)


def encode_module(module: ModuleInstance) -> Mapping[str, object]:
    validate_module(module)
    return {
        "instance_id": module.instance_id,
        "template_id": module.template_id,
        "instruction": encode_instruction(module.instruction),
        "repeat_count": module.repeat_count,
        "data": None if module.data is None else encode_data(module.data),
    }


def decode_module(payload: object, path: str = "module") -> ModuleInstance:
    value = _object(payload, path)
    _fields(value, {"instance_id", "template_id", "instruction", "repeat_count", "data"}, path)
    data_value = value["data"]
    data = None
    if data_value is not None:
        data = decode_data(data_value, f"{path}.data")
    module = ModuleInstance(
        instance_id=_string(value["instance_id"], f"{path}.instance_id"),
        template_id=_string(value["template_id"], f"{path}.template_id"),
        instruction=decode_instruction(value["instruction"], f"{path}.instruction"),
        repeat_count=_integer(value["repeat_count"], f"{path}.repeat_count"),
        data=data,
    )
    validate_module(module, path)
    return module


def encode_benchmark_spec(spec: BenchmarkSpec) -> Mapping[str, object]:
    validate_benchmark(spec)
    return {
        "schema_version": 2,
        "document_type": "benchmark_spec",
        "benchmark_id": spec.benchmark_id,
        "modules": [encode_module(module) for module in spec.modules],
        "memory": {
            "allocator": spec.memory.allocator.value,
            "advice": spec.memory.advice.value,
            "arena_gap_bytes": spec.memory.arena_gap_bytes,
            "arena_hint_address": spec.memory.arena_hint_address,
            "prefault": spec.memory.prefault,
        },
        "execution": {
            "default_iterations": spec.execution.default_iterations,
            "warmup_iterations": spec.execution.warmup_iterations,
        },
        "seed": spec.seed,
    }


def decode_benchmark_spec(payload: Mapping[str, object]) -> BenchmarkSpec:
    value = _object(payload, "benchmark")
    _fields(value, {"schema_version", "document_type", "benchmark_id", "modules", "memory", "execution", "seed"}, "benchmark")
    if _integer(value["schema_version"], "benchmark.schema_version") != 2:
        raise _error("benchmark.schema_version: expected 2")
    if _string(value["document_type"], "benchmark.document_type") != "benchmark_spec":
        raise _error("benchmark.document_type: expected benchmark_spec")
    modules_value = value["modules"]
    if isinstance(modules_value, (str, bytes)) or not isinstance(modules_value, Sequence):
        raise _error("benchmark.modules: expected array")
    memory = _object(value["memory"], "benchmark.memory")
    _fields(memory, {"allocator", "advice", "arena_gap_bytes", "arena_hint_address", "prefault"}, "benchmark.memory")
    execution = _object(value["execution"], "benchmark.execution")
    _fields(execution, {"default_iterations", "warmup_iterations"}, "benchmark.execution")
    hint = memory["arena_hint_address"]
    if hint is not None:
        hint = _integer(hint, "benchmark.memory.arena_hint_address")
    try:
        spec = BenchmarkSpec(
            benchmark_id=_string(value["benchmark_id"], "benchmark.benchmark_id"),
            modules=tuple(decode_module(item, f"benchmark.modules[{index}]") for index, item in enumerate(modules_value)),
            memory=MemorySpec(
                allocator=MemoryAllocator(_string(memory["allocator"], "benchmark.memory.allocator")),
                advice=MemoryAdvice(_string(memory["advice"], "benchmark.memory.advice")),
                arena_gap_bytes=_integer(memory["arena_gap_bytes"], "benchmark.memory.arena_gap_bytes"),
                arena_hint_address=hint,
                prefault=memory["prefault"] if isinstance(memory["prefault"], bool) else (_ for _ in ()).throw(_error("benchmark.memory.prefault: expected bool")),
            ),
            execution=ExecutionSpec(
                default_iterations=_integer(execution["default_iterations"], "benchmark.execution.default_iterations"),
                warmup_iterations=_integer(execution["warmup_iterations"], "benchmark.execution.warmup_iterations"),
            ),
            seed=_integer(value["seed"], "benchmark.seed"),
        )
    except ValueError as exc:
        raise _error(f"benchmark: invalid enum ({exc})", exc) from exc
    validate_benchmark(spec)
    return spec


def _metric_values(payload: object, path: str) -> dict[str, int | float | None]:
    value = _object(payload, path)
    result: dict[str, int | float | None] = {}
    for key, item in value.items():
        if key not in CANONICAL_RAW_EVENTS:
            raise _error(f"{path}.{key}: unregistered raw event")
        result[key] = None if item is None else _number(item, f"{path}.{key}")
    return result


def encode_candidate_library(library: CandidateLibrary) -> Mapping[str, object]:
    if library.schema_version != 1:
        raise _error("candidate_library.schema_version: expected 1")
    validate_public_id(library.suite_id, "candidate_library.suite_id")
    candidates = []
    seen: set[str] = set()
    for index, candidate in enumerate(library.candidates):
        validate_module(candidate.module, f"candidate_library.candidates[{index}].module")
        expected_id = encode_case_id(blueprint_from_module(candidate.module))
        if candidate.candidate_id != expected_id:
            raise _error(f"candidate_library.candidates[{index}]: candidate_id and module differ")
        if candidate.candidate_id in seen:
            raise _error(f"candidate_library.candidates[{index}].candidate_id: duplicate")
        seen.add(candidate.candidate_id)
        candidates.append(
            {
                "candidate_id": candidate.candidate_id,
                "module": encode_module(candidate.module),
                "benchmark_id": candidate.benchmark_id,
                "observed_raw_counts": dict(candidate.observed_raw_counts.values),
                "completed_iterations": candidate.completed_iterations,
            }
        )
    return {
        "schema_version": 1,
        "document_type": "candidate_library",
        "suite_id": library.suite_id,
        "canonical_events": list(library.canonical_events),
        "candidates": candidates,
    }


def decode_candidate_library(payload: Mapping[str, object]) -> CandidateLibrary:
    value = _object(payload, "candidate_library")
    _fields(value, {"schema_version", "document_type", "suite_id", "canonical_events", "candidates"}, "candidate_library")
    if _integer(value["schema_version"], "candidate_library.schema_version") != 1:
        raise _error("candidate_library.schema_version: expected 1")
    if _string(value["document_type"], "candidate_library.document_type") != "candidate_library":
        raise _error("candidate_library.document_type: expected candidate_library")
    canonical_raw = value["canonical_events"]
    candidate_raw = value["candidates"]
    if isinstance(canonical_raw, (str, bytes)) or not isinstance(canonical_raw, Sequence):
        raise _error("candidate_library.canonical_events: expected array")
    canonical = tuple(_string(item, f"candidate_library.canonical_events[{i}]") for i, item in enumerate(canonical_raw))
    if not canonical or len(set(canonical)) != len(canonical) or any(item not in CANONICAL_RAW_EVENTS for item in canonical):
        raise _error("candidate_library.canonical_events: must be a unique non-empty canonical event sequence")
    if isinstance(candidate_raw, (str, bytes)) or not isinstance(candidate_raw, Sequence):
        raise _error("candidate_library.candidates: expected array")
    candidates: list[CandidateRecord] = []
    seen: set[str] = set()
    for index, item in enumerate(candidate_raw):
        path = f"candidate_library.candidates[{index}]"
        row = _object(item, path)
        _fields(row, {"candidate_id", "module", "benchmark_id", "observed_raw_counts", "completed_iterations"}, path)
        candidate_id = _string(row["candidate_id"], f"{path}.candidate_id")
        if candidate_id in seen:
            raise _error(f"{path}.candidate_id: duplicate")
        seen.add(candidate_id)
        decoded_blueprint = decode_case_id(candidate_id)
        module = decode_module(row["module"], f"{path}.module")
        if decoded_blueprint != blueprint_from_module(module):
            raise _error("candidate_id and module describe different configurations")
        completed = _integer(row["completed_iterations"], f"{path}.completed_iterations")
        if completed < 1:
            raise _error(f"{path}.completed_iterations: must be >= 1")
        values = _metric_values(row["observed_raw_counts"], f"{path}.observed_raw_counts")
        if set(values) != set(canonical):
            raise _error(f"{path}.observed_raw_counts: keys must equal canonical_events")
        benchmark_id = _string(row["benchmark_id"], f"{path}.benchmark_id")
        validate_public_id(benchmark_id, f"{path}.benchmark_id")
        candidates.append(CandidateRecord(candidate_id, module, benchmark_id, MetricVector(values), completed))
    library = CandidateLibrary(
        schema_version=1,
        suite_id=_string(value["suite_id"], "candidate_library.suite_id"),
        canonical_events=canonical,
        candidates=tuple(candidates),
    )
    validate_public_id(library.suite_id, "candidate_library.suite_id")
    return library
