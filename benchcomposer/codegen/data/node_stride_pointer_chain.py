from __future__ import annotations

from benchcomposer.codegen.data.pointer_chain import build_pointer_chain_plan, normalized_stride, page_nodes
from benchcomposer.codegen.fragments import DataPlan
from benchcomposer.domain.data import NodeStridePointerChainSpec


def build_node_stride_offsets(spec: NodeStridePointerChainSpec, *, seed: int) -> tuple[int, ...]:
    del seed
    linear = tuple(offset for page in page_nodes(spec.page_count, spec.nodes_per_page) for offset in page)
    stride = normalized_stride(spec.node_stride, len(linear))
    return tuple(linear[(index * stride) % len(linear)] for index in range(len(linear)))


def build_node_stride_pointer_chain_plan(
    instance_id: str,
    spec: NodeStridePointerChainSpec,
    *,
    seed: int,
) -> DataPlan:
    return build_pointer_chain_plan(
        instance_id,
        spec,
        family="node_stride_pointer_chain",
        offsets=build_node_stride_offsets(spec, seed=seed),
    )
