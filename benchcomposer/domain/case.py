from __future__ import annotations

import hashlib
from dataclasses import dataclass

from benchcomposer.domain.data import (
    DataSpec,
    LineShufflePointerChainSpec,
    LinearPointerChainSpec,
    NodeStridePointerChainSpec,
    PageStridePointerChainSpec,
    RandomPointerChainSpec,
    data_family,
)
from benchcomposer.domain.enums import BlockLayout, ItlbMode
from benchcomposer.domain.errors import CaseDecodeError, ErrorContext
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    InstructionSpec,
    ItlbWalkSpec,
    ModuleInstance,
    validate_blueprint_parts,
    validate_module,
)


CASE_SCHEMA_VERSION = 2
_MAX_CASE_BYTES = 512


@dataclass(frozen=True, slots=True)
class ModuleBlueprint:
    template_id: str
    instruction: InstructionSpec
    data: DataSpec | None = None


def validate_blueprint(blueprint: ModuleBlueprint) -> None:
    if not isinstance(blueprint, ModuleBlueprint):
        from benchcomposer.domain.errors import SpecValidationError

        raise SpecValidationError(
            "blueprint: must be ModuleBlueprint",
            context=ErrorContext(stage="spec_validation"),
        )
    validate_blueprint_parts(
        template_id=blueprint.template_id,
        instruction=blueprint.instruction,
        data=blueprint.data,
        path="blueprint",
    )


def blueprint_from_module(module: ModuleInstance) -> ModuleBlueprint:
    validate_module(module)
    if module.repeat_count != 1:
        from benchcomposer.domain.errors import SpecValidationError

        raise SpecValidationError(
            "module.repeat_count: must be 1 when creating a candidate blueprint",
            context=ErrorContext(stage="spec_validation"),
        )
    return ModuleBlueprint(
        template_id=module.template_id,
        instruction=module.instruction,
        data=module.data,
    )


def instantiate_blueprint(
    blueprint: ModuleBlueprint,
    *,
    instance_id: str,
    repeat_count: int,
) -> ModuleInstance:
    validate_blueprint(blueprint)
    module = ModuleInstance(
        instance_id=instance_id,
        template_id=blueprint.template_id,
        instruction=blueprint.instruction,
        repeat_count=repeat_count,
        data=blueprint.data,
    )
    validate_module(module)
    return module


def _instruction_segments(spec: InstructionSpec) -> list[tuple[str, str]]:
    if isinstance(spec, HotLoopSpec):
        return [
            ("instruction", "hot_loop"),
            ("size_bytes", str(spec.size_bytes)),
            ("branch_pairs_per_unit", str(spec.branch_pairs_per_unit)),
        ]
    if isinstance(spec, BlockChainSpec):
        return [
            ("instruction", "block_chain"),
            ("block_count", str(spec.block_count)),
            ("block_align_bytes", str(spec.block_align_bytes)),
            ("direct_run_length", str(spec.direct_run_length)),
            ("branch_pairs_per_block", str(spec.branch_pairs_per_block)),
            ("layout", spec.layout.value),
        ]
    if isinstance(spec, ItlbWalkSpec):
        return [
            ("instruction", "itlb_walk"),
            ("function_count", str(spec.function_count)),
            ("cache_lines_per_page", str(spec.cache_lines_per_page)),
            ("mode", spec.mode.value),
            ("direct_run_length", str(spec.direct_run_length)),
        ]
    if isinstance(spec, DataAccessLoopSpec):
        return [
            ("instruction", "data_access_loop"),
            ("iteration_count", str(spec.iteration_count)),
        ]
    raise TypeError(f"unsupported instruction spec: {type(spec).__name__}")


