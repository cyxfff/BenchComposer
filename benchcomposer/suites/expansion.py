from __future__ import annotations

import hashlib
from collections.abc import Iterator

from benchcomposer.domain.benchmark import (
    BenchmarkSpec,
    validate_benchmark,
    validate_execution,
    validate_memory,
)
from benchcomposer.domain.case import (
    ModuleBlueprint,
    case_artifact_key,
    encode_case_id,
    instantiate_blueprint,
    validate_blueprint,
)
from benchcomposer.domain.errors import ErrorContext, SpecValidationError
from benchcomposer.domain.module import validate_public_id
from benchcomposer.domain.requests import BenchmarkDefaults
from benchcomposer.suites.definitions import BenchmarkCase, SuiteDefinition


class SuiteValidationError(SpecValidationError):
    pass


def _error(message: str) -> SuiteValidationError:
    return SuiteValidationError(
        message, context=ErrorContext(stage="suite_validation")
    )


def _blueprints(suite: SuiteDefinition):
    for sweep in suite.sweeps:
        for instruction in sweep.instructions:
            if sweep.attachments:
                for attachment in sweep.attachments:
                    yield ModuleBlueprint(
                        sweep.template_id,
                        instruction,
                        attachment.data,
                    )
            else:
                yield ModuleBlueprint(sweep.template_id, instruction)


def validate_suite(suite: SuiteDefinition) -> None:
    validate_public_id(suite.suite_id, "suite.suite_id")
    if not suite.sweeps:
        raise _error("suite.sweeps: must not be empty")
    for sweep_index, sweep in enumerate(suite.sweeps):
        validate_public_id(sweep.template_id, f"suite.sweeps[{sweep_index}].template_id")
        if not sweep.instructions:
            raise _error(f"suite.sweeps[{sweep_index}].instructions: must not be empty")
        if len(set(sweep.instructions)) != len(sweep.instructions):
            raise _error(f"suite.sweeps[{sweep_index}].instructions: contains duplicates")
        if len(set(sweep.attachments)) != len(sweep.attachments):
            raise _error(f"suite.sweeps[{sweep_index}].attachments: contains duplicates")
    seen_case: set[str] = set()
    seen_artifact: set[str] = set()
    seen_benchmark: set[str] = set()
    for blueprint in _blueprints(suite):
        validate_blueprint(blueprint)
        case_id = encode_case_id(blueprint)
        artifact_key = case_artifact_key(case_id)
        benchmark_id = "bench_" + hashlib.sha256(case_id.encode("ascii")).hexdigest()[:24]
        if case_id in seen_case or artifact_key in seen_artifact or benchmark_id in seen_benchmark:
            raise _error(f"suite produces duplicate case_id: {case_id}")
        seen_case.add(case_id)
        seen_artifact.add(artifact_key)
        seen_benchmark.add(benchmark_id)


def count_suite_cases(suite: SuiteDefinition) -> int:
    validate_suite(suite)
    return sum(
        len(sweep.instructions) * max(1, len(sweep.attachments))
        for sweep in suite.sweeps
    )


def validate_benchmark_defaults(defaults: BenchmarkDefaults) -> None:
    validate_memory(defaults.memory, "defaults.memory")
    validate_execution(defaults.execution, "defaults.execution")
    if isinstance(defaults.seed, bool) or not isinstance(defaults.seed, int) or not 0 <= defaults.seed <= 2**32 - 1:
        raise _error("defaults.seed: must be an integer in [0, 2**32-1]")


def iter_suite_cases(
    suite: SuiteDefinition,
    *,
    defaults: BenchmarkDefaults,
) -> Iterator[BenchmarkCase]:
    validate_suite(suite)
    validate_benchmark_defaults(defaults)
    for blueprint in _blueprints(suite):
        case_id = encode_case_id(blueprint)
        artifact_key = case_artifact_key(case_id)
        benchmark_id = "bench_" + hashlib.sha256(case_id.encode("ascii")).hexdigest()[:24]
        module = instantiate_blueprint(blueprint, instance_id="m0", repeat_count=1)
        benchmark = BenchmarkSpec(
            benchmark_id=benchmark_id,
            modules=(module,),
            memory=defaults.memory,
            execution=defaults.execution,
            seed=defaults.seed,
        )
        validate_benchmark(benchmark)
        yield BenchmarkCase(case_id, artifact_key, benchmark)
