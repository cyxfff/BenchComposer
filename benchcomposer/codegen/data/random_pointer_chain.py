from __future__ import annotations

import random

from benchcomposer.codegen.data.pointer_chain import build_pointer_chain_plan, page_nodes
from benchcomposer.codegen.fragments import DataPlan
from benchcomposer.domain.data import RandomPointerChainSpec


def build_random_offsets(
    spec: RandomPointerChainSpec,
    *,
    seed: int,
) -> tuple[int, ...]:
    result = [offset for page in page_nodes(spec.page_count, spec.nodes_per_page) for offset in page]
    random.Random(seed).shuffle(result)
    return tuple(result)


def build_random_pointer_chain_plan(
    instance_id: str,
    spec: RandomPointerChainSpec,
    *,
    seed: int,
) -> DataPlan:
    return build_pointer_chain_plan(
        instance_id,
        spec,
        family="random_pointer_chain",
        offsets=build_random_offsets(spec, seed=seed),
    )
