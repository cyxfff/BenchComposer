from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

import numpy as np

from benchcomposer.fitting.candidate import effective_repeat_amount
from benchcomposer.fitting.models import FitCandidate
from benchcomposer.fitting.target import MISS_RATE_SPECS


EPSILON = 1e-12


def _readonly(value: np.ndarray) -> np.ndarray:
    result = np.array(value, dtype=float, copy=True)
    result.setflags(write=False)
    return result


@dataclass(frozen=True, slots=True)
class RateSpec:
    name: str
    numerator: str
    denominator: str
    numerator_index: int
    denominator_index: int
    target_rate: float
    is_tlb: bool


@dataclass(frozen=True, slots=True)
class MetricMatrices:
    metrics: tuple[str, ...]
    metric_index: Mapping[str, int]
    repeat: np.ndarray
    selected_once: np.ndarray
    targets: np.ndarray
    counter_scale: np.ndarray
    rate_specs: tuple[RateSpec, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "metrics", tuple(self.metrics))
        object.__setattr__(self, "metric_index", MappingProxyType(dict(self.metric_index)))
        for name in ("repeat", "selected_once", "targets", "counter_scale"):
            object.__setattr__(self, name, _readonly(getattr(self, name)))
        object.__setattr__(self, "rate_specs", tuple(self.rate_specs))


def build_metric_matrices(
    candidates: tuple[FitCandidate, ...],
    target_raw: Mapping[str, float],
) -> MetricMatrices:
    metrics = tuple(target_raw)
    metric_index = {metric: index for index, metric in enumerate(metrics)}
    repeat = np.zeros((len(candidates), len(metrics)), dtype=float)
    selected_once = np.zeros_like(repeat)
    for row, candidate in enumerate(candidates):
        for column, metric in enumerate(metrics):
            unit = float(candidate.unit_counts.get(metric, 0.0))
            if candidate.repeat_scaled.get(metric, True):
                repeat[row, column] = effective_repeat_amount(candidate, metric, 1.0) * unit
            else:
                selected_once[row, column] = unit

    targets = np.asarray([float(target_raw[metric]) for metric in metrics], dtype=float)
    rates: list[RateSpec] = []
    seen: set[tuple[str, str]] = set()
    for name, (numerator, denominator) in MISS_RATE_SPECS.items():
        pair = (numerator, denominator)
        if pair in seen or numerator not in metric_index or denominator not in metric_index:
            continue
        seen.add(pair)
        denominator_target = targets[metric_index[denominator]]
        if abs(denominator_target) <= EPSILON:
            continue
        rates.append(
            RateSpec(
                name=name,
                numerator=numerator,
                denominator=denominator,
                numerator_index=metric_index[numerator],
                denominator_index=metric_index[denominator],
                target_rate=float(targets[metric_index[numerator]] / denominator_target),
                is_tlb="_tlb_" in name,
            )
        )
    return MetricMatrices(
        metrics=metrics,
        metric_index=metric_index,
        repeat=repeat,
        selected_once=selected_once,
        targets=targets,
        counter_scale=np.maximum(np.abs(targets), 1.0),
        rate_specs=tuple(rates),
    )


def predict(
    matrices: MetricMatrices,
    repeats: np.ndarray,
    selected: np.ndarray,
) -> np.ndarray:
    return np.asarray(repeats, dtype=float) @ matrices.repeat + np.asarray(
        selected, dtype=float
    ) @ matrices.selected_once