def encode_case_id(blueprint: ModuleBlueprint) -> str:
    validate_blueprint(blueprint)
    segments: list[tuple[str, str]] = [("template", blueprint.template_id)]
    segments.extend(_instruction_segments(blueprint.instruction))
    if blueprint.data is None:
        segments.append(("data", "none"))
    else:
        data = blueprint.data
        segments.extend(
            (
                ("data", data_family(data)),
                ("page_count", str(data.page_count)),
                ("nodes_per_page", str(data.nodes_per_page)),
            )
        )
        if isinstance(data, NodeStridePointerChainSpec):
            segments.append(("node_stride", str(data.node_stride)))
        elif isinstance(data, PageStridePointerChainSpec):
            segments.append(("page_stride", str(data.page_stride)))
    value = "bc2;" + ";".join(f"{key}={item}" for key, item in segments)
    if len(value.encode("ascii")) > _MAX_CASE_BYTES:
        from benchcomposer.domain.errors import SpecValidationError

        raise SpecValidationError(
            "case_id: encoded value exceeds 512 ASCII bytes",
            context=ErrorContext(stage="spec_validation"),
        )
    return value


def _decode_error(message: str) -> CaseDecodeError:
    return CaseDecodeError(message, context=ErrorContext(stage="case_decode"))


def _parse_positive_decimal(text: str, *, segment: int, field: str, allow_zero: bool = False) -> int:
    if text == "0":
        if allow_zero:
            return 0
        raise _decode_error(f"segment {segment} field {field}: must be positive")
    if not text or not text.isascii() or not text.isdecimal() or text.startswith("0"):
        raise _decode_error(f"segment {segment} field {field}: non-canonical decimal integer")
    value = int(text)
    if value == 0 and not allow_zero:
        raise _decode_error(f"segment {segment} field {field}: must be positive")
    return value


def _expect(pairs: list[tuple[str, str]], index: int, field: str) -> str:
    if index >= len(pairs):
        raise _decode_error(f"segment {index + 1} field {field}: missing")
    actual, value = pairs[index]
    if actual != field:
        raise _decode_error(f"segment {index + 1} field {field}: found {actual!r}")
    return value


