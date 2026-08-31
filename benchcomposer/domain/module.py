from __future__ import annotations

import re
from dataclasses import dataclass

from benchcomposer.domain.data import DataSpec, validate_data
from benchcomposer.domain.enums import BlockLayout, ItlbMode
from benchcomposer.domain.errors import ErrorContext, SpecValidationError


PUBLIC_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]{0,63}$")


@dataclass(frozen=True, slots=True)
class HotLoopSpec:
    size_bytes: int
    branch_pairs_per_unit: int = 3


@dataclass(frozen=True, slots=True)
class BlockChainSpec:
    block_count: int
    block_align_bytes: int = 64
    direct_run_length: int = 1
    branch_pairs_per_block: int = 0
    layout: BlockLayout = BlockLayout.LINEAR


@dataclass(frozen=True, slots=True)
class ItlbWalkSpec:
    function_count: int
    cache_lines_per_page: int = 1
    mode: ItlbMode = ItlbMode.CHAIN
    direct_run_length: int = 0


@dataclass(frozen=True, slots=True)
class DataAccessLoopSpec:
    iteration_count: int


InstructionSpec = HotLoopSpec | BlockChainSpec | ItlbWalkSpec | DataAccessLoopSpec


@dataclass(frozen=True, slots=True)
class ModuleInstance:
    instance_id: str
    template_id: str
    instruction: InstructionSpec
    repeat_count: int = 1
    data: DataSpec | None = None


def _invalid(path: str, detail: str) -> SpecValidationError:
    return SpecValidationError(
        f"{path}: {detail}", context=ErrorContext(stage="spec_validation")
    )


def validate_public_id(value: object, path: str) -> None:
    if not isinstance(value, str) or PUBLIC_ID_PATTERN.fullmatch(value) is None:
        raise _invalid(path, "must match ^[a-z][a-z0-9_]{0,63}$")


def _require_int(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _invalid(path, "must be an integer")
    return value


def validate_instruction(spec: InstructionSpec, path: str = "instruction") -> None:
    if isinstance(spec, HotLoopSpec):
        size = _require_int(spec.size_bytes, f"{path}.size_bytes")
        pairs = _require_int(spec.branch_pairs_per_unit, f"{path}.branch_pairs_per_unit")
        if size < 64 or size % 64:
            raise _invalid(f"{path}.size_bytes", "must be >= 64 and divisible by 64")
        if not 0 <= pairs <= 7:
            raise _invalid(f"{path}.branch_pairs_per_unit", "must be in [0, 7]")
        return
    if isinstance(spec, BlockChainSpec):
        count = _require_int(spec.block_count, f"{path}.block_count")
        align = _require_int(spec.block_align_bytes, f"{path}.block_align_bytes")
        direct = _require_int(spec.direct_run_length, f"{path}.direct_run_length")
        pairs = _require_int(spec.branch_pairs_per_block, f"{path}.branch_pairs_per_block")
        if count < 1:
            raise _invalid(f"{path}.block_count", "must be >= 1")
        if align < 64 or align % 64:
            raise _invalid(f"{path}.block_align_bytes", "must be >= 64 and divisible by 64")
        if spec.layout in (BlockLayout.IN_PAGE_SHUFFLE, BlockLayout.PAGE_SHUFFLE) and 4096 % align:
            raise _invalid(f"{path}.block_align_bytes", "must divide 4096 for page layout")
        if not 1 <= direct <= count:
            raise _invalid(f"{path}.direct_run_length", "must be in [1, block_count]")
        if pairs < 0:
            raise _invalid(f"{path}.branch_pairs_per_block", "must be >= 0")
        if pairs * 2 + 1 > 16:
            raise _invalid(f"{path}.branch_pairs_per_block", "occupies the control tail")
        tail = 1 if count <= direct else _indirect_tail_slots(count - 1)
        if pairs * 2 + tail > 16:
            raise _invalid(f"{path}.branch_pairs_per_block", "occupies the indirect control tail")
        return
    if isinstance(spec, ItlbWalkSpec):
        count = _require_int(spec.function_count, f"{path}.function_count")
        lines = _require_int(spec.cache_lines_per_page, f"{path}.cache_lines_per_page")
        direct = _require_int(spec.direct_run_length, f"{path}.direct_run_length")
        if count < 1:
            raise _invalid(f"{path}.function_count", "must be >= 1")
        if not 1 <= lines <= 64:
            raise _invalid(f"{path}.cache_lines_per_page", "must be in [1, 64]")
        if spec.mode is ItlbMode.CHAIN and not 0 <= direct <= count:
            raise _invalid(f"{path}.direct_run_length", "must be in [0, function_count]")
        if spec.mode is ItlbMode.FOR_CALL and direct != 0:
            raise _invalid(f"{path}.direct_run_length", "must be 0 in for_call mode")
        return
    if isinstance(spec, DataAccessLoopSpec):
        if _require_int(spec.iteration_count, f"{path}.iteration_count") < 1:
            raise _invalid(f"{path}.iteration_count", "must be >= 1")
        return
    raise _invalid(path, f"unsupported instruction spec {type(spec).__name__}")


def _indirect_tail_slots(target_id: int) -> int:
    chunks = max(1, (max(target_id, 0).bit_length() + 15) // 16)
    return chunks + 4  # movz/movk..., adrp, add, ldr, br


def minimum_injectable_slots(spec: InstructionSpec) -> int:
    """Return the minimum injectable slots in any unit of a validated spec."""
    if isinstance(spec, HotLoopSpec):
        return 16 - 2 - 2 * spec.branch_pairs_per_unit - 1
    if isinstance(spec, BlockChainSpec):
        tail = 1
        if spec.block_count > spec.direct_run_length:
            tail = _indirect_tail_slots(spec.block_count - 1)
        return 16 - 2 * spec.branch_pairs_per_block - tail
    if isinstance(spec, ItlbWalkSpec):
        if spec.mode is ItlbMode.FOR_CALL:
            return 13
        tail = 1 if spec.direct_run_length > 0 else _indirect_tail_slots(spec.function_count - 1)
        first_payload = 2 if spec.cache_lines_per_page == 1 else 2
        return 16 - first_payload - tail if spec.cache_lines_per_page == 1 else min(14, 16 - tail)
    if isinstance(spec, DataAccessLoopSpec):
        return 12
    raise _invalid("instruction", "unsupported instruction spec")


def validate_blueprint_parts(
    *,
    template_id: str,
    instruction: InstructionSpec,
    data: DataSpec | None,
    path: str = "module",
) -> None:
    validate_public_id(template_id, f"{path}.template_id")
    validate_instruction(instruction, f"{path}.instruction")
    if data is not None:
        validate_data(data, f"{path}.data")
        available = minimum_injectable_slots(instruction)
        if available < 1:
            raise _invalid(
                f"{path}.data",
                "inline data insertion requires at least one injectable instruction slot",
            )


def validate_module(module: ModuleInstance, path: str = "module") -> None:
    if not isinstance(module, ModuleInstance):
        raise _invalid(path, "must be ModuleInstance")
    validate_public_id(module.instance_id, f"{path}.instance_id")
    validate_blueprint_parts(
        template_id=module.template_id,
        instruction=module.instruction,
        data=module.data,
        path=path,
    )
    if _require_int(module.repeat_count, f"{path}.repeat_count") < 1:
        raise _invalid(f"{path}.repeat_count", "must be >= 1")
