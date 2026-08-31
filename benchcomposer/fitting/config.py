from __future__ import annotations

import math
import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from benchcomposer.domain.errors import ConfigError, ErrorContext
from benchcomposer.domain.metrics import CANONICAL_RAW_EVENTS
from benchcomposer.fitting.target import (
    DEFAULT_RAW_VECTOR_METRICS,
    FitTarget,
    canonicalize_target_metrics,
    validate_fit_target,
)


@dataclass(frozen=True, slots=True)
class CandidateCleaningConfig:
    enabled: bool
    pareto_enabled: bool
    pareto_max_checks_per_family: int
    cluster_enabled: bool
    cosine_similarity_threshold: float
    min_keep_per_family: int


@dataclass(frozen=True, slots=True)
class SearchConfig:
    """MILP search settings migrated from icache_bench_search.

    ``f15`` minimizes normalized raw-counter and rate-centering residuals.
    ``pki`` centers every counter on its target per-instruction ratio.
    """

    objective_mode: str
    max_templates: int
    top_k: int
    candidate_pool_size: int
    candidate_pool_seed: int
    pricing_time_limit_seconds: float
    solve_time_limit_seconds: float
    total_time_limit_seconds: float
    mip_relative_gap: float
    gate_tolerance: float
    denominator_floor_fraction: float
    instructions_tolerance: float
    sparsity_lambda: float
    diversity_jaccard_distance: float
    maximum_repeat: int
    repeat_upper_scale: float
    counter_weight: float
    rate_nontlb_weight: float
    rate_tlb_weight: float
    pki_weight: float
    pki_itlb_weight: float
    pki_dtlb_weight: float
    rate_centering_weight: float
    instruction_anchor_lower: float
    instruction_anchor_upper: float
    minimum_repeat: int


@dataclass(frozen=True, slots=True)
class FitConfig:
    raw_vector_metrics: tuple[str, ...] | None
    primary_metrics: tuple[str, ...] | None
    secondary_metrics: tuple[str, ...] | None
    primary_count_mpki_threshold: float
    count_scale_mpki_threshold: float
    metric_weights: Mapping[str, float]
    cleaning: CandidateCleaningConfig
    search: SearchConfig

    def __post_init__(self) -> None:
        for field in ("raw_vector_metrics", "primary_metrics", "secondary_metrics"):
            value = getattr(self, field)
            if value is not None:
                object.__setattr__(self, field, tuple(value))
        object.__setattr__(self, "metric_weights", MappingProxyType(dict(self.metric_weights)))


@dataclass(frozen=True, slots=True)
class FittingSettings:
    config: FitConfig
    targets: Mapping[str, FitTarget]

    def __post_init__(self) -> None:
        object.__setattr__(self, "targets", MappingProxyType(dict(self.targets)))


def _config_error(path: str, detail: str, cause: BaseException | None = None) -> ConfigError:
    return ConfigError(f"{path}: {detail}", context=ErrorContext(stage="config"), cause=cause)


def _finite_positive(value: float, path: str, *, allow_zero: bool = False) -> None:
    if not math.isfinite(value) or (value < 0 if allow_zero else value <= 0):
        operator = ">= 0" if allow_zero else "> 0"
        raise _config_error(path, f"must be finite and {operator}")


