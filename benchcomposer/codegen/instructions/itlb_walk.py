from __future__ import annotations

import random

from benchcomposer.codegen.fragments import AsmSlot, InstructionPlan, KernelPlan, SlotKind
from benchcomposer.codegen.instructions.common import indirect_tail, injectable_slots, unit
from benchcomposer.codegen.symbols import entry_symbol, epilogue_symbol
from benchcomposer.domain.enums import InstructionFamily, ItlbMode
from benchcomposer.domain.module import ItlbWalkSpec


def _execution_order(count: int, rng: random.Random) -> tuple[int, ...]:
    physical = list(range(count))
    rng.shuffle(physical)
    rank = {function: index for index, function in enumerate(physical)}
    first = rng.choice(physical)
    order = [first]
    remaining = set(physical)
    remaining.remove(first)
    while remaining:
        previous = order[-1]
        candidates = sorted(item for item in remaining if abs(rank[item] - rank[previous]) >= 4)
        if not candidates:
            candidates = sorted(item for item in remaining if abs(rank[item] - rank[previous]) >= 2)
        if not candidates:
            candidates = sorted(remaining)
        selected = candidates[rng.randrange(len(candidates))]
        order.append(selected)
        remaining.remove(selected)
    return tuple(order)


def build_itlb_walk_plan(
    instance_id: str,
    spec: ItlbWalkSpec,
    *,
    seed: int,
) -> InstructionPlan:
    rng = random.Random(seed)
    physical = list(range(spec.function_count))
    rng.shuffle(physical)
    execution = (
        tuple(range(spec.function_count))
        if spec.mode is ItlbMode.FOR_CALL
        else _execution_order(spec.function_count, random.Random(seed))
    )
    symbols = tuple(f"bc_{instance_id}_itlb_{index}" for index in range(spec.function_count))
    epilogue = epilogue_symbol(instance_id)
    table = f"bc_{instance_id}_itlb_table"
    uses_table = False
    next_by_id = {
        current: (execution[position + 1] if position + 1 < len(execution) else None)
        for position, current in enumerate(execution)
    }
    position_by_id = {function: position for position, function in enumerate(execution)}
    kernels: dict[int, KernelPlan] = {}
    for function_id in range(spec.function_count):
        units = []
        labels: dict[int, tuple[str, ...]] = {}
        for line in range(spec.cache_lines_per_page):
            slots: list[AsmSlot] = []
            if line == 0:
                slots.extend(
                    (
                        AsmSlot(SlotKind.FIXED, "add x9, x9, #1"),
                        AsmSlot(SlotKind.FIXED, "eor x10, x10, x9"),
                    )
                )
            tail: tuple[AsmSlot, ...] = ()
            if line == spec.cache_lines_per_page - 1:
                if spec.mode is ItlbMode.FOR_CALL:
                    tail = (AsmSlot(SlotKind.CONTROL, "ret"),)
                else:
                    next_id = next_by_id[function_id]
                    if next_id is None:
                        tail = (AsmSlot(SlotKind.CONTROL, f"b {epilogue}"),)
                    else:
                        position = position_by_id[function_id]
                        direct = spec.direct_run_length > 0 and (position + 1) % spec.direct_run_length != 0
                        if direct:
                            tail = (AsmSlot(SlotKind.CONTROL, f"b {symbols[next_id]}"),)
                        else:
                            uses_table = True
                            tail = indirect_tail(table, next_id)
            slots.extend(injectable_slots(16 - len(slots) - len(tail)))
            slots.extend(tail)
            units.append(unit(f"{instance_id}_itlb_{function_id}_{line}", slots))
        kernels[function_id] = KernelPlan(symbols[function_id], 4096, tuple(units), labels)
    if spec.mode is ItlbMode.FOR_CALL:
        entry_instructions = tuple(f"bl {symbols[index]}" for index in execution) + (f"b {epilogue}",)
    else:
        entry_instructions = (f"b {symbols[execution[0]]}",)
    return InstructionPlan(
        instance_id=instance_id,
        family=InstructionFamily.ITLB_WALK,
        entry_symbol=entry_symbol(instance_id),
        epilogue_symbol=epilogue,
        kernels=tuple(kernels[index] for index in physical),
        table_symbols=(table,) if uses_table else (),
        init_statements=(),
        entry_instructions=entry_instructions,
        table_entries={table: symbols} if uses_table else {},
    )