def decode_case_id(case_id: str) -> ModuleBlueprint:
    if not isinstance(case_id, str):
        raise _decode_error("case_id: must be a string")
    try:
        raw = case_id.encode("ascii")
    except UnicodeEncodeError as exc:
        raise _decode_error("case_id: must contain ASCII only") from exc
    if len(raw) > _MAX_CASE_BYTES:
        raise _decode_error("case_id: exceeds 512 ASCII bytes")
    if any(character.isspace() or ord(character) < 32 or ord(character) == 127 for character in case_id):
        raise _decode_error("case_id: whitespace and control characters are forbidden")
    segments = case_id.split(";")
    if not segments or segments[0] != "bc2":
        raise _decode_error("segment 0: expected bc2 prefix")
    pairs: list[tuple[str, str]] = []
    seen: set[str] = set()
    for segment_index, segment in enumerate(segments[1:], start=1):
        if segment.count("=") != 1:
            raise _decode_error(f"segment {segment_index}: expected key=value")
        key, value = segment.split("=", 1)
        if not key or not value:
            raise _decode_error(f"segment {segment_index}: empty key/value")
        if key in seen:
            raise _decode_error(f"segment {segment_index} field {key}: duplicate")
        seen.add(key)
        pairs.append((key, value))

    template_id = _expect(pairs, 0, "template")
    family = _expect(pairs, 1, "instruction")
    index = 2
    try:
        if family == "hot_loop":
            size = _parse_positive_decimal(_expect(pairs, index, "size_bytes"), segment=index + 1, field="size_bytes")
            index += 1
            branch_pairs = _parse_positive_decimal(
                _expect(pairs, index, "branch_pairs_per_unit"),
                segment=index + 1,
                field="branch_pairs_per_unit",
                allow_zero=True,
            )
            index += 1
            instruction: InstructionSpec = HotLoopSpec(size, branch_pairs)
        elif family == "block_chain":
            block_count = _parse_positive_decimal(_expect(pairs, index, "block_count"), segment=index + 1, field="block_count")
            index += 1
            alignment = _parse_positive_decimal(_expect(pairs, index, "block_align_bytes"), segment=index + 1, field="block_align_bytes")
            index += 1
            direct = _parse_positive_decimal(_expect(pairs, index, "direct_run_length"), segment=index + 1, field="direct_run_length")
            index += 1
            branch_pairs = _parse_positive_decimal(
                _expect(pairs, index, "branch_pairs_per_block"),
                segment=index + 1,
                field="branch_pairs_per_block",
                allow_zero=True,
            )
            index += 1
            layout = BlockLayout(_expect(pairs, index, "layout"))
            index += 1
            instruction = BlockChainSpec(block_count, alignment, direct, branch_pairs, layout)
        elif family == "itlb_walk":
            function_count = _parse_positive_decimal(_expect(pairs, index, "function_count"), segment=index + 1, field="function_count")
            index += 1
            lines = _parse_positive_decimal(_expect(pairs, index, "cache_lines_per_page"), segment=index + 1, field="cache_lines_per_page")
            index += 1
            mode = ItlbMode(_expect(pairs, index, "mode"))
            index += 1
            direct = _parse_positive_decimal(
                _expect(pairs, index, "direct_run_length"),
                segment=index + 1,
                field="direct_run_length",
                allow_zero=True,
            )
            index += 1
            instruction = ItlbWalkSpec(function_count, lines, mode, direct)
        elif family == "data_access_loop":
            iterations = _parse_positive_decimal(_expect(pairs, index, "iteration_count"), segment=index + 1, field="iteration_count")
            index += 1
            instruction = DataAccessLoopSpec(iterations)
        else:
            raise _decode_error("segment 2 field instruction: unknown family")

        data_kind = _expect(pairs, index, "data")
        index += 1
        data: DataSpec | None
        if data_kind == "none":
            data = None
        elif data_kind in {
            "linear_pointer_chain",
            "node_stride_pointer_chain",
            "page_stride_pointer_chain",
            "line_shuffle_pointer_chain",
            "random_pointer_chain",
        }:
            page_count = _parse_positive_decimal(_expect(pairs, index, "page_count"), segment=index + 1, field="page_count")
            index += 1
            nodes = _parse_positive_decimal(_expect(pairs, index, "nodes_per_page"), segment=index + 1, field="nodes_per_page")
            index += 1
            if data_kind == "linear_pointer_chain":
                data = LinearPointerChainSpec(page_count, nodes)
            elif data_kind == "node_stride_pointer_chain":
                stride = _parse_positive_decimal(_expect(pairs, index, "node_stride"), segment=index + 1, field="node_stride")
                index += 1
                data = NodeStridePointerChainSpec(page_count, nodes, stride)
            elif data_kind == "page_stride_pointer_chain":
                stride = _parse_positive_decimal(_expect(pairs, index, "page_stride"), segment=index + 1, field="page_stride")
                index += 1
                data = PageStridePointerChainSpec(page_count, nodes, stride)
            elif data_kind == "line_shuffle_pointer_chain":
                data = LineShufflePointerChainSpec(page_count, nodes)
            else:
                data = RandomPointerChainSpec(page_count, nodes)
        else:
            raise _decode_error(f"segment {index} field data: unknown discriminator")
        if index != len(pairs):
            field = pairs[index][0]
            raise _decode_error(f"segment {index + 1} field {field}: unexpected extra field")
        blueprint = ModuleBlueprint(template_id, instruction, data)
        validate_blueprint(blueprint)
    except CaseDecodeError:
        raise
    except Exception as exc:
        raise _decode_error(f"case_id: invalid field value ({exc})") from exc
    if encode_case_id(blueprint) != case_id:
        raise _decode_error("case_id: non-canonical encoding")
    return blueprint


def instantiate_case(
    case_id: str,
    *,
    instance_id: str,
    repeat_count: int,
) -> ModuleInstance:
    return instantiate_blueprint(
        decode_case_id(case_id), instance_id=instance_id, repeat_count=repeat_count
    )


def case_artifact_key(case_id: str) -> str:
    decode_case_id(case_id)
    return "case_" + hashlib.sha256(case_id.encode("ascii")).hexdigest()[:24]
