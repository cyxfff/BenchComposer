from __future__ import annotations

from benchcomposer.codegen.data.line_shuffle_pointer_chain import build_line_shuffle_pointer_chain_plan
from benchcomposer.codegen.data.linear_pointer_chain import build_linear_pointer_chain_plan
from benchcomposer.codegen.data.node_stride_pointer_chain import build_node_stride_pointer_chain_plan
from benchcomposer.codegen.data.page_stride_pointer_chain import build_page_stride_pointer_chain_plan
from benchcomposer.codegen.data.random_pointer_chain import build_random_pointer_chain_plan
from benchcomposer.codegen.fragments import DataPlan
from benchcomposer.domain.data import (
    DataSpec,
    LineShufflePointerChainSpec,
    LinearPointerChainSpec,
    NodeStridePointerChainSpec,
    PageStridePointerChainSpec,
    RandomPointerChainSpec,
)
from benchcomposer.domain.errors import CodegenError, ErrorContext


class DataRegistry:
    def build_data_plan(
        self,
        instance_id: str,
        spec: DataSpec,
        *,
        seed: int,
    ) -> DataPlan:
        if isinstance(spec, LinearPointerChainSpec):
            return build_linear_pointer_chain_plan(instance_id, spec, seed=seed)
        if isinstance(spec, NodeStridePointerChainSpec):
            return build_node_stride_pointer_chain_plan(instance_id, spec, seed=seed)
        if isinstance(spec, PageStridePointerChainSpec):
            return build_page_stride_pointer_chain_plan(instance_id, spec, seed=seed)
        if isinstance(spec, LineShufflePointerChainSpec):
            return build_line_shuffle_pointer_chain_plan(instance_id, spec, seed=seed)
        if isinstance(spec, RandomPointerChainSpec):
            return build_random_pointer_chain_plan(instance_id, spec, seed=seed)
        raise CodegenError(
            f"unsupported data spec {type(spec).__name__}",
            context=ErrorContext(stage="codegen"),
        )


def create_default_data_registry() -> DataRegistry:
    return DataRegistry()