def validate_fit_config(config: FitConfig) -> None:
    for name in ("primary_count_mpki_threshold", "count_scale_mpki_threshold"):
        value = getattr(config, name)
        if not math.isfinite(value) or value < 0:
            raise _config_error(name, "must be finite and >= 0")
    raw_set = set(CANONICAL_RAW_EVENTS)
    for name in ("raw_vector_metrics", "primary_metrics", "secondary_metrics"):
        metrics = getattr(config, name)
        if metrics is not None:
            if len(set(metrics)) != len(metrics) or any(metric not in raw_set for metric in metrics):
                raise _config_error(name, "must contain unique canonical raw events")
    if config.raw_vector_metrics is not None and "instructions:u" not in config.raw_vector_metrics:
        raise _config_error("raw_vector_metrics", "must include instructions:u")
    if config.primary_metrics is not None and config.secondary_metrics is not None:
        overlap = set(config.primary_metrics) & set(config.secondary_metrics)
        if overlap:
            raise _config_error("primary_metrics", f"overlaps secondary_metrics: {sorted(overlap)}")
    for metric, weight in config.metric_weights.items():
        if metric not in raw_set or not math.isfinite(weight) or weight <= 0:
            raise _config_error(
                f"metric_weights.{metric}",
                "must be a canonical raw event with finite weight > 0",
            )

    cleaning = config.cleaning
    if cleaning.pareto_max_checks_per_family < 0 or cleaning.min_keep_per_family < 0:
        raise _config_error("cleaning", "integer limits must be >= 0")
    if not 0 <= cleaning.cosine_similarity_threshold <= 1:
        raise _config_error("cleaning.cosine_similarity_threshold", "must be in [0, 1]")

    search = config.search
    if search.objective_mode not in {"f15", "pki"}:
        raise _config_error("search.objective_mode", "must be f15 or pki")
    for name in ("max_templates", "top_k", "candidate_pool_size", "maximum_repeat", "minimum_repeat"):
        if isinstance(getattr(search, name), bool) or getattr(search, name) < 1:
            raise _config_error(f"search.{name}", "must be an integer >= 1")
    if search.candidate_pool_size < search.max_templates:
        raise _config_error("search.candidate_pool_size", "must be >= max_templates")
    if search.candidate_pool_seed < 0:
        raise _config_error("search.candidate_pool_seed", "must be >= 0")
    if search.minimum_repeat > search.maximum_repeat:
        raise _config_error("search.minimum_repeat", "must be <= maximum_repeat")
    for name in (
        "pricing_time_limit_seconds",
        "solve_time_limit_seconds",
        "total_time_limit_seconds",
        "repeat_upper_scale",
        "counter_weight",
        "rate_nontlb_weight",
        "rate_tlb_weight",
        "pki_weight",
        "pki_itlb_weight",
        "pki_dtlb_weight",
        "rate_centering_weight",
    ):
        _finite_positive(float(getattr(search, name)), f"search.{name}")
    _finite_positive(search.sparsity_lambda, "search.sparsity_lambda", allow_zero=True)
    if not 0 <= search.mip_relative_gap < 1:
        raise _config_error("search.mip_relative_gap", "must be in [0, 1)")
    for name in ("gate_tolerance", "instructions_tolerance"):
        if not 0 < getattr(search, name) < 1:
            raise _config_error(f"search.{name}", "must be in (0, 1)")
    if not 0 < search.denominator_floor_fraction <= 1:
        raise _config_error("search.denominator_floor_fraction", "must be in (0, 1]")
    if not 0 < search.diversity_jaccard_distance <= 1:
        raise _config_error("search.diversity_jaccard_distance", "must be in (0, 1]")
    if not 0 < search.instruction_anchor_lower <= search.instruction_anchor_upper:
        raise _config_error(
            "search.instruction_anchor_lower",
            "must be > 0 and <= instruction_anchor_upper",
        )


