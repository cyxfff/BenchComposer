from dataclasses import replace

import pytest

from benchcomposer.domain.benchmark import BenchmarkSpec, validate_benchmark
from benchcomposer.domain.case import (
    ModuleBlueprint,
    case_artifact_key,
    decode_case_id,
    encode_case_id,
    instantiate_blueprint,
)
from benchcomposer.domain.data import NodeStridePointerChainSpec
from benchcomposer.domain.enums import BlockLayout, ItlbMode
from benchcomposer.domain.errors import CaseDecodeError, SpecValidationError
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    ItlbWalkSpec,
    ModuleInstance,
    validate_module,
)


@pytest.mark.parametrize(
    "instruction",
    [
        HotLoopSpec(128, 2),
        BlockChainSpec(8, 64, 2, 1, BlockLayout.FULL_SHUFFLE),
        ItlbWalkSpec(8, 2, ItlbMode.CHAIN, 2),
        DataAccessLoopSpec(32),
    ],
)
@pytest.mark.parametrize("with_data", [False, True])
def test_case_codec_round_trip(instruction, with_data):
    data = NodeStridePointerChainSpec(4, 64, 3) if with_data else None
    blueprint = ModuleBlueprint("hot", instruction, data)
    encoded = encode_case_id(blueprint)
    assert decode_case_id(encoded) == blueprint
    assert encode_case_id(decode_case_id(encoded)) == encoded
    assert case_artifact_key(encoded).startswith("case_")
    assert len(case_artifact_key(encoded)) == 29


@pytest.mark.parametrize(
    "invalid",
    [
        "hot_b64_r1",
        "bc2;template=hot;instruction=hot_loop;size_bytes=064;branch_pairs_per_unit=0;data=none",
        "bc2;instruction=hot_loop;template=hot;size_bytes=64;branch_pairs_per_unit=0;data=none",
        "bc2;template=hot;template=cold;instruction=hot_loop;size_bytes=64;branch_pairs_per_unit=0;data=none",
        "bc2;template=hót;instruction=hot_loop;size_bytes=64;branch_pairs_per_unit=0;data=none",
    ],
)
def test_case_codec_rejects_noncanonical_input(invalid):
    with pytest.raises(CaseDecodeError):
        decode_case_id(invalid)


def test_data_is_implicitly_inserted_and_requires_an_injectable_slot():
    validate_module(ModuleInstance("m0", "hot", HotLoopSpec(64), data=NodeStridePointerChainSpec(1, 1)))
    with pytest.raises(SpecValidationError, match="injectable"):
        validate_module(ModuleInstance("m0", "hot", HotLoopSpec(64, 7), data=NodeStridePointerChainSpec(1, 1)))


def test_repeated_family_is_supported_but_instance_id_is_unique():
    blueprint = ModuleBlueprint("hot", HotLoopSpec(64, 0))
    first = instantiate_blueprint(blueprint, instance_id="m0", repeat_count=1)
    second = instantiate_blueprint(blueprint, instance_id="m1", repeat_count=2)
    validate_benchmark(BenchmarkSpec("repeat_hot", (first, second)))
    with pytest.raises(SpecValidationError, match="unique"):
        validate_benchmark(BenchmarkSpec("repeat_hot", (first, replace(second, instance_id="m0"))))


def test_module_order_is_tuple_order():
    first = ModuleInstance("m0", "hot", HotLoopSpec(64, 0))
    second = ModuleInstance("m1", "data_pressure", DataAccessLoopSpec(2), data=NodeStridePointerChainSpec(1, 2))
    spec = BenchmarkSpec("ordered", [second, first])
    validate_benchmark(spec)
    assert spec.modules == (second, first)
