from __future__ import annotations

from benchcomposer.codegen.fragments import AsmSlot, InstructionPlan, KernelPlan, SlotKind
from benchcomposer.codegen.instructions.common import branch_pair_slots, injectable_slots, unit
from benchcomposer.codegen.symbols import entry_symbol, epilogue_symbol
from benchcomposer.domain.enums import InstructionFamily
from benchcomposer.domain.module import HotLoopSpec


def build_hot_loop_plan(instance_id: str, spec: HotLoopSpec) -> InstructionPlan:
    count = spec.size_bytes // 64
    kernel_symbol = f"bc_{instance_id}_hot"
    epilogue = epilogue_symbol(instance_id)
    units = []
    labels: dict[int, tuple[str, ...]] = {}
    flat_index = 0
    for unit_index in range(count):
        slots = [
            AsmSlot(SlotKind.FIXED, "add x9, x9, #1"),
            AsmSlot(SlotKind.FIXED, "eor x10, x10, x9"),
        ]
        for pair_index in range(spec.branch_pairs_per_unit):
            label = f"bc_{instance_id}_hot_{unit_index}_bp_{pair_index}"
            slots.extend(branch_pair_slots(label))
            labels[flat_index + len(slots)] = (label,)
        control = 1 if unit_index == count - 1 and len(slots) < 16 else 0
        slots.extend(injectable_slots(16 - len(slots) - control))
        if control:
            slots.append(AsmSlot(SlotKind.CONTROL, f"b {epilogue}"))
        units.append(unit(f"{instance_id}_hot_{unit_index}", slots))
        flat_index += 16
    kernel = KernelPlan(kernel_symbol, 64, tuple(units), labels)
    return InstructionPlan(
        instance_id=instance_id,
        family=InstructionFamily.HOT_LOOP,
        entry_symbol=entry_symbol(instance_id),
        epilogue_symbol=epilogue,
        kernels=(kernel,),
        table_symbols=(),
        init_statements=(),
        entry_instructions=(f"b {kernel_symbol}",),
    )
