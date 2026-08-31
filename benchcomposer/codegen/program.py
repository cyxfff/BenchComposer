from __future__ import annotations

from dataclasses import replace
from typing import Iterable

from benchcomposer.codegen.data.registry import DataRegistry
from benchcomposer.codegen.execution import emit_execution_fragment
from benchcomposer.codegen.fragments import CFragment, DataPlan, GeneratedProgram, InstructionPlan, SlotKind
from benchcomposer.codegen.data.insertion import insert_data_access
from benchcomposer.codegen.memory import MemoryLayoutPlan, build_memory_layout, emit_memory_fragment
from benchcomposer.codegen.instructions.registry import InstructionRegistry
from benchcomposer.codegen.runtime import emit_runtime_fragment
from benchcomposer.codegen.symbols import derive_instance_seed
from benchcomposer.domain.benchmark import BenchmarkSpec, validate_benchmark
from benchcomposer.domain.errors import CodegenError, ErrorContext
from benchcomposer.domain.serialization import encode_benchmark_spec


def _asm_c_string(lines: Iterable[str]) -> str:
    encoded = []
    for line in lines:
        escaped = line.replace("\\", "\\\\").replace('"', '\\"')
        encoded.append(f'    "{escaped}\\n"')
    return "__asm__(\n" + "\n".join(encoded) + "\n);"


def _render_kernel(lines: list[str], instruction: InstructionPlan, kernel) -> None:
    lines.extend((".text", f".balign {kernel.alignment}", f"{kernel.symbol}:"))
    flat_index = 0
    for unit in kernel.units:
        if len(unit.slots) != 16:
            raise CodegenError(
                f"{unit.unit_id}: expected 16 slots, got {len(unit.slots)}",
                context=ErrorContext(stage="codegen"),
            )
        for slot in unit.slots:
            for label in kernel.labels_before_slot.get(flat_index, ()):
                lines.append(f"{label}:")
            if slot.kind in (SlotKind.FIXED, SlotKind.CONTROL):
                if slot.asm is None or "\n" in slot.asm:
                    raise CodegenError(
                        f"{unit.unit_id}: fixed/control slot must contain one instruction",
                        context=ErrorContext(stage="codegen"),
                    )
                lines.append(f"    {slot.asm}")
            else:
                lines.append(f"    {slot.asm or 'nop'}")
            flat_index += 1
    for label in kernel.labels_before_slot.get(flat_index, ()):
        lines.append(f"{label}:")


def emit_module_fragment(
    instruction: InstructionPlan,
    data: DataPlan | None,
) -> CFragment:
    declarations = [f"extern void {instruction.entry_symbol}(void);"]
    definitions: list[str] = []
    init_statements: list[str] = []
    includes: set[str] = set()
    if data is not None:
        includes.update({"stddef.h", "stdint.h"})
        declarations.extend(data.declarations)
        definitions.append(data.init_function)
        init_statements.append(
            f"if (init_{instruction.instance_id}_data() != 0) {{ bc_log_error(\"data\", \"pointer initialization failed\"); status = 2; goto cleanup; }}"
        )

    lines = [
        ".text",
        ".balign 4",
        f".global {instruction.entry_symbol}",
        f".type {instruction.entry_symbol}, %function",
        f"{instruction.entry_symbol}:",
        "    stp x19, x30, [sp, #-16]!",
    ]
    if data is not None:
        lines.extend(
            (
                f"    adrp x19, {data.cursor_symbol}",
                f"    add x19, x19, :lo12:{data.cursor_symbol}",
                "    ldr x11, [x19]",
            )
        )
    lines.extend(("    movz x9, #0", "    movz x10, #0"))
    lines.extend(f"    {asm}" for asm in instruction.entry_instructions)
    for kernel in instruction.kernels:
        _render_kernel(lines, instruction, kernel)
    lines.extend((".text", f"{instruction.epilogue_symbol}:"))
    if data is not None:
        lines.append("    str x11, [x19]")
    lines.extend(("    ldp x19, x30, [sp], #16", "    ret"))
    for table in instruction.table_symbols:
        entries = instruction.table_entries.get(table)
        if entries is None:
            raise CodegenError(
                f"missing table entries for {table}", context=ErrorContext(stage="codegen")
            )
        lines.extend((".section .data.rel.ro,\"aw\"", ".balign 8", f"{table}:"))
        lines.extend(f"    .xword {symbol}" for symbol in entries)
    lines.append(".text")
    definitions.append(_asm_c_string(lines))
    return CFragment(
        includes=frozenset(includes),
        declarations=tuple(declarations),
        definitions=tuple(definitions),
        init_statements=tuple(init_statements),
    )


