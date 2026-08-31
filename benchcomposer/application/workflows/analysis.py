from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, replace
from pathlib import Path

from benchcomposer.application.ports import ReportWriter
from benchcomposer.application.workflows.common import create_workflow_root
from benchcomposer.domain.errors import ErrorContext, WorkflowError
from benchcomposer.domain.results import (
    AnalysisResult,
    CandidateLibrary,
    ClusterSummary,
    DimensionCoverage,
    FamilyMetricSummary,
    TargetResidual,
)
from benchcomposer.fitting.config import FitConfig
from benchcomposer.fitting.target import FitTarget, build_target_raw_counts


@dataclass(frozen=True, slots=True)
class AnalysisRequest:
    library: CandidateLibrary
    target: FitTarget | None
    fit_config: FitConfig | None
    output_dir: Path
    cosine_threshold: float = 0.995


def _cosine(left: tuple[float, ...], right: tuple[float, ...]) -> float:
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if left_norm == 0 or right_norm == 0:
        return 1.0 if left_norm == right_norm == 0 and left == right else 0.0
    return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)


def _components(indices: list[int], vectors: list[tuple[float, ...]], threshold: float) -> list[list[int]]:
    adjacency: dict[int, set[int]] = {index: set() for index in indices}
    for position, left in enumerate(indices):
        for right in indices[position + 1 :]:
            if _cosine(vectors[left], vectors[right]) >= threshold:
                adjacency[left].add(right)
                adjacency[right].add(left)
    components = []
    unseen = set(indices)
    while unseen:
        start = min(unseen)
        stack = [start]
        unseen.remove(start)
        component = []
        while stack:
            current = stack.pop()
            component.append(current)
            for neighbor in sorted(adjacency[current], reverse=True):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    stack.append(neighbor)
        components.append(sorted(component))
    return sorted(components, key=min)


class AnalysisWorkflow:
    def __init__(self, reports: ReportWriter) -> None:
        self._reports = reports

    def run(self, request: AnalysisRequest) -> AnalysisResult:
        if (request.target is None) != (request.fit_config is None):
            raise WorkflowError("analysis target and fit_config must both be present or absent", context=ErrorContext(stage="analysis"))
        if not 0 <= request.cosine_threshold <= 1:
            raise WorkflowError("cosine_threshold must be in [0, 1]", context=ErrorContext(stage="analysis"))
        candidates = request.library.candidates
        if not candidates:
            raise WorkflowError("analysis candidate library is empty", context=ErrorContext(stage="analysis"))
        dimensions = tuple(
            event
            for event in request.library.canonical_events
            if event != "instructions:u" and all(candidate.observed_raw_counts.values.get(event) is not None for candidate in candidates)
        )
        if not dimensions:
            raise WorkflowError("analysis has no complete non-instruction dimensions", context=ErrorContext(stage="analysis"))
        per_instruction: list[dict[str, float]] = []
        vectors: list[tuple[float, ...]] = []
        for index, candidate in enumerate(candidates):
            observed_instructions = candidate.observed_raw_counts.values.get("instructions:u")
            if observed_instructions is None or float(observed_instructions) <= 0:
                raise WorkflowError(f"candidate {index} has invalid instructions", context=ErrorContext(stage="analysis"))
            ratios = {}
            for metric in dimensions:
                observed_value = candidate.observed_raw_counts.values[metric]
                if observed_value is None:
                    raise WorkflowError(f"candidate {index} has missing {metric}", context=ErrorContext(stage="analysis"))
                ratios[metric] = float(observed_value) / float(observed_instructions)
            per_instruction.append(ratios)
            vectors.append(tuple(ratios[metric] for metric in dimensions))
        family_order = list(dict.fromkeys(candidate.module.template_id for candidate in candidates))
        clusters = []
        cluster_id = 0
        for family in family_order:
            indices = [index for index, candidate in enumerate(candidates) if candidate.module.template_id == family]
            for component in _components(indices, vectors, request.cosine_threshold):
                representative = min(
                    component,
                    key=lambda index: (
                        sum(1.0 - _cosine(vectors[index], vectors[other]) for other in component),
                        index,
                    ),
                )
                clusters.append(ClusterSummary(cluster_id, family, tuple(candidates[index].candidate_id for index in component), candidates[representative].candidate_id))
                cluster_id += 1
        family_summary = []
        for family in family_order:
            indices = [index for index, candidate in enumerate(candidates) if candidate.module.template_id == family]
            for metric in dimensions:
                family_values = [per_instruction[index][metric] for index in indices]
                family_summary.append(FamilyMetricSummary(family, metric, len(indices), min(family_values), statistics.median(family_values), max(family_values)))
        target_raw = None
        target_per: dict[str, float] = {}
        if request.target is not None and request.fit_config is not None:
            target_raw = build_target_raw_counts(request.target, request.fit_config)
            target_instructions = target_raw["instructions:u"]
            target_per = {metric: target_raw[metric] / target_instructions for metric in dimensions if metric in target_raw}
        coverage = []
        for metric in dimensions:
            dimension_values = [row[metric] for row in per_instruction]
            target_value = target_per.get(metric)
            coverage.append(DimensionCoverage(metric, min(dimension_values), statistics.median(dimension_values), max(dimension_values), target_value, None if target_value is None else min(dimension_values) <= target_value <= max(dimension_values)))
        residuals = []
        if target_raw is not None:
            instructions = target_raw["instructions:u"]
            for metric in target_raw:
                if metric == "instructions:u" or metric not in dimensions:
                    continue
                target_value = target_raw[metric] / instructions
                nearest = min(
                    range(len(candidates)),
                    key=lambda index: (abs(per_instruction[index][metric] - target_value), index),
                )
                nearest_value = per_instruction[nearest][metric]
                absolute = abs(nearest_value - target_value)
                residuals.append(TargetResidual(metric, target_value, candidates[nearest].candidate_id, nearest_value, absolute, None if target_value == 0 else absolute / abs(target_value)))
        workflow_id, root = create_workflow_root(request.output_dir, "analysis")
        result = AnalysisResult(1, workflow_id, tuple(clusters), tuple(family_summary), tuple(coverage), tuple(residuals), None)
        reports = self._reports.render_analysis(result, root / "results")
        return replace(result, reports=reports)
