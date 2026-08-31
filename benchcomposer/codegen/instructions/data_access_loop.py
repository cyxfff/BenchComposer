from __future__ import annotations

from benchcomposer.codegen.fragments import AsmSlot, InstructionPlan, KernelPlan, SlotKind
from benchcomposer.codegen.instructions.common import injectable_slots, load_index_instructions, unit
from benchcomposer.codegen.symbols import entry_symbol, epilogue_symbol
from benchcomposer.domain.enums import InstructionFamily
from benchcomposer.domain.module import DataAccessLoopSpec


def build_data_access_loop_plan(
    instance_id: str,
    spec: DataAccessLoopSpec,
) -> InstructionPlan:
    body = f"bc_{instance_id}_data_loop"
    epilogue = epilogue_symbol(instance_id)
    slots = [
        AsmSlot(SlotKind.FIXED, "add x9, x9, #1"),
        AsmSlot(SlotKind.FIXED, "eor x10, x10, x9"),
        *injectable_slots(12),
        AsmSlot(SlotKind.CONTROL, "subs x12, x12, #1"),
        AsmSlot(SlotKind.CONTROL, f"b.ne {body}"),
    ]
    kernel = KernelPlan(body, 64, (unit(f"{instance_id}_data_loop", slots),), {})
    return InstructionPlan(
        instance_id=instance_id,
        family=InstructionFamily.DATA_ACCESS_LOOP,
        entry_symbol=entry_symbol(instance_id),
        epilogue_symbol=epilogue,
        kernels=(kernel,),
        table_symbols=(),
        init_statements=(),
        entry_instructions=(*load_index_instructions("x12", spec.iteration_count), f"b {body}"),
    )

