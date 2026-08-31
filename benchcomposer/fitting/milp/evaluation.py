from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

import numpy as np

from benchcomposer.domain.metrics import CANONICAL_RAW_EVENTS
from benchcomposer.fitting.candidate import effective_repeat_amount
from benchcomposer.fitting.config import FitConfig
from benchcomposer.fitting.milp.matrices import EPSILON, MetricMatrices, predict
from benchcomposer.fitting.models import FitCandidate, FitSolution
from benchcomposer.fitting.target import FitTarget, target_metric_prediction


@dataclass(frozen=True, slots=True)
class ObjectiveComponents:
    counter: float
    rate: float
    sparsity: float

    @property
    def total(self) -> float:
        return self.counter + self.rate + self.sparsity


@dataclass(frozen=True, slots=True)
class HardGateEvaluation:
    feasible: bool
    maximum_violation: float
    instructions_ratio: float


def jaccard_distance(left, right) -> float:
    left_set = set(left)
    right_set = set(right)
    union = left_set | right_set
    return 0.0 if not union else 1.0 - len(left_set & right_set) / len(union)


def _pki_metric_weight(metric: str, config: FitConfig) -> float:
    if metric in config.metric_weights:
        return config.metric_weights[metric]
    if metric.startswith(("l1i_tlb", "l2i_tlb")):
        return config.search.pki_itlb_weight
    if metric.startswith(("l1d_tlb", "l2d_tlb")):
        return config.search.pki_dtlb_weight
    return config.search.pki_weight


def objective_components(
    matrices: MetricMatrices,
    prediction: np.ndarray,
    selected_count: int,
    config: FitConfig,
) -> ObjectiveComponents:
    instruction_index = matrices.metric_index["instructions:u"]
    target_instructions = matrices.targets[instruction_index]
    if config.search.objective_mode == "pki":
        instruction_prediction = prediction[instruction_index]
        counter = 0.0
        for index, metric in enumerate(matrices.metrics):
            if metric == "instructions:u":
                continue
            target_ratio = matrices.targets[index] / target_instructions
            residual = abs(
                prediction[index] - target_ratio * instruction_prediction
            ) / matrices.counter_scale[index]
            counter += _pki_metric_weight(metric, config) * residual
        centered_rates = tuple(rate for rate in matrices.rate_specs if not rate.is_tlb)
    else:
        counter = sum(
            config.metric_weights.get(metric, config.search.counter_weight)
            * abs(prediction[index] - matrices.targets[index])
            / matrices.counter_scale[index]
            for index, metric in enumerate(matrices.metrics)
        )
        centered_rates = matrices.rate_specs

    rate_value = 0.0
    for rate in centered_rates:
        scale = max(abs(matrices.targets[rate.numerator_index]), 1.0)
        residual = abs(
            prediction[rate.numerator_index]
            - rate.target_rate * prediction[rate.denominator_index]
        ) / scale
        if config.search.objective_mode == "pki":
            weight = config.search.rate_centering_weight
        else:
            weight = (
                config.search.rate_tlb_weight
                if rate.is_tlb
                else config.search.rate_nontlb_weight
            )
        rate_value += weight * residual
    return ObjectiveComponents(
        counter=float(counter),
        rate=float(rate_value),
        sparsity=config.search.sparsity_lambda * selected_count,
    )


