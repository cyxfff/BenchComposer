from __future__ import annotations

from dataclasses import replace

from benchcomposer.codegen.fragments import AsmSlot, DataPlan, InstructionPlan, InstructionUnitPlan, SlotKind
from benchcomposer.domain.errors import CodegenError, ErrorContext


def select_insertion_position(slot_count: int) -> int:
    if slot_count < 1:
        raise CodegenError(
            "inline data insertion requires at least one injectable slot",
            context=ErrorContext(stage="codegen"),
        )
    return slot_count // 2


def _insert_into_unit(unit: InstructionUnitPlan, data: DataPlan) -> InstructionUnitPlan:
    injectable = [index for index, slot in enumerate(unit.slots) if slot.kind is SlotKind.INJECTABLE]
    selected = injectable[select_insertion_position(len(injectable))]
    slots = tuple(
        AsmSlot(SlotKind.FIXED, data.access_instruction) if index == selected else slot
        for index, slot in enumerate(unit.slots)
    )
    return replace(unit, slots=slots)


def insert_data_access(instruction: InstructionPlan, data: DataPlan) -> InstructionPlan:
    kernels = tuple(
        replace(kernel, units=tuple(_insert_into_unit(unit, data) for unit in kernel.units))
        for kernel in instruction.kernels
    )
    return replace(instruction, kernels=kernels)
