from __future__ import annotations

from benchcomposer.codegen.fragments import InstructionPlan
from benchcomposer.codegen.instructions.block_chain import build_block_chain_plan
from benchcomposer.codegen.instructions.data_access_loop import build_data_access_loop_plan
from benchcomposer.codegen.instructions.hot_loop import build_hot_loop_plan
from benchcomposer.codegen.instructions.itlb_walk import build_itlb_walk_plan
from benchcomposer.domain.errors import CodegenError, ErrorContext
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    InstructionSpec,
    ItlbWalkSpec,
)


class InstructionRegistry:
    def build_instruction_plan(
        self,
        instance_id: str,
        spec: InstructionSpec,
        *,
        seed: int,
    ) -> InstructionPlan:
        if isinstance(spec, HotLoopSpec):
            return build_hot_loop_plan(instance_id, spec)
        if isinstance(spec, BlockChainSpec):
            return build_block_chain_plan(instance_id, spec, seed=seed)
        if isinstance(spec, ItlbWalkSpec):
            return build_itlb_walk_plan(instance_id, spec, seed=seed)
        if isinstance(spec, DataAccessLoopSpec):
            return build_data_access_loop_plan(instance_id, spec)
        raise CodegenError(
            f"unsupported instruction spec {type(spec).__name__}",
            context=ErrorContext(stage="codegen"),
        )


def create_default_instruction_registry() -> InstructionRegistry:
    return InstructionRegistry()
