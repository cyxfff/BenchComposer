import pytest

from benchcomposer.domain.benchmark import ExecutionSpec, MemorySpec
from benchcomposer.domain.data import LinearPointerChainSpec, RandomPointerChainSpec
from benchcomposer.domain.module import DataAccessLoopSpec, HotLoopSpec
from benchcomposer.domain.requests import BenchmarkDefaults
from benchcomposer.suites.definitions import DataAttachment, ModuleSweep, SuiteDefinition
from benchcomposer.suites.expansion import SuiteValidationError, count_suite_cases, iter_suite_cases


DEFAULTS = BenchmarkDefaults(MemorySpec(), ExecutionSpec(10, 1), 1337)


def test_suite_count_is_dynamic_product_and_order_is_stable():
    suite = SuiteDefinition(
        "dynamic",
        (
            ModuleSweep("hot", (HotLoopSpec(64, 0), HotLoopSpec(128, 0))),
            ModuleSweep(
                "data_pressure",
                (DataAccessLoopSpec(4), DataAccessLoopSpec(8)),
                (
                    DataAttachment(LinearPointerChainSpec(1, 8)),
                    DataAttachment(RandomPointerChainSpec(2, 8)),
                ),
            ),
        ),
    )
    assert count_suite_cases(suite) == 6
    iterator = iter_suite_cases(suite, defaults=DEFAULTS)
    assert iter(iterator) is iterator
    cases = tuple(iterator)
    assert [case.benchmark.modules[0].instruction for case in cases[:2]] == [HotLoopSpec(64, 0), HotLoopSpec(128, 0)]
    assert len({case.case_id for case in cases}) == 6
    assert len({case.artifact_key for case in cases}) == 6


def test_suite_rejects_duplicate_blueprint_across_sweeps():
    suite = SuiteDefinition(
        "duplicate",
        (
            ModuleSweep("hot", (HotLoopSpec(64, 0),)),
            ModuleSweep("hot", (HotLoopSpec(64, 0),)),
        ),
    )
    with pytest.raises(SuiteValidationError, match="duplicate case_id"):
        count_suite_cases(suite)
