from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from pathlib import Path

from benchcomposer.domain.case import (
    blueprint_from_module,
    decode_case_id,
    encode_case_id,
    instantiate_blueprint,
)
from benchcomposer.domain.errors import ConfigError, ErrorContext, SerializationError
from benchcomposer.domain.results import ReportArtifacts, ReportFailure
from benchcomposer.fitting.config import (
    CandidateCleaningConfig,
    FitConfig,
    decode_search_config,
    encode_search_config,
    validate_fit_config,
)
from benchcomposer.fitting.models import (
    CleaningStats,
    FitCandidate,
    FitComputationResult,
    FitResult,
    FitSolution,
    MetricPartition,
    SearchStats,
)
from benchcomposer.fitting.target import FitTarget, canonicalize_target_metrics, validate_fit_target


def _error(message: str, cause: BaseException | None = None) -> SerializationError:
    return SerializationError(message, context=ErrorContext(stage="serialization"), cause=cause)


def _object(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise _error(f"{path}: expected object")
    return value


def _fields(value: Mapping[str, object], expected: set[str], path: str) -> None:
    if set(value) != expected:
        raise _error(f"{path}: field mismatch missing={sorted(expected-set(value))} extra={sorted(set(value)-expected)}")


def _array(value: object, path: str) -> Sequence[object]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise _error(f"{path}: expected array")
    return value


def _string(value: object, path: str) -> str:
    if not isinstance(value, str):
        raise _error(f"{path}: expected string")
    return value


def _int(value: object, path: str, *, minimum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _error(f"{path}: expected integer")
    if minimum is not None and value < minimum:
        raise _error(f"{path}: must be >= {minimum}")
    return value


def _float(value: object, path: str, *, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _error(f"{path}: expected number")
    result = float(value)
    if not math.isfinite(result) or (minimum is not None and result < minimum):
        raise _error(f"{path}: expected finite value >= {minimum}")
    return result


def _bool(value: object, path: str) -> bool:
    if not isinstance(value, bool):
        raise _error(f"{path}: expected bool")
    return value


def _optional_float(value: object, path: str) -> float | None:
    return None if value is None else _float(value, path)


def _float_mapping(value: object, path: str, *, optional: bool = False):
    raw = _object(value, path)
    return {
        key: None if optional and item is None else _float(item, f"{path}.{key}")
        for key, item in raw.items()
    }


def _encode_config(config: FitConfig) -> Mapping[str, object]:
    validate_fit_config(config)
    return {
        "raw_vector_metrics": None if config.raw_vector_metrics is None else list(config.raw_vector_metrics),
        "primary_metrics": None if config.primary_metrics is None else list(config.primary_metrics),
        "secondary_metrics": None if config.secondary_metrics is None else list(config.secondary_metrics),
        "primary_count_mpki_threshold": config.primary_count_mpki_threshold,
        "count_scale_mpki_threshold": config.count_scale_mpki_threshold,
        "metric_weights": dict(config.metric_weights),
        "cleaning": {
            "enabled": config.cleaning.enabled,
            "pareto_enabled": config.cleaning.pareto_enabled,
            "pareto_max_checks_per_family": config.cleaning.pareto_max_checks_per_family,
            "cluster_enabled": config.cleaning.cluster_enabled,
            "cosine_similarity_threshold": config.cleaning.cosine_similarity_threshold,
            "min_keep_per_family": config.cleaning.min_keep_per_family,
        },
        "search": {
            **encode_search_config(config.search),
        },
    }


def _metric_tuple(value: object, path: str) -> tuple[str, ...] | None:
    if value is None:
        return None
    return tuple(_string(item, f"{path}[{index}]") for index, item in enumerate(_array(value, path)))


def _decode_config(value: object) -> FitConfig:
    raw = _object(value, "fit_result.config")
    _fields(raw, {"raw_vector_metrics", "primary_metrics", "secondary_metrics", "primary_count_mpki_threshold", "count_scale_mpki_threshold", "metric_weights", "cleaning", "search"}, "fit_result.config")
    cleaning = _object(raw["cleaning"], "fit_result.config.cleaning")
    _fields(cleaning, {"enabled", "pareto_enabled", "pareto_max_checks_per_family", "cluster_enabled", "cosine_similarity_threshold", "min_keep_per_family"}, "fit_result.config.cleaning")
    try:
        search = decode_search_config(raw["search"], "fit_result.config.search")
    except ConfigError as exc:
        raise _error(str(exc), exc) from exc
    config = FitConfig(
        raw_vector_metrics=_metric_tuple(raw["raw_vector_metrics"], "fit_result.config.raw_vector_metrics"),
        primary_metrics=_metric_tuple(raw["primary_metrics"], "fit_result.config.primary_metrics"),
        secondary_metrics=_metric_tuple(raw["secondary_metrics"], "fit_result.config.secondary_metrics"),
        primary_count_mpki_threshold=_float(raw["primary_count_mpki_threshold"], "fit_result.config.primary_count_mpki_threshold", minimum=0),
        count_scale_mpki_threshold=_float(raw["count_scale_mpki_threshold"], "fit_result.config.count_scale_mpki_threshold", minimum=0),
        metric_weights=_float_mapping(raw["metric_weights"], "fit_result.config.metric_weights"),
        cleaning=CandidateCleaningConfig(
            _bool(cleaning["enabled"], "fit_result.config.cleaning.enabled"),
            _bool(cleaning["pareto_enabled"], "fit_result.config.cleaning.pareto_enabled"),
            _int(cleaning["pareto_max_checks_per_family"], "fit_result.config.cleaning.pareto_max_checks_per_family", minimum=0),
            _bool(cleaning["cluster_enabled"], "fit_result.config.cleaning.cluster_enabled"),
            _float(cleaning["cosine_similarity_threshold"], "fit_result.config.cleaning.cosine_similarity_threshold", minimum=0),
            _int(cleaning["min_keep_per_family"], "fit_result.config.cleaning.min_keep_per_family", minimum=0),
        ),
        search=search,
    )
    validate_fit_config(config)
    return config


def _encode_reports(reports: ReportArtifacts | None):
    if reports is None:
        return None
    return {
        "json_path": reports.json_path.as_posix(),
        "auxiliary_json_paths": [path.as_posix() for path in reports.auxiliary_json_paths],
        "csv_paths": [path.as_posix() for path in reports.csv_paths],
        "markdown_path": None if reports.markdown_path is None else reports.markdown_path.as_posix(),
        "png_paths": [path.as_posix() for path in reports.png_paths],
        "failures": [{"format": failure.format, "message": failure.message} for failure in reports.failures],
    }


def _decode_path(value: object, path: str) -> Path:
    result = Path(_string(value, path))
    if not result.is_absolute():
        raise _error(f"{path}: must be absolute")
    return result


def _decode_reports(value: object) -> ReportArtifacts | None:
    if value is None:
        return None
    raw = _object(value, "fit_result.reports")
    _fields(raw, {"json_path", "auxiliary_json_paths", "csv_paths", "markdown_path", "png_paths", "failures"}, "fit_result.reports")
    failures = []
    for index, item in enumerate(_array(raw["failures"], "fit_result.reports.failures")):
        failure = _object(item, f"fit_result.reports.failures[{index}]")
        _fields(failure, {"format", "message"}, f"fit_result.reports.failures[{index}]")
        failures.append(ReportFailure(_string(failure["format"], "failure.format"), _string(failure["message"], "failure.message")))
    markdown = raw["markdown_path"]
    return ReportArtifacts(
        json_path=_decode_path(raw["json_path"], "fit_result.reports.json_path"),
        auxiliary_json_paths=tuple(_decode_path(item, "fit_result.reports.auxiliary_json_paths") for item in _array(raw["auxiliary_json_paths"], "fit_result.reports.auxiliary_json_paths")),
        csv_paths=tuple(_decode_path(item, "fit_result.reports.csv_paths") for item in _array(raw["csv_paths"], "fit_result.reports.csv_paths")),
        markdown_path=None if markdown is None else _decode_path(markdown, "fit_result.reports.markdown_path"),
        png_paths=tuple(_decode_path(item, "fit_result.reports.png_paths") for item in _array(raw["png_paths"], "fit_result.reports.png_paths")),
        failures=tuple(failures),
    )


def encode_fit_result(result: FitResult) -> Mapping[str, object]:
    if result.schema_version != 2:
        raise _error("fit_result.schema_version: expected 2")
    validate_fit_target(result.target)
    solutions = []
    for solution in result.computation.solutions:
        if not (
            len(solution.candidate_indices)
            == len(solution.candidates)
            == len(solution.repeats)
        ):
            raise _error("fit_result.solution: selected candidate tuple lengths differ")
        selected = []
        for source_index, candidate, repeat in zip(
            solution.candidate_indices,
            solution.candidates,
            solution.repeats,
        ):
            case_id = candidate.candidate_id
            if encode_case_id(blueprint_from_module(candidate.module)) != case_id:
                raise _error("fit_result.solution: candidate case_id and module differ")
            selected.append(
                {
                    "source_index": source_index,
                    "case_id": case_id,
                    "repeat": repeat,
                    "unit_instructions": candidate.unit_instructions,
                    "unit_counts": dict(candidate.unit_counts),
                    "per_instruction": dict(candidate.per_instruction),
                    "repeat_scaled": dict(candidate.repeat_scaled),
                }
            )
        solutions.append(
            {
                "selected_candidates": selected,
                "raw_prediction": dict(solution.raw_prediction),
                "raw_relative_errors": dict(solution.raw_relative_errors),
                "raw_box_violations": dict(solution.raw_box_violations),
                "target_metric_prediction": dict(solution.target_metric_prediction),
                "feasible": solution.feasible,
                "max_hard_violation": solution.max_hard_violation,
                "mean_relative_error": solution.mean_relative_error,
                "objective": solution.objective,
                "solver_objective": solution.solver_objective,
                "mip_gap": solution.mip_gap,
                "dual_bound": solution.dual_bound,
            }
        )
    return {
        "schema_version": 2,
        "document_type": "fit_result",
        "workflow_id": result.workflow_id,
        "target": {
            "target_id": result.target.target_id,
            "total_instructions": result.target.total_instructions,
            "metrics": dict(result.target.metrics),
        },
        "config": _encode_config(result.config),
        "computation": {
            "target_raw": dict(result.computation.target_raw),
            "partition": {
                "primary": list(result.computation.partition.primary),
                "secondary": list(result.computation.partition.secondary),
            },
            "cleaning": {
                "input_count": result.computation.cleaning.input_count,
                "valid_count": result.computation.cleaning.valid_count,
                "output_count": result.computation.cleaning.output_count,
                "dominated_removed": result.computation.cleaning.dominated_removed,
                "clustered_removed": result.computation.cleaning.clustered_removed,
                "by_family_before": dict(result.computation.cleaning.by_family_before),
                "by_family_after": dict(result.computation.cleaning.by_family_after),
            },
            "search": {
                "algorithm": result.computation.search.algorithm,
                "objective_mode": result.computation.search.objective_mode,
                "input_candidate_count": result.computation.search.input_candidate_count,
                "pool_candidate_count": result.computation.search.pool_candidate_count,
                "pool_channel_counts": dict(result.computation.search.pool_channel_counts),
                "pricing_status": result.computation.search.pricing_status,
                "solve_attempts": result.computation.search.solve_attempts,
                "solve_statuses": list(result.computation.search.solve_statuses),
                "minimum_pairwise_jaccard_distance": result.computation.search.minimum_pairwise_jaccard_distance,
            },
            "solutions": solutions,
        },
        "reports": _encode_reports(result.reports),
    }


def decode_fit_result(payload: Mapping[str, object]) -> FitResult:
    root = _object(payload, "fit_result")
    _fields(root, {"schema_version", "document_type", "workflow_id", "target", "config", "computation", "reports"}, "fit_result")
    if _int(root["schema_version"], "fit_result.schema_version") != 2:
        raise _error("fit_result.schema_version: expected 2")
    if _string(root["document_type"], "fit_result.document_type") != "fit_result":
        raise _error("fit_result.document_type: expected fit_result")
    target_raw_payload = _object(root["target"], "fit_result.target")
    _fields(target_raw_payload, {"target_id", "total_instructions", "metrics"}, "fit_result.target")
    target = FitTarget(
        _string(target_raw_payload["target_id"], "fit_result.target.target_id"),
        _int(target_raw_payload["total_instructions"], "fit_result.target.total_instructions", minimum=1),
        canonicalize_target_metrics(_float_mapping(target_raw_payload["metrics"], "fit_result.target.metrics")),
    )
    validate_fit_target(target)
    config = _decode_config(root["config"])
    computation_raw = _object(root["computation"], "fit_result.computation")
    _fields(computation_raw, {"target_raw", "partition", "cleaning", "search", "solutions"}, "fit_result.computation")
    target_raw = _float_mapping(computation_raw["target_raw"], "fit_result.computation.target_raw")
    partition_raw = _object(computation_raw["partition"], "fit_result.computation.partition")
    _fields(partition_raw, {"primary", "secondary"}, "fit_result.computation.partition")
    partition = MetricPartition(
        tuple(_string(item, "partition.primary") for item in _array(partition_raw["primary"], "partition.primary")),
        tuple(_string(item, "partition.secondary") for item in _array(partition_raw["secondary"], "partition.secondary")),
    )
    cleaning_raw = _object(computation_raw["cleaning"], "fit_result.computation.cleaning")
    _fields(cleaning_raw, {"input_count", "valid_count", "output_count", "dominated_removed", "clustered_removed", "by_family_before", "by_family_after"}, "fit_result.computation.cleaning")
    cleaning = CleaningStats(
        _int(cleaning_raw["input_count"], "cleaning.input_count", minimum=0),
        _int(cleaning_raw["valid_count"], "cleaning.valid_count", minimum=0),
        _int(cleaning_raw["output_count"], "cleaning.output_count", minimum=0),
        _int(cleaning_raw["dominated_removed"], "cleaning.dominated_removed", minimum=0),
        _int(cleaning_raw["clustered_removed"], "cleaning.clustered_removed", minimum=0),
        {key: _int(value, f"cleaning.by_family_before.{key}", minimum=0) for key, value in _object(cleaning_raw["by_family_before"], "cleaning.by_family_before").items()},
        {key: _int(value, f"cleaning.by_family_after.{key}", minimum=0) for key, value in _object(cleaning_raw["by_family_after"], "cleaning.by_family_after").items()},
    )
    search_raw = _object(computation_raw["search"], "fit_result.computation.search")
    _fields(
        search_raw,
        {
            "algorithm",
            "objective_mode",
            "input_candidate_count",
            "pool_candidate_count",
            "pool_channel_counts",
            "pricing_status",
            "solve_attempts",
            "solve_statuses",
            "minimum_pairwise_jaccard_distance",
        },
        "fit_result.computation.search",
    )
    minimum_distance = search_raw["minimum_pairwise_jaccard_distance"]
    search_stats = SearchStats(
        algorithm=_string(search_raw["algorithm"], "search.algorithm"),
        objective_mode=_string(search_raw["objective_mode"], "search.objective_mode"),
        input_candidate_count=_int(search_raw["input_candidate_count"], "search.input_candidate_count", minimum=0),
        pool_candidate_count=_int(search_raw["pool_candidate_count"], "search.pool_candidate_count", minimum=0),
        pool_channel_counts={
            key: _int(value, f"search.pool_channel_counts.{key}", minimum=0)
            for key, value in _object(
                search_raw["pool_channel_counts"], "search.pool_channel_counts"
            ).items()
        },
        pricing_status=_string(search_raw["pricing_status"], "search.pricing_status"),
        solve_attempts=_int(search_raw["solve_attempts"], "search.solve_attempts", minimum=0),
        solve_statuses=tuple(
            _string(item, f"search.solve_statuses[{index}]")
            for index, item in enumerate(_array(search_raw["solve_statuses"], "search.solve_statuses"))
        ),
        minimum_pairwise_jaccard_distance=None
        if minimum_distance is None
        else _float(minimum_distance, "search.minimum_pairwise_jaccard_distance", minimum=0),
    )
    solutions: list[FitSolution] = []
    solution_fields = {"selected_candidates", "raw_prediction", "raw_relative_errors", "raw_box_violations", "target_metric_prediction", "feasible", "max_hard_violation", "mean_relative_error", "objective", "solver_objective", "mip_gap", "dual_bound"}
    selected_fields = {"source_index", "case_id", "repeat", "unit_instructions", "unit_counts", "per_instruction", "repeat_scaled"}
    for solution_index, item in enumerate(_array(computation_raw["solutions"], "fit_result.computation.solutions")):
        path = f"fit_result.computation.solutions[{solution_index}]"
        raw_solution = _object(item, path)
        _fields(raw_solution, solution_fields, path)
        indices: list[int] = []
        candidates: list[FitCandidate] = []
        repeats: list[int] = []
        for selected_index, selected_item in enumerate(_array(raw_solution["selected_candidates"], f"{path}.selected_candidates")):
            selected_path = f"{path}.selected_candidates[{selected_index}]"
            selected = _object(selected_item, selected_path)
            _fields(selected, selected_fields, selected_path)
            source_index = _int(selected["source_index"], f"{selected_path}.source_index", minimum=0)
            case_id = _string(selected["case_id"], f"{selected_path}.case_id")
            blueprint = decode_case_id(case_id)
            module = instantiate_blueprint(blueprint, instance_id="m0", repeat_count=1)
            unit_counts = _float_mapping(selected["unit_counts"], f"{selected_path}.unit_counts")
            per_instruction = _float_mapping(selected["per_instruction"], f"{selected_path}.per_instruction")
            repeat_raw = _object(selected["repeat_scaled"], f"{selected_path}.repeat_scaled")
            repeat_scaled = {key: _bool(value, f"{selected_path}.repeat_scaled.{key}") for key, value in repeat_raw.items()}
            if set(unit_counts) != set(per_instruction) or set(unit_counts) != set(repeat_scaled):
                raise _error(f"{selected_path}: unit metric fields differ")
            candidate = FitCandidate(
                candidate_id=case_id,
                module=module,
                unit_instructions=_float(selected["unit_instructions"], f"{selected_path}.unit_instructions", minimum=0),
                unit_counts=unit_counts,
                per_instruction=per_instruction,
                repeat_scaled=repeat_scaled,
            )
            if encode_case_id(blueprint_from_module(candidate.module)) != case_id:
                raise _error(f"{selected_path}.case_id: non-canonical module reconstruction")
            indices.append(source_index)
            candidates.append(candidate)
            repeats.append(_int(selected["repeat"], f"{selected_path}.repeat", minimum=1))
        if len(set(indices)) != len(indices):
            raise _error(f"{path}.selected_candidates: duplicate source_index")
        raw_prediction = _float_mapping(raw_solution["raw_prediction"], f"{path}.raw_prediction")
        metric_keys = set(target_raw)
        for field in ("raw_relative_errors", "raw_box_violations"):
            if set(_object(raw_solution[field], f"{path}.{field}")) != metric_keys:
                raise _error(f"{path}.{field}: keys differ from target_raw")
        if set(raw_prediction) != metric_keys:
            raise _error(f"{path}.raw_prediction: keys differ from target_raw")
        solutions.append(
            FitSolution(
                candidate_indices=tuple(indices),
                candidates=tuple(candidates),
                repeats=tuple(repeats),
                raw_prediction=raw_prediction,
                raw_relative_errors=_float_mapping(raw_solution["raw_relative_errors"], f"{path}.raw_relative_errors"),
                raw_box_violations=_float_mapping(raw_solution["raw_box_violations"], f"{path}.raw_box_violations"),
                target_metric_prediction=_float_mapping(raw_solution["target_metric_prediction"], f"{path}.target_metric_prediction", optional=True),
                feasible=_bool(raw_solution["feasible"], f"{path}.feasible"),
                max_hard_violation=_float(raw_solution["max_hard_violation"], f"{path}.max_hard_violation", minimum=0),
                mean_relative_error=_float(raw_solution["mean_relative_error"], f"{path}.mean_relative_error", minimum=0),
                objective=_float(raw_solution["objective"], f"{path}.objective", minimum=0),
                solver_objective=_float(raw_solution["solver_objective"], f"{path}.solver_objective", minimum=0),
                mip_gap=_optional_float(raw_solution["mip_gap"], f"{path}.mip_gap"),
                dual_bound=_optional_float(raw_solution["dual_bound"], f"{path}.dual_bound"),
            )
        )
    return FitResult(
        schema_version=2,
        workflow_id=_string(root["workflow_id"], "fit_result.workflow_id"),
        target=target,
        config=config,
        computation=FitComputationResult(
            target_raw=target_raw,
            partition=partition,
            cleaning=cleaning,
            search=search_stats,
            solutions=tuple(solutions),
        ),
        reports=_decode_reports(root["reports"]),
    )
