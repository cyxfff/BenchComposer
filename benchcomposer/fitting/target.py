from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Mapping

from benchcomposer.domain.errors import ErrorContext, FitError
from benchcomposer.domain.metrics import CANONICAL_RAW_EVENTS
from benchcomposer.domain.module import validate_public_id

if TYPE_CHECKING:
    from benchcomposer.fitting.config import FitConfig
    from benchcomposer.fitting.models import MetricPartition


TARGET_KEY_ALIASES = {
    "branch_miss_mpki": "br_mis_pred_mpki",
    "br_miss_mpki": "br_mis_pred_mpki",
    "branch_miss_rate": "br_miss_rate",
    "br_mis_pred_rate": "br_miss_rate",
}

MISS_RATE_SPECS = {
    "br_miss_rate": ("br_mis_pred:u", "br_retired:u"),
    "l1i_miss_rate": ("l1i_cache_refill:u", "l1i_cache:u"),
    "l2i_miss_rate": ("l2i_cache_refill:u", "l2i_cache:u"),
    "l1i_tlb_miss_rate": ("l1i_tlb_refill:u", "l1i_tlb:u"),
    "l2i_tlb_miss_rate": ("l2i_tlb_refill:u", "l2i_tlb:u"),
    "l1d_miss_rate": ("l1d_cache_refill:u", "l1d_cache:u"),
    "l2d_miss_rate": ("l2d_cache_refill:u", "l2d_cache:u"),
    "l1d_tlb_miss_rate": ("l1d_tlb_refill:u", "l1d_tlb:u"),
    "l2d_tlb_miss_rate": ("l2d_tlb_refill:u", "l2d_tlb:u"),
    "ll_miss_rate": ("ll_cache_miss:u", "ll_cache:u"),
}

ACCESS_PROXY_SPECS = {
    "l2i_cache_access_proxy_mpki": ("l2i_cache:u", "l2i_cache_refill_mpki", "l2i_miss_rate"),
    "l2i_tlb_access_proxy_mpki": ("l2i_tlb:u", "l2i_tlb_refill_mpki", "l2i_tlb_miss_rate"),
    "l2d_cache_access_proxy_mpki": ("l2d_cache:u", "l2d_cache_refill_mpki", "l2d_miss_rate"),
    "l2d_tlb_access_proxy_mpki": ("l2d_tlb:u", "l2d_tlb_refill_mpki", "l2d_tlb_miss_rate"),
}

DEFAULT_RAW_VECTOR_METRICS = (
    "instructions:u",
    *(event for event in CANONICAL_RAW_EVENTS if event not in ("cpu-cycles:u", "instructions:u")),
)

_MPKI_METRICS = {
    event.removesuffix(":u") + "_mpki"
    for event in CANONICAL_RAW_EVENTS
    if event not in ("cpu-cycles:u", "instructions:u")
}
SUPPORTED_TARGET_METRICS = set(CANONICAL_RAW_EVENTS) | _MPKI_METRICS | set(MISS_RATE_SPECS) | set(ACCESS_PROXY_SPECS)


@dataclass(frozen=True, slots=True)
class FitTarget:
    target_id: str
    total_instructions: int
    metrics: Mapping[str, float]

    def __post_init__(self) -> None:
        object.__setattr__(self, "metrics", MappingProxyType(dict(self.metrics)))


def _error(message: str) -> FitError:
    return FitError(message, context=ErrorContext(stage="fit"))


def canonicalize_target_metrics(metrics: Mapping[str, float]) -> Mapping[str, float]:
    result: dict[str, float] = {}
    for source, raw_value in metrics.items():
        key = TARGET_KEY_ALIASES.get(source, source)
        if key in result:
            raise _error(f"target.metrics.{source}: duplicate after alias canonicalization")
        if key == "ipc":
            raise _error("target.metrics.ipc: raw-count solver does not support ipc")
        if key not in SUPPORTED_TARGET_METRICS:
            raise _error(f"target.metrics.{source}: unsupported target metric")
        if isinstance(raw_value, bool) or not isinstance(raw_value, (int, float)):
            raise _error(f"target.metrics.{source}: must be numeric")
        value = float(raw_value)
        if not math.isfinite(value) or value < 0:
            raise _error(f"target.metrics.{source}: must be finite and >= 0")
        result[key] = value
    for proxy_metric, (_raw_key, refill_key, rate_key) in ACCESS_PROXY_SPECS.items():
        if proxy_metric not in result and refill_key in result and rate_key in result:
            rate = result[rate_key]
            if rate > 0:
                result[proxy_metric] = result[refill_key] / rate
    if not result:
        raise _error("target.metrics: must not be empty")
    return MappingProxyType(result)


def validate_fit_target(target: FitTarget) -> None:
    validate_public_id(target.target_id, "target.target_id")
    if isinstance(target.total_instructions, bool) or not isinstance(target.total_instructions, int) or target.total_instructions < 1:
        raise _error("target.total_instructions: must be an integer >= 1")
    canonical = canonicalize_target_metrics(target.metrics)
    if tuple(canonical.items()) != tuple(target.metrics.items()):
        raise _error("target.metrics: keys must already be canonical")


