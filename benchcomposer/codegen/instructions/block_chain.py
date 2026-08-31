from __future__ import annotations

import random

from benchcomposer.codegen.fragments import AsmSlot, InstructionPlan, KernelPlan, SlotKind
from benchcomposer.codegen.instructions.common import branch_pair_slots, indirect_tail, injectable_slots, unit
from benchcomposer.codegen.symbols import entry_symbol, epilogue_symbol
from benchcomposer.domain.enums import BlockLayout, InstructionFamily
from benchcomposer.domain.module import BlockChainSpec


def _bit_reverse(value: int, bits: int) -> int:
    result = 0
    for _ in range(bits):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result


def compute_block_physical_order(
    block_count: int,
    block_align_bytes: int,
    layout: BlockLayout,
    *,
    seed: int,
) -> tuple[int, ...]:
    blocks = list(range(block_count))
    if layout is BlockLayout.LINEAR:
        return tuple(blocks)
    rng = random.Random(seed)
    if layout is BlockLayout.FULL_SHUFFLE:
        rng.shuffle(blocks)
        return tuple(blocks)
    per_page = 4096 // block_align_bytes
    pages = [blocks[start : start + per_page] for start in range(0, block_count, per_page)]
    if layout is BlockLayout.IN_PAGE_SHUFFLE:
        result: list[int] = []
        bits = max(1, (per_page - 1).bit_length())
        for page in pages:
            order = sorted(range(len(page)), key=lambda index: _bit_reverse(index, bits))
            result.extend(page[index] for index in order)
        return tuple(result)
    rng.shuffle(pages)
    return tuple(block for page in pages for block in page)


def build_block_chain_plan(
    instance_id: str,
    spec: BlockChainSpec,
    *,
    seed: int,
) -> InstructionPlan:
    epilogue = epilogue_symbol(instance_id)
    table = f"bc_{instance_id}_block_table"
    symbols = tuple(f"bc_{instance_id}_block_{index}" for index in range(spec.block_count))
    kernels_by_id: dict[int, KernelPlan] = {}
    uses_table = False
    for block_id in range(spec.block_count):
        slots: list[AsmSlot] = []
        labels: dict[int, tuple[str, ...]] = {}
        for pair_index in range(spec.branch_pairs_per_block):
            label = f"bc_{instance_id}_block_{block_id}_bp_{pair_index}"
            slots.extend(branch_pair_slots(label))
            labels[len(slots)] = (label,)
        if block_id == spec.block_count - 1:
            tail: tuple[AsmSlot, ...] = (AsmSlot(SlotKind.CONTROL, f"b {epilogue}"),)
        elif (block_id + 1) % spec.direct_run_length == 0:
            uses_table = True
            tail = indirect_tail(table, block_id + 1)
        else:
            tail = (AsmSlot(SlotKind.CONTROL, f"b {symbols[block_id + 1]}"),)
        slots.extend(injectable_slots(16 - len(slots) - len(tail)))
        slots.extend(tail)
        kernels_by_id[block_id] = KernelPlan(
            symbols[block_id], spec.block_align_bytes, (unit(f"{instance_id}_block_{block_id}", slots),), labels
        )
    physical = compute_block_physical_order(
        spec.block_count, spec.block_align_bytes, spec.layout, seed=seed
    )
    return InstructionPlan(
        instance_id=instance_id,
        family=InstructionFamily.BLOCK_CHAIN,
        entry_symbol=entry_symbol(instance_id),
        epilogue_symbol=epilogue,
        kernels=tuple(kernels_by_id[index] for index in physical),
        table_symbols=(table,) if uses_table else (),
        init_statements=(),
        entry_instructions=(f"b {symbols[0]}",),
        table_entries={table: symbols} if uses_table else {},
    )
