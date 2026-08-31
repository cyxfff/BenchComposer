import pytest

from benchcomposer.codegen.data.line_shuffle_pointer_chain import build_line_shuffle_offsets
from benchcomposer.codegen.data.linear_pointer_chain import build_linear_offsets
from benchcomposer.codegen.data.node_stride_pointer_chain import build_node_stride_offsets
from benchcomposer.codegen.data.page_stride_pointer_chain import build_page_stride_offsets
from benchcomposer.codegen.data.random_pointer_chain import build_random_offsets
from benchcomposer.codegen.data.registry import create_default_data_registry
from benchcomposer.codegen.data.insertion import insert_data_access, select_insertion_position
from benchcomposer.codegen.instructions.block_chain import compute_block_physical_order
from benchcomposer.codegen.instructions.registry import create_default_instruction_registry
from benchcomposer.codegen.symbols import derive_instance_seed
from benchcomposer.domain.data import (
    LineShufflePointerChainSpec,
    LinearPointerChainSpec,
    NodeStridePointerChainSpec,
    PageStridePointerChainSpec,
    RandomPointerChainSpec,
)
from benchcomposer.domain.enums import BlockLayout, ItlbMode
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    ItlbWalkSpec,
)


def test_injection_position_formula():
    assert select_insertion_position(10) == 5


@pytest.mark.parametrize(
    "spec",
    [
        HotLoopSpec(128, 2),
        BlockChainSpec(8, 64, 2, 1, BlockLayout.FULL_SHUFFLE),
        ItlbWalkSpec(8, 2, ItlbMode.CHAIN, 2),
        DataAccessLoopSpec(4),
    ],
)
def test_every_instruction_unit_has_sixteen_slots(spec):
    plan = create_default_instruction_registry().build_instruction_plan("m0", spec, seed=42)
    assert all(len(unit.slots) == 16 for kernel in plan.kernels for unit in kernel.units)


def test_data_insertion_adds_exactly_one_load_per_unit():
    instruction = create_default_instruction_registry().build_instruction_plan("m0", HotLoopSpec(128, 1), seed=1)
    data = create_default_data_registry().build_data_plan("m0", LinearPointerChainSpec(2, 8), seed=2)
    fused = insert_data_access(instruction, data)
    for kernel in fused.kernels:
        for unit in kernel.units:
            assert sum(slot.asm == "ldr x11, [x11]" for slot in unit.slots) == 1


@pytest.mark.parametrize(
    ("spec", "builder"),
    [
        (LinearPointerChainSpec(4, 8), build_linear_offsets),
        (NodeStridePointerChainSpec(4, 8, 3), build_node_stride_offsets),
        (PageStridePointerChainSpec(4, 8, 3), build_page_stride_offsets),
        (LineShufflePointerChainSpec(4, 8), build_line_shuffle_offsets),
        (RandomPointerChainSpec(4, 8), build_random_offsets),
    ],
)
def test_data_builders_are_permutations_and_deterministic(spec, builder):
    first = builder(spec, seed=123)
    second = builder(spec, seed=123)
    assert first == second
    assert len(first) == len(set(first)) == 32


def test_layout_algorithms_and_seed_derivation_are_distinct_and_stable():
    linear = compute_block_physical_order(16, 64, BlockLayout.LINEAR, seed=4)
    in_page = compute_block_physical_order(16, 64, BlockLayout.IN_PAGE_SHUFFLE, seed=4)
    page = compute_block_physical_order(128, 64, BlockLayout.PAGE_SHUFFLE, seed=4)
    assert linear != in_page
    assert page != tuple(range(128))
    assert derive_instance_seed(1337, "m0", "instruction-layout") == derive_instance_seed(1337, "m0", "instruction-layout")
    assert derive_instance_seed(1337, "m0", "instruction-layout") != derive_instance_seed(1337, "m0", "data-layout")
