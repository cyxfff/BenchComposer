from __future__ import annotations

from benchcomposer.codegen.fragments import AsmSlot, InstructionUnitPlan, SlotKind


def branch_pair_slots(label: str) -> tuple[AsmSlot, AsmSlot]:
    return (
        AsmSlot(SlotKind.FIXED, "cmp x9, x9"),
        AsmSlot(SlotKind.FIXED, f"b.eq {label}"),
    )


def injectable_slots(count: int) -> list[AsmSlot]:
    return [AsmSlot(SlotKind.INJECTABLE, None) for _ in range(count)]


def unit(unit_id: str, slots: list[AsmSlot]) -> InstructionUnitPlan:
    if len(slots) != 16:
        raise AssertionError(f"{unit_id} has {len(slots)} slots, expected 16")
    return InstructionUnitPlan(unit_id=unit_id, slots=tuple(slots))


def load_index_instructions(register: str, value: int) -> tuple[str, ...]:
    chunks = max(1, (max(value, 0).bit_length() + 15) // 16)
    instructions = [f"movz {register}, #{value & 0xFFFF}"]
    for chunk in range(1, chunks):
        part = (value >> (16 * chunk)) & 0xFFFF
        instructions.append(f"movk {register}, #{part}, lsl #{16 * chunk}")
    return tuple(instructions)


def indirect_tail(table_symbol: str, target_index: int) -> tuple[AsmSlot, ...]:
    instructions = (
        *load_index_instructions("x0", target_index),
        f"adrp x17, {table_symbol}",
        f"add x17, x17, :lo12:{table_symbol}",
        "ldr x16, [x17, x0, lsl #3]",
        "br x16",
    )
    return tuple(AsmSlot(SlotKind.CONTROL, instruction) for instruction in instructions)

