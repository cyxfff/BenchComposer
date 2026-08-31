from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp  # type: ignore[import-untyped]

from benchcomposer.fitting.config import FitConfig
from benchcomposer.fitting.milp.matrices import EPSILON, MetricMatrices, RateSpec
from benchcomposer.fitting.models import FitCandidate


class _Rows:
    def __init__(self) -> None:
        self._columns: list[np.ndarray] = []
        self._values: list[np.ndarray] = []
        self.lower: list[float] = []
        self.upper: list[float] = []
        self.keys: list[tuple[str, ...]] = []

    def append(
        self,
        columns,
        values,
        lower: float,
        upper: float,
        key: tuple[str, ...],
    ) -> None:
        column_array = np.asarray(columns, dtype=np.int64)
        value_array = np.asarray(values, dtype=float)
        keep = value_array != 0.0
        self._columns.append(column_array[keep])
        self._values.append(value_array[keep])
        self.lower.append(float(lower))
        self.upper.append(float(upper))
        self.keys.append(key)

    def matrix(self, variable_count: int) -> sp.csr_matrix:
        counts = np.asarray([len(item) for item in self._columns], dtype=np.int64)
        indptr = np.zeros(len(counts) + 1, dtype=np.int64)
        np.cumsum(counts, out=indptr[1:])
        indices = (
            np.concatenate(self._columns)
            if self._columns
            else np.asarray([], dtype=np.int64)
        )
        values = (
            np.concatenate(self._values)
            if self._values
            else np.asarray([], dtype=float)
        )
        return sp.csr_matrix((values, indices, indptr), shape=(len(counts), variable_count))


@dataclass(frozen=True, slots=True)
class DiversityCut:
    selected_positions: tuple[int, ...]
    minimum_distance: float


@dataclass(frozen=True, slots=True)
class MilpModel:
    matrices: MetricMatrices
    subset: tuple[int, ...]
    objective: np.ndarray
    integrality: np.ndarray
    lower_bounds: np.ndarray
    upper_bounds: np.ndarray
    constraints: sp.csr_matrix
    constraint_lower: np.ndarray
    constraint_upper: np.ndarray
    row_keys: tuple[tuple[str, ...], ...]
    repeat_bounds: np.ndarray
    hard_rates: tuple[RateSpec, ...]
    residual_count: int

    @property
    def candidate_count(self) -> int:
        return len(self.subset)

    def repeat_column(self, local_index: int) -> int:
        return local_index

    def selection_column(self, local_index: int) -> int:
        return self.candidate_count + local_index


def _pki_weight(metric: str, config: FitConfig) -> float:
    if metric in config.metric_weights:
        return config.metric_weights[metric]
    if metric.startswith(("l1i_tlb", "l2i_tlb")):
        return config.search.pki_itlb_weight
    if metric.startswith(("l1d_tlb", "l2d_tlb")):
        return config.search.pki_dtlb_weight
    return config.search.pki_weight


def _repeat_bounds(
    matrices: MetricMatrices,
    subset: tuple[int, ...],
    config: FitConfig,
) -> np.ndarray:
    instruction_index = matrices.metric_index["instructions:u"]
    target = matrices.targets[instruction_index]
    if config.search.objective_mode == "pki":
        target *= config.search.instruction_anchor_upper
    result = []
    for position in subset:
        per_repeat = max(
            matrices.repeat[position, instruction_index],
            matrices.selected_once[position, instruction_index],
            1.0,
        )
        estimated = math.ceil(target / per_repeat * config.search.repeat_upper_scale)
        result.append(max(1, min(estimated, config.search.maximum_repeat)))
    return np.asarray(result, dtype=float)