def metric_target_mpki(metric: str, target_raw: Mapping[str, float]) -> float:
    if metric == "instructions:u":
        return float("inf")
    instructions = max(float(target_raw.get("instructions:u", 0.0)), 1.0)
    return float(target_raw.get(metric, 0.0)) / instructions * 1000.0


def build_target_raw_counts(target: FitTarget, config: "FitConfig") -> Mapping[str, float]:
    validate_fit_target(target)
    source = canonicalize_target_metrics(target.metrics)
    instructions = float(target.total_instructions)
    explicit_instructions = source.get("instructions:u")
    if explicit_instructions is not None and not math.isclose(
        explicit_instructions, instructions, rel_tol=1e-12, abs_tol=0.0
    ):
        raise _error("target.metrics.instructions:u conflicts with total_instructions")

    counts: dict[str, float] = {"instructions:u": instructions}
    for event in CANONICAL_RAW_EVENTS:
        if event in source:
            counts[event] = source[event]
    for metric, value in source.items():
        if not metric.endswith("_mpki") or metric in ACCESS_PROXY_SPECS:
            continue
        raw_key = metric.removesuffix("_mpki") + ":u"
        if raw_key not in CANONICAL_RAW_EVENTS or raw_key == "instructions:u":
            continue
        derived = value * instructions / 1000.0
        if raw_key in counts and not math.isclose(counts[raw_key], derived, rel_tol=1e-12, abs_tol=0.0):
            raise _error(f"target.metrics.{metric} conflicts with {raw_key}")
        counts[raw_key] = derived

    changed = True
    while changed:
        changed = False
        for rate_metric, (numerator_key, denominator_key) in MISS_RATE_SPECS.items():
            if rate_metric not in source:
                continue
            rate = source[rate_metric]
            if not 0 <= rate <= 1:
                raise _error(f"target.metrics.{rate_metric}: must be in [0, 1]")
            numerator = counts.get(numerator_key)
            denominator = counts.get(denominator_key)
            if numerator is None and denominator is not None:
                counts[numerator_key] = denominator * rate
                changed = True
            elif denominator is None and numerator is not None and rate > 0:
                counts[denominator_key] = numerator / rate
                changed = True
            elif numerator is not None and denominator is not None:
                if rate == 0:
                    if numerator != 0:
                        raise _error(f"target.metrics.{rate_metric} conflicts with raw counters")
                elif not math.isclose(numerator / denominator, rate, rel_tol=1e-12, abs_tol=0.0):
                    raise _error(f"target.metrics.{rate_metric} conflicts with raw counters")

    metrics = (
        tuple(metric for metric in DEFAULT_RAW_VECTOR_METRICS if metric in counts)
        if config.raw_vector_metrics is None
        else config.raw_vector_metrics
    )
    if "instructions:u" not in metrics:
        raise _error("config.raw_vector_metrics must contain instructions:u")
    missing = [metric for metric in metrics if metric not in counts]
    if missing:
        raise _error(f"unable to derive target raw counters: missing={missing}")
    return MappingProxyType({metric: counts[metric] for metric in metrics})


def resolve_metric_partition(
    metrics: tuple[str, ...],
    target_raw: Mapping[str, float],
    config: "FitConfig",
) -> "MetricPartition":
    from benchcomposer.fitting.models import MetricPartition

    if config.primary_metrics is None:
        primary = tuple(
            metric
            for metric in metrics
            if metric == "instructions:u"
            or metric_target_mpki(metric, target_raw) >= config.primary_count_mpki_threshold
        )
    else:
        configured = set(config.primary_metrics)
        primary = tuple(metric for metric in metrics if metric in configured)
        if "instructions:u" not in primary:
            primary = ("instructions:u", *primary)
    if config.secondary_metrics is None:
        primary_set = set(primary)
        secondary = tuple(metric for metric in metrics if metric not in primary_set)
    else:
        configured = set(config.secondary_metrics)
        primary_set = set(primary)
        secondary = tuple(metric for metric in metrics if metric in configured and metric not in primary_set)
    if not primary:
        primary = tuple(metrics)
        secondary = ()
    return MetricPartition(primary=primary, secondary=secondary)


def target_metric_prediction(
    totals: Mapping[str, float],
    target_metrics: Mapping[str, float],
) -> Mapping[str, float | None]:
    instructions = totals.get("instructions:u", 0.0)
    result: dict[str, float | None] = {}
    for metric in target_metrics:
        if metric in CANONICAL_RAW_EVENTS:
            result[metric] = totals.get(metric, 0.0)
        elif metric in MISS_RATE_SPECS:
            numerator, denominator = MISS_RATE_SPECS[metric]
            bottom = totals.get(denominator, 0.0)
            result[metric] = None if bottom == 0 else totals.get(numerator, 0.0) / bottom
        elif metric in ACCESS_PROXY_SPECS:
            raw_key = ACCESS_PROXY_SPECS[metric][0]
            result[metric] = None if instructions <= 0 else 1000.0 * totals.get(raw_key, 0.0) / instructions
        elif metric.endswith("_mpki"):
            raw_key = metric.removesuffix("_mpki") + ":u"
            result[metric] = None if instructions <= 0 else 1000.0 * totals.get(raw_key, 0.0) / instructions
        else:
            raise _error(f"target metric {metric!r}: unsupported")
    return MappingProxyType(result)
