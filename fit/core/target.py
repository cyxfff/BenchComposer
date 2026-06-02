#!/usr/bin/env python3

from fit.core.candidate_pool import MISS_RATE_SPECS, RAW_METRIC_SET, TARGET_KEY_ALIASES


EPS = 1e-12

DEFAULT_RAW_VECTOR_METRICS = [
    "instructions:u",
    "br_retired:u",
    "br_mis_pred:u",
    "l1i_cache:u",
    "l1i_cache_refill:u",
    "l1i_tlb:u",
    "l1i_tlb_refill:u",
    "l2i_cache:u",
    "l2i_cache_refill:u",
    "l2i_tlb:u",
    "l2i_tlb_refill:u",
    "l1d_cache:u",
    "l1d_cache_refill:u",
    "l1d_tlb:u",
    "l1d_tlb_refill:u",
    "l2d_cache:u",
    "l2d_cache_refill:u",
    "l2d_tlb:u",
    "l2d_tlb_refill:u",
    "ll_cache:u",
    "ll_cache_miss:u",
]


def derive_target_raw_counts(target, fit_total_instructions):
    if "ipc" in target:
        raise ValueError(
            "raw_count_sparse_solver only supports raw-count dimensions; "
            "remove 'ipc' from FIT_CONFIG['target'] for this solver."
        )

    counts = {"instructions:u": float(target.get("instructions:u", fit_total_instructions))}
    for metric, value in target.items():
        canonical = TARGET_KEY_ALIASES.get(metric, metric)
        if canonical in RAW_METRIC_SET:
            counts[canonical] = float(value)
            continue
        if canonical.endswith("_mpki"):
            raw_key = canonical[: -len("_mpki")] + ":u"
            if raw_key in RAW_METRIC_SET and raw_key != "instructions:u":
                counts[raw_key] = float(value) * counts["instructions:u"] / 1000.0

    changed = True
    while changed:
        changed = False
        for rate_metric, (numerator_key, denominator_key) in MISS_RATE_SPECS.items():
            if rate_metric not in target:
                continue
            rate_value = float(target[rate_metric])
            numerator = counts.get(numerator_key)
            denominator = counts.get(denominator_key)
            if numerator is None and denominator is not None:
                counts[numerator_key] = denominator * rate_value
                changed = True
            elif denominator is None and numerator is not None and rate_value > EPS:
                counts[denominator_key] = numerator / rate_value
                changed = True
    return counts


def resolve_raw_vector_metrics(config, target_counts):
    configured = config.get("raw_vector_metrics", "auto")
    if configured in (None, "", "auto"):
        metrics = [metric for metric in DEFAULT_RAW_VECTOR_METRICS if metric in target_counts]
    elif configured == "all":
        metrics = list(DEFAULT_RAW_VECTOR_METRICS)
    else:
        metrics = [TARGET_KEY_ALIASES.get(metric, metric) for metric in configured]

    if "instructions:u" not in metrics:
        metrics.insert(0, "instructions:u")

    unknown = [metric for metric in metrics if metric not in RAW_METRIC_SET and metric != "instructions:u"]
    if unknown:
        raise ValueError(f"raw_vector_metrics contains unsupported raw events: {unknown}")
    return metrics


def build_target_raw_counts(target, fit_total_instructions, config=None):
    counts = derive_target_raw_counts(target, fit_total_instructions)
    raw_vector_metrics = resolve_raw_vector_metrics(config or {}, counts)
    missing = [metric for metric in raw_vector_metrics if metric not in counts]
    if missing:
        raise ValueError(
            "unable to derive all raw target counts from FIT_CONFIG['target']; "
            f"missing={missing}"
        )
    return {metric: counts[metric] for metric in raw_vector_metrics}


def metric_target_mpki(metric, target_raw):
    if metric == "instructions:u":
        return float("inf")
    instructions = max(float(target_raw.get("instructions:u", 0.0)), 1.0)
    return float(target_raw.get(metric, 0.0)) / instructions * 1000.0


def metric_scales_with_repeat(metric, target_raw, config=None):
    threshold = float((config or {}).get("count_scale_mpki_threshold", 0.5))
    return metric == "instructions:u" or metric_target_mpki(metric, target_raw) >= threshold


def resolve_metric_partition(raw_vector_metrics, target_raw, config=None):
    config = config or {}
    configured_primary = config.get("primary_metrics", "auto")
    configured_secondary = config.get("secondary_metrics", "auto")
    threshold = float(config.get("primary_count_mpki_threshold", config.get("count_scale_mpki_threshold", 0.5)))

    if configured_primary in (None, "", "auto"):
        primary = [
            metric
            for metric in raw_vector_metrics
            if metric == "instructions:u" or metric_target_mpki(metric, target_raw) >= threshold
        ]
    else:
        primary_set = {TARGET_KEY_ALIASES.get(metric, metric) for metric in configured_primary}
        primary = [metric for metric in raw_vector_metrics if metric in primary_set]

    if "instructions:u" not in primary:
        primary.insert(0, "instructions:u")

    if configured_secondary in (None, "", "auto"):
        secondary = [metric for metric in raw_vector_metrics if metric not in set(primary)]
    else:
        secondary_set = {TARGET_KEY_ALIASES.get(metric, metric) for metric in configured_secondary}
        secondary = [metric for metric in raw_vector_metrics if metric in secondary_set and metric not in set(primary)]

    if not primary:
        primary = list(raw_vector_metrics)
        secondary = []
    return primary, secondary
