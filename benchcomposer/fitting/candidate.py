from __future__ import annotations

import math

from benchcomposer.domain.case import blueprint_from_module, encode_case_id
from benchcomposer.domain.errors import ErrorContext, FitError
from benchcomposer.domain.results import CandidateLibrary
from benchcomposer.fitting.config import FitConfig
from benchcomposer.fitting.models import FitCandidate
from benchcomposer.fitting.target import metric_target_mpki


def _error(message: str) -> FitError:
    return FitError(message, context=ErrorContext(stage="fit"))


def prepare_fit_candidates(
    library: CandidateLibrary,
    target_raw,
    config: FitConfig,
) -> tuple[FitCandidate, ...]:
    if library.schema_version != 1:
        raise _error("candidate library schema_version must be 1")
    prepared: list[FitCandidate] = []
    for index, record in enumerate(library.candidates):
        if record.completed_iterations < 1:
            raise _error(f"candidates[{index}].completed_iterations must be >= 1")
        expected_id = encode_case_id(blueprint_from_module(record.module))
        if record.candidate_id != expected_id:
            raise _error(f"candidates[{index}].candidate_id and module differ")
        observed_instructions = record.observed_raw_counts.values.get("instructions:u")
        if observed_instructions is None:
            continue
        instructions = float(observed_instructions) / record.completed_iterations
        if not math.isfinite(instructions) or instructions <= 0:
            continue
        unit_counts: dict[str, float] = {}
        per_instruction: dict[str, float] = {}
        repeat_scaled: dict[str, bool] = {}
        for metric in library.canonical_events:
            observed = record.observed_raw_counts.values.get(metric)
            value = 0.0 if observed is None else float(observed) / record.completed_iterations
            unit_counts[metric] = value
            per_instruction[metric] = value / instructions
            repeat_scaled[metric] = (
                metric == "instructions:u"
                or metric_target_mpki(metric, target_raw) >= config.count_scale_mpki_threshold
            )
        prepared.append(
            FitCandidate(
                candidate_id=record.candidate_id,
                module=record.module,
                unit_instructions=instructions,
                unit_counts=unit_counts,
                per_instruction=per_instruction,
                repeat_scaled=repeat_scaled,
            )
        )
    if not prepared:
        raise _error("candidate library contains no usable candidates")
    return tuple(prepared)


def effective_repeat_amount(candidate: FitCandidate, metric: str, amount: float) -> float:
    if not candidate.repeat_scaled.get(metric, True):
        return 1.0
    return float(amount)