def render_c_source(
    *,
    benchmark_id: str,
    fragments: tuple[CFragment, ...],
) -> str:
    if any(fragment.init_statements or fragment.cleanup_statements for fragment in fragments):
        raise CodegenError(
            "renderer received unconsumed init/cleanup statements",
            context=ErrorContext(stage="codegen", benchmark_id=benchmark_id),
        )
    includes = sorted({include for fragment in fragments for include in fragment.includes})
    macros = [item for fragment in fragments for item in fragment.macros]
    declarations = [item for fragment in fragments for item in fragment.declarations]
    definitions = [item for fragment in fragments for item in fragment.definitions]
    sections: list[str] = []
    if includes:
        sections.append("\n".join(f"#include <{include}>" for include in includes))
    if macros:
        sections.append("\n\n".join(macros))
    if declarations:
        sections.append("\n".join(declarations))
    if definitions:
        sections.append("\n\n".join(definitions))
    source = "\n\n".join(sections) + "\n"
    try:
        source.encode("ascii")
    except UnicodeEncodeError as exc:
        raise CodegenError(
            "generated C source is not ASCII",
            context=ErrorContext(stage="codegen", benchmark_id=benchmark_id),
            cause=exc,
        ) from exc
    return source


def _layout_metadata(layout: MemoryLayoutPlan) -> dict[str, object]:
    return {
        "allocator": layout.allocator.value,
        "arena_size_bytes": layout.arena_size_bytes,
        "regions": [
            {
                "instance_id": region.instance_id,
                "symbol": region.symbol,
                "size_bytes": region.size_bytes,
                "alignment": region.alignment,
                "arena_offset": region.arena_offset,
            }
            for region in layout.regions
        ],
    }


def _instruction_metadata(
    instruction: InstructionPlan,
    *,
    data: DataPlan | None,
    instruction_seed: int,
    data_seed: int | None,
) -> dict[str, object]:
    return {
        "instance_id": instruction.instance_id,
        "family": instruction.family.value,
        "data_family": None if data is None else data.family,
        "instruction_seed": instruction_seed,
        "data_seed": data_seed,
        "entry_symbol": instruction.entry_symbol,
        "epilogue_symbol": instruction.epilogue_symbol,
        "table_symbols": list(instruction.table_symbols),
        "kernels": [
            {
                "symbol": kernel.symbol,
                "alignment": kernel.alignment,
                "units": [
                    {
                        "unit_id": unit.unit_id,
                        "slots": [
                            {"kind": slot.kind.value, "asm": slot.asm or "nop"}
                            for slot in unit.slots
                        ],
                    }
                    for unit in kernel.units
                ],
                "labels_before_slot": {
                    str(index): list(labels)
                    for index, labels in kernel.labels_before_slot.items()
                },
            }
            for kernel in instruction.kernels
        ],
    }


class CProgramBuilder:
    def __init__(
        self,
        instruction_registry: InstructionRegistry,
        data_registry: DataRegistry,
    ) -> None:
        self._instruction_registry = instruction_registry
        self._data_registry = data_registry

    def build(self, spec: BenchmarkSpec) -> GeneratedProgram:
        validate_benchmark(spec)
        instruction_plans: list[InstructionPlan] = []
        data_plans: list[DataPlan] = []
        data_by_instance: dict[str, DataPlan] = {}
        seed_values: dict[str, tuple[int, int | None]] = {}
        for module in spec.modules:
            instruction_seed = derive_instance_seed(spec.seed, module.instance_id, "instruction-layout")
            instruction = self._instruction_registry.build_instruction_plan(
                module.instance_id, module.instruction, seed=instruction_seed
            )
            data_seed = None
            if module.data is not None:
                data_seed = derive_instance_seed(spec.seed, module.instance_id, "data-layout")
                data = self._data_registry.build_data_plan(
                    module.instance_id, module.data, seed=data_seed
                )
                instruction = insert_data_access(instruction, data)
                data_plans.append(data)
                data_by_instance[module.instance_id] = data
            instruction_plans.append(instruction)
            seed_values[module.instance_id] = (instruction_seed, data_seed)
        layout = build_memory_layout(spec.memory, tuple(data_plans))
        memory_fragment = emit_memory_fragment(spec.memory, layout, tuple(data_plans))
        module_fragments = tuple(
            emit_module_fragment(plan, data_by_instance.get(plan.instance_id))
            for plan in instruction_plans
        )
        execution_fragment = emit_execution_fragment(spec)
        ordered = (memory_fragment, *module_fragments, execution_fragment)
        init_statements = tuple(item for fragment in ordered for item in fragment.init_statements)
        cleanup_statements = tuple(item for fragment in ordered for item in fragment.cleanup_statements)
        runtime_fragment = emit_runtime_fragment(
            spec,
            layout,
            init_statements=init_statements,
            cleanup_statements=cleanup_statements,
        )
        consumed = tuple(
            replace(fragment, init_statements=(), cleanup_statements=())
            for fragment in ordered
        ) + (runtime_fragment,)
        source = render_c_source(benchmark_id=spec.benchmark_id, fragments=consumed)
        metadata = {
            "schema_version": 2,
            "benchmark": encode_benchmark_spec(spec),
            "codegen_version": 2,
            "instances": [
                _instruction_metadata(
                    plan,
                    data=data_by_instance.get(plan.instance_id),
                    instruction_seed=seed_values[plan.instance_id][0],
                    data_seed=seed_values[plan.instance_id][1],
                )
                for plan in instruction_plans
            ],
            "memory_layout": _layout_metadata(layout),
        }
        return GeneratedProgram(spec.benchmark_id, source, metadata)
