from __future__ import annotations

from benchcomposer.codegen.data.pointer_chain import build_pointer_chain_plan, page_nodes
from benchcomposer.codegen.fragments import DataPlan
from benchcomposer.domain.data import LinearPointerChainSpec


def build_linear_offsets(spec: LinearPointerChainSpec, *, seed: int) -> tuple[int, ...]:
    del seed
    return tuple(offset for page in page_nodes(spec.page_count, spec.nodes_per_page) for offset in page)


def build_linear_pointer_chain_plan(
    instance_id: str,
    spec: LinearPointerChainSpec,
    *,
    seed: int,
) -> DataPlan:
    return build_pointer_chain_plan(
        instance_id,
        spec,
        family="linear_pointer_chain",
        offsets=build_linear_offsets(spec, seed=seed),
    )
