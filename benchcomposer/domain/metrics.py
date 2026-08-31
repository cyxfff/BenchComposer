from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from types import MappingProxyType
from typing import Mapping


CANONICAL_RAW_EVENTS = (
    "cpu-cycles:u", "instructions:u", "br_retired:u", "br_mis_pred:u",
    "l1i_cache:u", "l1i_cache_refill:u", "l1i_tlb:u", "l1i_tlb_refill:u",
    "l2i_cache:u", "l2i_cache_refill:u", "l2i_tlb:u", "l2i_tlb_refill:u",
    "l1d_cache:u", "l1d_cache_refill:u", "l1d_tlb:u", "l1d_tlb_refill:u",
    "l2d_cache:u", "l2d_cache_refill:u", "l2d_tlb:u", "l2d_tlb_refill:u",
    "ll_cache:u", "ll_cache_miss:u",
)

DERIVED_METRIC_ORDER = (
    "ipc",
    "br_miss_rate",
    "l1i_miss_rate", "l1i_tlb_miss_rate", "l2i_miss_rate", "l2i_tlb_miss_rate",
    "l1d_miss_rate", "l1d_tlb_miss_rate", "l2d_miss_rate", "l2d_tlb_miss_rate",
    "ll_miss_rate",
    "br_retired_mpki", "br_mis_pred_mpki",
    "l1i_cache_mpki", "l1i_cache_refill_mpki", "l1i_tlb_mpki", "l1i_tlb_refill_mpki",
    "l2i_cache_mpki", "l2i_cache_refill_mpki", "l2i_tlb_mpki", "l2i_tlb_refill_mpki",
    "l1d_cache_mpki", "l1d_cache_refill_mpki", "l1d_tlb_mpki", "l1d_tlb_refill_mpki",
    "l2d_cache_mpki", "l2d_cache_refill_mpki", "l2d_tlb_mpki", "l2d_tlb_refill_mpki",
    "ll_cache_mpki", "ll_cache_miss_mpki",
)

_RATE_INPUTS = {
    "br_miss_rate": ("br_mis_pred:u", "br_retired:u"),
    "l1i_miss_rate": ("l1i_cache_refill:u", "l1i_cache:u"),
    "l1i_tlb_miss_rate": ("l1i_tlb_refill:u", "l1i_tlb:u"),
    "l2i_miss_rate": ("l2i_cache_refill:u", "l2i_cache:u"),
    "l2i_tlb_miss_rate": ("l2i_tlb_refill:u", "l2i_tlb:u"),
    "l1d_miss_rate": ("l1d_cache_refill:u", "l1d_cache:u"),
    "l1d_tlb_miss_rate": ("l1d_tlb_refill:u", "l1d_tlb:u"),
    "l2d_miss_rate": ("l2d_cache_refill:u", "l2d_cache:u"),
    "l2d_tlb_miss_rate": ("l2d_tlb_refill:u", "l2d_tlb:u"),
    "ll_miss_rate": ("ll_cache_miss:u", "ll_cache:u"),
}


def _ratio(values: Mapping[str, int | float | None], numerator: str, denominator: str) -> float | None:
    top = values.get(numerator)
    bottom = values.get(denominator)
    if top is None or bottom is None or bottom == 0:
        return None
    return float(top) / float(bottom)


def calculate_derived_metrics(
    raw_counts: Mapping[str, int | float | None],
) -> Mapping[str, float | None]:
    result: dict[str, float | None] = {}
    result["ipc"] = _ratio(raw_counts, "instructions:u", "cpu-cycles:u")
    for name, (numerator, denominator) in _RATE_INPUTS.items():
        result[name] = _ratio(raw_counts, numerator, denominator)
    instructions = raw_counts.get("instructions:u")
    for event in CANONICAL_RAW_EVENTS:
        if event in ("cpu-cycles:u", "instructions:u"):
            continue
        metric = event.removesuffix(":u") + "_mpki"
        value = raw_counts.get(event)
        result[metric] = (
            None
            if value is None or instructions is None or instructions == 0
            else float(value) / float(instructions) * 1000.0
        )
    return MappingProxyType({name: result[name] for name in DERIVED_METRIC_ORDER})


def aggregate_rounds(
    rounds: tuple[Mapping[str, int | None], ...],
    canonical_events: tuple[str, ...],
) -> Mapping[str, int | None]:
    result: dict[str, int | None] = {}
    for event in canonical_events:
        values = []
        for mapping in rounds:
            value = mapping[event]
            if value is not None:
                values.append(int(value))
        values.sort()
        if not values:
            result[event] = None
        elif len(values) % 2:
            result[event] = values[len(values) // 2]
        else:
            left = values[len(values) // 2 - 1]
            right = values[len(values) // 2]
            result[event] = int(
                (Decimal(left + right) / Decimal(2)).quantize(
                    Decimal("1"), rounding=ROUND_HALF_UP
                )
            )
    return MappingProxyType(result)