def build_milp_model(
    candidates: tuple[FitCandidate, ...],
    matrices: MetricMatrices,
    config: FitConfig,
    *,
    subset: tuple[int, ...] | None = None,
    diversity_cuts: tuple[DiversityCut, ...] = (),
    fixed_selection: bool = False,
) -> MilpModel:
    if len(candidates) != matrices.repeat.shape[0]:
        raise ValueError("candidate tuple and metric matrices differ")
    positions = tuple(range(matrices.repeat.shape[0])) if subset is None else tuple(subset)
    candidate_count = len(positions)
    if candidate_count == 0:
        raise ValueError("MILP subset must not be empty")
    repeat_coefficients = matrices.repeat[list(positions), :]
    once_coefficients = matrices.selected_once[list(positions), :]
    instruction_index = matrices.metric_index["instructions:u"]
    target_instructions = float(matrices.targets[instruction_index])

    residual_repeat: list[np.ndarray] = []
    residual_once: list[np.ndarray] = []
    residual_rhs: list[float] = []
    residual_weights: list[float] = []
    residual_keys: list[tuple[str, ...]] = []
    if config.search.objective_mode == "pki":
        for index, metric in enumerate(matrices.metrics):
            if metric == "instructions:u":
                continue
            ratio = matrices.targets[index] / target_instructions
            scale = matrices.counter_scale[index]
            residual_repeat.append(
                (repeat_coefficients[:, index] - ratio * repeat_coefficients[:, instruction_index])
                / scale
            )
            residual_once.append(
                (once_coefficients[:, index] - ratio * once_coefficients[:, instruction_index])
                / scale
            )
            residual_rhs.append(0.0)
            residual_weights.append(_pki_weight(metric, config))
            residual_keys.append(("pki", metric))
        centered_rates = tuple(rate for rate in matrices.rate_specs if not rate.is_tlb)
    else:
        for index, metric in enumerate(matrices.metrics):
            scale = matrices.counter_scale[index]
            residual_repeat.append(repeat_coefficients[:, index] / scale)
            residual_once.append(once_coefficients[:, index] / scale)
            residual_rhs.append(matrices.targets[index] / scale)
            residual_weights.append(
                config.metric_weights.get(metric, config.search.counter_weight)
            )
            residual_keys.append(("counter", metric))
        centered_rates = matrices.rate_specs

    for rate in centered_rates:
        scale = max(abs(matrices.targets[rate.numerator_index]), 1.0)
        residual_repeat.append(
            (
                repeat_coefficients[:, rate.numerator_index]
                - rate.target_rate * repeat_coefficients[:, rate.denominator_index]
            )
            / scale
        )
        residual_once.append(
            (
                once_coefficients[:, rate.numerator_index]
                - rate.target_rate * once_coefficients[:, rate.denominator_index]
            )
            / scale
        )
        residual_rhs.append(0.0)
        if config.search.objective_mode == "pki":
            weight = config.search.rate_centering_weight
        else:
            weight = (
                config.search.rate_tlb_weight
                if rate.is_tlb
                else config.search.rate_nontlb_weight
            )
        residual_weights.append(weight)
        residual_keys.append(("rate", rate.name))

    residual_count = len(residual_rhs)
    variable_count = 2 * candidate_count + 2 * residual_count
    objective = np.zeros(variable_count, dtype=float)
    objective[candidate_count : 2 * candidate_count] = config.search.sparsity_lambda
    objective[2 * candidate_count : 2 * candidate_count + residual_count] = residual_weights
    objective[2 * candidate_count + residual_count :] = residual_weights

    repeat_bounds = _repeat_bounds(matrices, positions, config)
    lower_bounds = np.zeros(variable_count, dtype=float)
    upper_bounds = np.full(variable_count, np.inf, dtype=float)
    upper_bounds[:candidate_count] = repeat_bounds
    upper_bounds[candidate_count : 2 * candidate_count] = 1.0
    if fixed_selection:
        lower_bounds[candidate_count : 2 * candidate_count] = 1.0
    integrality = np.zeros(variable_count, dtype=int)
    integrality[: 2 * candidate_count] = 1

    rows = _Rows()
    repeat_columns = np.arange(candidate_count, dtype=np.int64)
    selection_columns = candidate_count + repeat_columns
    combined_columns = np.concatenate([repeat_columns, selection_columns])
    for index in range(residual_count):
        columns = np.concatenate(
            [
                combined_columns,
                [2 * candidate_count + index, 2 * candidate_count + residual_count + index],
            ]
        )
        values = np.concatenate(
            [residual_repeat[index], residual_once[index], [-1.0, 1.0]]
        )
        rows.append(
            columns,
            values,
            residual_rhs[index],
            residual_rhs[index],
            residual_keys[index],
        )

    minimum_repeat = config.search.minimum_repeat if config.search.objective_mode == "pki" else 1
    for local, position in enumerate(positions):
        rows.append(
            [local, candidate_count + local],
            [1.0, -repeat_bounds[local]],
            -np.inf,
            0.0,
            ("link_upper", str(position)),
        )
        rows.append(
            [local, candidate_count + local],
            [-1.0, float(minimum_repeat)],
            -np.inf,
            0.0,
            ("link_lower", str(position)),
        )

    hard_rates = tuple(rate for rate in matrices.rate_specs if not rate.is_tlb)
    tolerance = config.search.gate_tolerance
    alpha = config.search.denominator_floor_fraction
    for rate in hard_rates:
        scale = max(abs(matrices.targets[rate.numerator_index]), 1.0)
        upper_rate = (1.0 + tolerance) * rate.target_rate
        lower_rate = max(0.0, 1.0 - tolerance) * rate.target_rate
        rows.append(
            combined_columns,
            np.concatenate(
                [
                    (
                        repeat_coefficients[:, rate.numerator_index]
                        - upper_rate * repeat_coefficients[:, rate.denominator_index]
                    )
                    / scale,
                    (
                        once_coefficients[:, rate.numerator_index]
                        - upper_rate * once_coefficients[:, rate.denominator_index]
                    )
                    / scale,
                ]
            ),
            -np.inf,
            0.0,
            ("rate_upper", rate.name),
        )
        rows.append(
            combined_columns,
            np.concatenate(
                [
                    (
                        lower_rate * repeat_coefficients[:, rate.denominator_index]
                        - repeat_coefficients[:, rate.numerator_index]
                    )
                    / scale,
                    (
                        lower_rate * once_coefficients[:, rate.denominator_index]
                        - once_coefficients[:, rate.numerator_index]
                    )
                    / scale,
                ]
            ),
            -np.inf,
            0.0,
            ("rate_lower", rate.name),
        )
        denominator_target = matrices.targets[rate.denominator_index]
        if abs(denominator_target) <= EPSILON:
            continue
        if config.search.objective_mode == "pki":
            target_ratio = denominator_target / target_instructions
            denominator_repeat = (
                repeat_coefficients[:, rate.denominator_index]
                - alpha * target_ratio * repeat_coefficients[:, instruction_index]
            ) / denominator_target
            denominator_once = (
                once_coefficients[:, rate.denominator_index]
                - alpha * target_ratio * once_coefficients[:, instruction_index]
            ) / denominator_target
            lower = 0.0
        else:
            denominator_repeat = repeat_coefficients[:, rate.denominator_index] / denominator_target
            denominator_once = once_coefficients[:, rate.denominator_index] / denominator_target
            lower = alpha
        rows.append(
            combined_columns,
            np.concatenate([denominator_repeat, denominator_once]),
            lower,
            np.inf,
            ("denominator_floor", rate.name),
        )

    instruction_values = np.concatenate(
        [
            repeat_coefficients[:, instruction_index],
            once_coefficients[:, instruction_index],
        ]
    ) / max(target_instructions, 1.0)
    if config.search.objective_mode == "pki":
        instruction_lower = config.search.instruction_anchor_lower
        instruction_upper = config.search.instruction_anchor_upper
    else:
        instruction_lower = 1.0 - config.search.instructions_tolerance
        instruction_upper = 1.0 + config.search.instructions_tolerance
    rows.append(
        combined_columns,
        instruction_values,
        instruction_lower,
        instruction_upper,
        ("instructions_band",),
    )

    maximum_templates = max(config.search.max_templates, candidate_count) if fixed_selection else config.search.max_templates
    rows.append(
        selection_columns,
        np.ones(candidate_count),
        float(candidate_count if fixed_selection else 1),
        float(candidate_count if fixed_selection else maximum_templates),
        ("cardinality",),
    )

    for cut_index, cut in enumerate(diversity_cuts):
        selected_set = set(cut.selected_positions)
        one_minus = 1.0 - cut.minimum_distance
        coefficients = np.asarray(
            [1.0 if position in selected_set else -one_minus for position in positions],
            dtype=float,
        )
        rows.append(
            selection_columns,
            coefficients,
            -np.inf,
            one_minus * len(selected_set),
            ("jaccard", str(cut_index)),
        )
    return MilpModel(
        matrices=matrices,
        subset=positions,
        objective=objective,
        integrality=integrality,
        lower_bounds=lower_bounds,
        upper_bounds=upper_bounds,
        constraints=rows.matrix(variable_count),
        constraint_lower=np.asarray(rows.lower, dtype=float),
        constraint_upper=np.asarray(rows.upper, dtype=float),
        row_keys=tuple(rows.keys),
        repeat_bounds=repeat_bounds,
        hard_rates=hard_rates,
        residual_count=residual_count,
    )


def decode_solution(model: MilpModel, values: np.ndarray) -> tuple[tuple[int, ...], tuple[int, ...]]:
    positions: list[int] = []
    repeats: list[int] = []
    for local, position in enumerate(model.subset):
        repeat = max(0, int(round(float(values[model.repeat_column(local)]))))
        if repeat > 0:
            positions.append(position)
            repeats.append(repeat)
    return tuple(positions), tuple(repeats)