def evaluate_hard_gates(
    matrices: MetricMatrices,
    prediction: np.ndarray,
    config: FitConfig,
    *,
    solver_tolerance: float = 3e-5,
) -> HardGateEvaluation:
    violations: list[float] = []
    tolerance = config.search.gate_tolerance + solver_tolerance
    instruction_index = matrices.metric_index["instructions:u"]
    target_instructions = matrices.targets[instruction_index]
    instruction_prediction = prediction[instruction_index]
    instructions_ratio = float(instruction_prediction / target_instructions)
    if config.search.objective_mode == "pki":
        violations.extend(
            (
                max(
                    0.0,
                    config.search.instruction_anchor_lower
                    - instructions_ratio
                    - solver_tolerance,
                ),
                max(
                    0.0,
                    instructions_ratio
                    - config.search.instruction_anchor_upper
                    - solver_tolerance,
                ),
            )
        )
    else:
        violations.append(
            max(
                0.0,
                abs(instructions_ratio - 1.0)
                - config.search.instructions_tolerance
                - solver_tolerance,
            )
        )

    for rate in matrices.rate_specs:
        if rate.is_tlb:
            continue
        numerator = prediction[rate.numerator_index]
        denominator = prediction[rate.denominator_index]
        if rate.target_rate > EPSILON and denominator > EPSILON:
            rate_error = abs(numerator / denominator / rate.target_rate - 1.0)
            violations.append(max(0.0, rate_error - tolerance))
        else:
            scale = max(abs(matrices.targets[rate.numerator_index]), 1.0)
            violations.append(abs(numerator - rate.target_rate * denominator) / scale)
        denominator_target = matrices.targets[rate.denominator_index]
        if config.search.objective_mode == "pki":
            expected = denominator_target / target_instructions * instruction_prediction
        else:
            expected = denominator_target
        ratio = denominator / expected if expected > EPSILON else 0.0
        violations.append(
            max(0.0, config.search.denominator_floor_fraction - ratio - solver_tolerance)
        )
    maximum = max(violations, default=0.0)
    return HardGateEvaluation(maximum <= 1e-12, maximum, instructions_ratio)


def _all_metric_totals(
    candidates: tuple[FitCandidate, ...],
    positions: tuple[int, ...],
    repeats: tuple[int, ...],
) -> Mapping[str, float]:
    result: dict[str, float] = {}
    for metric in CANONICAL_RAW_EVENTS:
        total = 0.0
        for position, repeat in zip(positions, repeats):
            candidate = candidates[position]
            total += effective_repeat_amount(candidate, metric, float(repeat)) * float(
                candidate.unit_counts.get(metric, 0.0)
            )
        result[metric] = total
    return result


def build_milp_solution(
    positions: tuple[int, ...],
    repeats: tuple[int, ...],
    candidates: tuple[FitCandidate, ...],
    matrices: MetricMatrices,
    target: FitTarget,
    target_raw: Mapping[str, float],
    config: FitConfig,
    *,
    solver_objective: float,
    mip_gap: float | None,
    dual_bound: float | None,
) -> FitSolution:
    repeat_vector = np.zeros(matrices.repeat.shape[0], dtype=float)
    selected_vector = np.zeros_like(repeat_vector)
    for position, repeat in zip(positions, repeats):
        repeat_vector[position] = repeat
        selected_vector[position] = 1.0
    predicted_array = predict(matrices, repeat_vector, selected_vector)
    prediction = {
        metric: float(predicted_array[index])
        for index, metric in enumerate(matrices.metrics)
    }
    relative = {
        metric: (prediction[metric] - float(target_raw[metric]))
        / max(abs(float(target_raw[metric])), 1.0)
        for metric in matrices.metrics
    }
    raw_violations = {
        metric: max(0.0, abs(relative[metric]) - config.search.gate_tolerance)
        for metric in matrices.metrics
    }
    components = objective_components(matrices, predicted_array, len(positions), config)
    hard_gates = evaluate_hard_gates(matrices, predicted_array, config)
    totals = _all_metric_totals(candidates, positions, repeats)
    derived_prediction = target_metric_prediction(totals, target.metrics)
    mean_error = math.sqrt(
        sum(value * value for value in relative.values()) / max(1, len(relative))
    )
    selected_candidates = tuple(candidates[position] for position in positions)
    return FitSolution(
        candidate_indices=positions,
        candidates=selected_candidates,
        repeats=repeats,
        raw_prediction=prediction,
        raw_relative_errors=relative,
        raw_box_violations=raw_violations,
        target_metric_prediction=derived_prediction,
        feasible=hard_gates.feasible,
        max_hard_violation=hard_gates.maximum_violation,
        mean_relative_error=mean_error,
        objective=components.total,
        solver_objective=solver_objective,
        mip_gap=mip_gap,
        dual_bound=dual_bound,
    )
