from __future__ import annotations

import math

from benchcomposer.codegen.fragments import DataPlan
from benchcomposer.domain.data import DataSpec, validate_data


def normalized_stride(stride: int, count: int) -> int:
    if count <= 1:
        return 1
    value = stride % count
    if value == 0:
        value = 1
    while math.gcd(value, count) != 1:
        value += 1
        if value >= count:
            value = 1
    return value


def page_nodes(page_count: int, nodes_per_page: int) -> list[list[int]]:
    return [
        [page * 4096 + math.floor(index * 512 / nodes_per_page) * 8 for index in range(nodes_per_page)]
        for page in range(page_count)
    ]


def build_pointer_chain_plan(
    instance_id: str,
    spec: DataSpec,
    *,
    family: str,
    offsets: tuple[int, ...],
) -> DataPlan:
    validate_data(spec)
    if len(offsets) != spec.page_count * spec.nodes_per_page or len(set(offsets)) != len(offsets):
        raise ValueError("pointer-chain offsets must be a complete unique permutation")
    pool_symbol = f"bc_{instance_id}_pool"
    cursor_symbol = f"bc_{instance_id}_cursor"
    offsets_symbol = f"bc_{instance_id}_offsets"
    offset_values = ", ".join(str(value) for value in offsets)
    declarations = (
        f"static uint8_t *{pool_symbol};",
        f"static uintptr_t {cursor_symbol};",
        f"static const size_t {offsets_symbol}[] = {{{offset_values}}};",
    )
    init_name = f"init_{instance_id}_data"
    init_function = f"""static int {init_name}(void) {{
    const size_t count = sizeof({offsets_symbol}) / sizeof({offsets_symbol}[0]);
    for (size_t i = 0; i < count; ++i) {{
        const size_t current = {offsets_symbol}[i];
        const size_t next = {offsets_symbol}[(i + 1) % count];
        *(uintptr_t *)({pool_symbol} + current) = (uintptr_t)({pool_symbol} + next);
    }}
    {cursor_symbol} = (uintptr_t)({pool_symbol} + {offsets_symbol}[0]);
    return 0;
}}"""
    return DataPlan(
        instance_id=instance_id,
        family=family,
        pool_symbol=pool_symbol,
        cursor_symbol=cursor_symbol,
        offsets_symbol=offsets_symbol,
        pool_bytes=spec.page_count * 4096,
        offsets=offsets,
        declarations=declarations,
        init_function=init_function,
        access_instruction="ldr x11, [x11]",
    )
