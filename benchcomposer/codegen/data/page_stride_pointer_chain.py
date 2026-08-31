from __future__ import annotations

from benchcomposer.codegen.data.pointer_chain import build_pointer_chain_plan, normalized_stride, page_nodes
from benchcomposer.codegen.fragments import DataPlan
from benchcomposer.domain.data import PageStridePointerChainSpec


def build_page_stride_offsets(spec: PageStridePointerChainSpec, *, seed: int) -> tuple[int, ...]:
    del seed
    pages = page_nodes(spec.page_count, spec.nodes_per_page)
    stride = normalized_stride(spec.page_stride, spec.page_count)
    page_order = tuple((index * stride) % spec.page_count for index in range(spec.page_count))
    return tuple(
        pages[page][node]
        for node in range(spec.nodes_per_page)
        for page in page_order
    )


def build_page_stride_pointer_chain_plan(
    instance_id: str,
    spec: PageStridePointerChainSpec,
    *,
    seed: int,
) -> DataPlan:
    return build_pointer_chain_plan(
        instance_id,
        spec,
        family="page_stride_pointer_chain",
        offsets=build_page_stride_offsets(spec, seed=seed),
    )