def _table(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise _config_error(path, "must be a TOML table")
    return value


def _fields(value: Mapping[str, object], expected: set[str], path: str) -> None:
    if set(value) != expected:
        raise _config_error(
            path,
            f"field mismatch missing={sorted(expected-set(value))} extra={sorted(set(value)-expected)}",
        )


def _int(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _config_error(path, "must be an integer")
    return value


def _float(value: object, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _config_error(path, "must be numeric")
    return float(value)


def _bool(value: object, path: str) -> bool:
    if not isinstance(value, bool):
        raise _config_error(path, "must be bool")
    return value


def _text(value: object, path: str) -> str:
    if not isinstance(value, str) or not value:
        raise _config_error(path, "must be a non-empty string")
    return value


def _metric_tuple(value: object, path: str, *, raw: bool = False) -> tuple[str, ...] | None:
    if value == "auto":
        return None
    if value == "all":
        return DEFAULT_RAW_VECTOR_METRICS if raw else tuple(CANONICAL_RAW_EVENTS)
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise _config_error(path, "must be auto, all, or an array")
    if not all(isinstance(item, str) for item in value):
        raise _config_error(path, "array items must be strings")
    return tuple(value)


_SEARCH_FIELDS = {
    "objective_mode",
    "max_templates",
    "top_k",
    "candidate_pool_size",
    "candidate_pool_seed",
    "pricing_time_limit_seconds",
    "solve_time_limit_seconds",
    "total_time_limit_seconds",
    "mip_relative_gap",
    "gate_tolerance",
    "denominator_floor_fraction",
    "instructions_tolerance",
    "sparsity_lambda",
    "diversity_jaccard_distance",
    "maximum_repeat",
    "repeat_upper_scale",
    "counter_weight",
    "rate_nontlb_weight",
    "rate_tlb_weight",
    "pki_weight",
    "pki_itlb_weight",
    "pki_dtlb_weight",
    "rate_centering_weight",
    "instruction_anchor_lower",
    "instruction_anchor_upper",
    "minimum_repeat",
}


def _decode_search(value: Mapping[str, object], path: str) -> SearchConfig:
    _fields(value, _SEARCH_FIELDS, path)
    return SearchConfig(
        objective_mode=_text(value["objective_mode"], f"{path}.objective_mode"),
        max_templates=_int(value["max_templates"], f"{path}.max_templates"),
        top_k=_int(value["top_k"], f"{path}.top_k"),
        candidate_pool_size=_int(value["candidate_pool_size"], f"{path}.candidate_pool_size"),
        candidate_pool_seed=_int(value["candidate_pool_seed"], f"{path}.candidate_pool_seed"),
        pricing_time_limit_seconds=_float(value["pricing_time_limit_seconds"], f"{path}.pricing_time_limit_seconds"),
        solve_time_limit_seconds=_float(value["solve_time_limit_seconds"], f"{path}.solve_time_limit_seconds"),
        total_time_limit_seconds=_float(value["total_time_limit_seconds"], f"{path}.total_time_limit_seconds"),
        mip_relative_gap=_float(value["mip_relative_gap"], f"{path}.mip_relative_gap"),
        gate_tolerance=_float(value["gate_tolerance"], f"{path}.gate_tolerance"),
        denominator_floor_fraction=_float(value["denominator_floor_fraction"], f"{path}.denominator_floor_fraction"),
        instructions_tolerance=_float(value["instructions_tolerance"], f"{path}.instructions_tolerance"),
        sparsity_lambda=_float(value["sparsity_lambda"], f"{path}.sparsity_lambda"),
        diversity_jaccard_distance=_float(value["diversity_jaccard_distance"], f"{path}.diversity_jaccard_distance"),
        maximum_repeat=_int(value["maximum_repeat"], f"{path}.maximum_repeat"),
        repeat_upper_scale=_float(value["repeat_upper_scale"], f"{path}.repeat_upper_scale"),
        counter_weight=_float(value["counter_weight"], f"{path}.counter_weight"),
        rate_nontlb_weight=_float(value["rate_nontlb_weight"], f"{path}.rate_nontlb_weight"),
        rate_tlb_weight=_float(value["rate_tlb_weight"], f"{path}.rate_tlb_weight"),
        pki_weight=_float(value["pki_weight"], f"{path}.pki_weight"),
        pki_itlb_weight=_float(value["pki_itlb_weight"], f"{path}.pki_itlb_weight"),
        pki_dtlb_weight=_float(value["pki_dtlb_weight"], f"{path}.pki_dtlb_weight"),
        rate_centering_weight=_float(value["rate_centering_weight"], f"{path}.rate_centering_weight"),
        instruction_anchor_lower=_float(value["instruction_anchor_lower"], f"{path}.instruction_anchor_lower"),
        instruction_anchor_upper=_float(value["instruction_anchor_upper"], f"{path}.instruction_anchor_upper"),
        minimum_repeat=_int(value["minimum_repeat"], f"{path}.minimum_repeat"),
    )


def encode_search_config(search: SearchConfig) -> Mapping[str, object]:
    return MappingProxyType(
        {name: getattr(search, name) for name in sorted(_SEARCH_FIELDS)}
    )


def decode_search_config(value: object, path: str) -> SearchConfig:
    return _decode_search(_table(value, path), path)


def load_fitting_settings(path: Path) -> FittingSettings:
    requested = Path(path)
    try:
        resolved = requested.resolve(strict=True)
        with resolved.open("rb") as handle:
            payload = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise _config_error(str(requested), "could not read fitting TOML", exc) from exc
    top_fields = {
        "schema_version",
        "primary_count_mpki_threshold",
        "count_scale_mpki_threshold",
        "raw_vector_metrics",
        "primary_metrics",
        "secondary_metrics",
        "cleaning",
        "search",
        "metric_weights",
        "targets",
    }
    _fields(payload, top_fields, "fitting")
    if payload["schema_version"] != 2:
        raise _config_error("fitting.schema_version", "must be integer 2")
    cleaning_raw = _table(payload["cleaning"], "fitting.cleaning")
    _fields(
        cleaning_raw,
        {
            "enabled",
            "pareto_enabled",
            "pareto_max_checks_per_family",
            "cluster_enabled",
            "cosine_similarity_threshold",
            "min_keep_per_family",
        },
        "fitting.cleaning",
    )
    search_raw = _table(payload["search"], "fitting.search")
    weights_raw = _table(payload["metric_weights"], "fitting.metric_weights")
    config = FitConfig(
        raw_vector_metrics=_metric_tuple(payload["raw_vector_metrics"], "fitting.raw_vector_metrics", raw=True),
        primary_metrics=_metric_tuple(payload["primary_metrics"], "fitting.primary_metrics"),
        secondary_metrics=_metric_tuple(payload["secondary_metrics"], "fitting.secondary_metrics"),
        primary_count_mpki_threshold=_float(payload["primary_count_mpki_threshold"], "fitting.primary_count_mpki_threshold"),
        count_scale_mpki_threshold=_float(payload["count_scale_mpki_threshold"], "fitting.count_scale_mpki_threshold"),
        metric_weights={
            key: _float(item, f"fitting.metric_weights.{key}")
            for key, item in weights_raw.items()
        },
        cleaning=CandidateCleaningConfig(
            enabled=_bool(cleaning_raw["enabled"], "fitting.cleaning.enabled"),
            pareto_enabled=_bool(cleaning_raw["pareto_enabled"], "fitting.cleaning.pareto_enabled"),
            pareto_max_checks_per_family=_int(cleaning_raw["pareto_max_checks_per_family"], "fitting.cleaning.pareto_max_checks_per_family"),
            cluster_enabled=_bool(cleaning_raw["cluster_enabled"], "fitting.cleaning.cluster_enabled"),
            cosine_similarity_threshold=_float(cleaning_raw["cosine_similarity_threshold"], "fitting.cleaning.cosine_similarity_threshold"),
            min_keep_per_family=_int(cleaning_raw["min_keep_per_family"], "fitting.cleaning.min_keep_per_family"),
        ),
        search=_decode_search(search_raw, "fitting.search"),
    )
    validate_fit_config(config)

    targets_raw = _table(payload["targets"], "fitting.targets")
    targets: dict[str, FitTarget] = {}
    for target_id, raw in targets_raw.items():
        target_payload = _table(raw, f"fitting.targets.{target_id}")
        _fields(target_payload, {"total_instructions", "metrics"}, f"fitting.targets.{target_id}")
        metrics_raw = _table(target_payload["metrics"], f"fitting.targets.{target_id}.metrics")
        canonical = canonicalize_target_metrics(
            {
                key: _float(item, f"fitting.targets.{target_id}.metrics.{key}")
                for key, item in metrics_raw.items()
            }
        )
        target = FitTarget(
            target_id,
            _int(target_payload["total_instructions"], f"fitting.targets.{target_id}.total_instructions"),
            canonical,
        )
        validate_fit_target(target)
        targets[target_id] = target
    if not targets:
        raise _config_error("fitting.targets", "must not be empty")
    return FittingSettings(config=config, targets=targets)
