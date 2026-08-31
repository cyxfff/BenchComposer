from __future__ import annotations

import random

from benchcomposer.codegen.data.pointer_chain import build_pointer_chain_plan, page_nodes
from benchcomposer.codegen.fragments import DataPlan
from benchcomposer.domain.data import LineShufflePointerChainSpec


def build_line_shuffle_offsets(
    spec: LineShufflePointerChainSpec,
    *,
    seed: int,
) -> tuple[int, ...]:
    rng = random.Random(seed)
    result: list[int] = []
    for page in page_nodes(spec.page_count, spec.nodes_per_page):
        shuffled = list(page)
        rng.shuffle(shuffled)
        result.extend(shuffled)
    return tuple(result)


def build_line_shuffle_pointer_chain_plan(
    instance_id: str,
    spec: LineShufflePointerChainSpec,
    *,
    seed: int,
) -> DataPlan:
    return build_pointer_chain_plan(
        instance_id,
        spec,
        family="line_shuffle_pointer_chain",
        offsets=build_line_shuffle_offsets(spec, seed=seed),
    )
