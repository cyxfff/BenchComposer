#!/usr/bin/env python3

import argparse
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fit.core.candidate_cleaning import clean_candidates
from fit.core.candidate_pool import display_source_ref, ensure_target, format_metric_value, load_candidates
from fit.core.target import build_target_raw_counts, metric_target_mpki, resolve_metric_partition
from generator.config.fit import FIT_CONFIG
from fit.solvers.evaluation import render_table
from fit.solvers.nnls import weighted_nnls


EPS = 1e-12


def parse_args():
    parser = argparse.ArgumentParser(description="Analyze module shape clusters and target coverage.")
    parser.add_argument("--out-dir", default="experiments/module_space_analysis/output")
    parser.add_argument("--cluster-threshold", type=float, default=0.985)
    parser.add_argument("--top-clusters", type=int, default=80)
    parser.add_argument("--max-nnls-iter", type=int, default=80000)
    parser.add_argument("--disable-cleaning", action="store_true")
    parser.add_argument("--pareto-checks", type=int, default=20000)
    parser.add_argument("--include-small-metrics", action="store_true")
    return parser.parse_args()


def metric_mpki(candidate, metric):
    instructions = max(float(candidate.unit_counts.get("instructions:u", 0.0)), 1.0)
    if metric == "instructions:u":
        return 1000.0
    return float(candidate.unit_counts.get(metric, 0.0)) / instructions * 1000.0


def target_mpki(target_raw, metric):
    if metric == "instructions:u":
        return 1000.0
    return metric_target_mpki(metric, target_raw)


def build_analysis_metrics(raw_vector_metrics, target_raw, include_small):
    if include_small:
        return list(raw_vector_metrics)
    metrics = []
    for metric in raw_vector_metrics:
        if metric == "instructions:u" or target_mpki(target_raw, metric) >= 0.5:
            metrics.append(metric)
    return metrics


def candidate_mpki_vector(candidate, metrics):
    return np.array([metric_mpki(candidate, metric) for metric in metrics], dtype=float)


def shape_vector(mpki_values, target_values):
    # Log-ratio keeps huge hit/access counts from drowning out smaller miss
    # dimensions while preserving "which dimensions are present" information.
    scaled = mpki_values / np.maximum(target_values, 0.05)
    transformed = np.log1p(np.maximum(scaled, 0.0))
    norm = float(np.linalg.norm(transformed))
    if norm <= EPS:
        return transformed
    return transformed / norm


def single_shape_distance(shape, target_shape):
    return float(np.linalg.norm(shape - target_shape))


def cluster_candidates(candidates, metrics, target_raw, threshold):
    target_values = np.array([target_mpki(target_raw, metric) for metric in metrics], dtype=float)
    target_shape = shape_vector(target_values, target_values)

    entries = []
    for index, candidate in enumerate(candidates):
        mpki_values = candidate_mpki_vector(candidate, metrics)
        shape = shape_vector(mpki_values, target_values)
        distance = single_shape_distance(shape, target_shape)
        entries.append(
            {
                "index": index,
                "candidate": candidate,
                "mpki": mpki_values,
                "shape": shape,
                "distance": distance,
            }
        )

    entries.sort(key=lambda item: (item["distance"], item["candidate"].module, item["candidate"].case))
    clusters = []
    for entry in entries:
        best_cluster = None
        best_similarity = -1.0
        for cluster in clusters:
            similarity = float(entry["shape"] @ cluster["centroid_shape"])
            if similarity > best_similarity:
                best_similarity = similarity
                best_cluster = cluster
        if best_cluster is not None and best_similarity >= threshold:
            best_cluster["members"].append(entry)
            stacked = np.vstack([member["shape"] for member in best_cluster["members"]])
            centroid = np.mean(stacked, axis=0)
            norm = float(np.linalg.norm(centroid))
            best_cluster["centroid_shape"] = centroid / norm if norm > EPS else centroid
            best_cluster["centroid_mpki"] = np.mean(
                np.vstack([member["mpki"] for member in best_cluster["members"]]),
                axis=0,
            )
            continue

        clusters.append(
            {
                "id": len(clusters) + 1,
                "representative": entry,
                "members": [entry],
                "centroid_shape": entry["shape"].copy(),
                "centroid_mpki": entry["mpki"].copy(),
            }
        )
    return clusters, target_values


def signal_summary(metrics, centroid_mpki, target_values, limit=5):
    scores = []
    for metric, value, target_value in zip(metrics, centroid_mpki, target_values):
        if metric == "instructions:u":
            continue
        ratio_to_target = float(value) / max(float(target_value), 0.05)
        if value <= EPS and ratio_to_target <= EPS:
            continue
        scores.append((metric, float(value), ratio_to_target))
    scores.sort(key=lambda item: (item[2], item[1]), reverse=True)
    return scores[:limit]


def module_mix(members, limit=4):
    counts = Counter(member["candidate"].module for member in members)
    return ", ".join(f"{module}:{count}" for module, count in counts.most_common(limit))


def fit_cluster_representatives(clusters, metrics, target_raw, max_iter):
    reps = [cluster["representative"]["candidate"] for cluster in clusters]
    target = np.array([float(target_raw[metric]) for metric in metrics], dtype=float)
    denom = np.maximum(np.abs(target), 1.0)
    columns = []
    for candidate in reps:
        columns.append(np.array([float(candidate.unit_counts.get(metric, 0.0)) for metric in metrics], dtype=float) / denom)
    matrix = np.column_stack(columns) if columns else np.zeros((len(metrics), 0), dtype=float)
    y = target / denom
    coeffs = weighted_nnls(matrix, y, max_iter=max_iter) if matrix.size else np.zeros(0, dtype=float)
    pred = matrix @ coeffs * denom if matrix.size else np.zeros(len(metrics), dtype=float)
    return reps, coeffs, pred


def write_clusters_csv(path, clusters, metrics, target_values):
    path.parent.mkdir(parents=True, exist_ok=True)
    headers = [
        "cluster_id",
        "size",
        "modules",
        "representative_module",
        "representative_case",
        "representative_source",
        "distance_to_target_shape",
        "main_signals",
    ]
    headers.extend(f"mpki::{metric}" for metric in metrics)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        for cluster in clusters:
            rep = cluster["representative"]["candidate"]
            signals = signal_summary(metrics, cluster["centroid_mpki"], target_values)
            row = {
                "cluster_id": cluster["id"],
                "size": len(cluster["members"]),
                "modules": module_mix(cluster["members"], limit=8),
                "representative_module": rep.module,
                "representative_case": rep.case,
                "representative_source": display_source_ref(rep),
                "distance_to_target_shape": f"{cluster['representative']['distance']:.6f}",
                "main_signals": "; ".join(f"{metric}={value:.3f}MPKI/{ratio:.2f}xT" for metric, value, ratio in signals),
            }
            for metric, value in zip(metrics, cluster["centroid_mpki"]):
                row[f"mpki::{metric}"] = f"{float(value):.9f}"
            writer.writerow(row)


def write_residual_csv(path, metrics, target_raw, pred):
    headers = ["metric", "target", "pred", "delta", "rel_error", "target_mpki", "pred_mpki"]
    instructions_target = max(float(target_raw.get("instructions:u", 0.0)), 1.0)
    pred_instructions = max(float(pred[metrics.index("instructions:u")]) if "instructions:u" in metrics else 0.0, 1.0)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        for metric, value in zip(metrics, pred):
            target_value = float(target_raw[metric])
            delta = float(value) - target_value
            rel = delta / max(abs(target_value), 1.0)
            if metric == "instructions:u":
                t_mpki = 1000.0
                p_mpki = 1000.0
            else:
                t_mpki = target_value / instructions_target * 1000.0
                p_mpki = float(value) / pred_instructions * 1000.0
            writer.writerow(
                {
                    "metric": metric,
                    "target": f"{target_value:.9f}",
                    "pred": f"{float(value):.9f}",
                    "delta": f"{delta:.9f}",
                    "rel_error": f"{rel:.9f}",
                    "target_mpki": f"{t_mpki:.9f}",
                    "pred_mpki": f"{p_mpki:.9f}",
                }
            )


def write_family_summary_csv(path, cleaned_candidates, clusters, metrics, target_values):
    headers = [
        "module",
        "candidate_count",
        "cluster_count",
        "main_signals",
        "representative_clusters",
    ]
    by_module = {}
    for candidate in cleaned_candidates:
        by_module.setdefault(candidate.module, []).append(candidate)

    cluster_modules = {}
    for cluster in clusters:
        modules = {member["candidate"].module for member in cluster["members"]}
        for module in modules:
            cluster_modules.setdefault(module, []).append(cluster)

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        for module, candidates in sorted(by_module.items()):
            values = np.vstack([candidate_mpki_vector(candidate, metrics) for candidate in candidates])
            median_mpki = np.median(values, axis=0)
            signals = signal_summary(metrics, median_mpki, target_values, limit=6)
            module_clusters = sorted(cluster_modules.get(module, []), key=lambda cluster: cluster["representative"]["distance"])
            writer.writerow(
                {
                    "module": module,
                    "candidate_count": len(candidates),
                    "cluster_count": len(module_clusters),
                    "main_signals": "; ".join(f"{metric}={value:.3f}MPKI/{ratio:.2f}xT" for metric, value, ratio in signals),
                    "representative_clusters": "; ".join(
                        f"C{cluster['id']}:{cluster['representative']['candidate'].case}" for cluster in module_clusters[:6]
                    ),
                }
            )


def metric_coverage_rows(clusters, metrics, target_values, top_per_metric=3):
    rows = []
    for metric_index, metric in enumerate(metrics):
        if metric == "instructions:u":
            continue
        candidates = []
        target_value = float(target_values[metric_index])
        for cluster in clusters:
            value = float(cluster["centroid_mpki"][metric_index])
            ratio = value / max(target_value, 0.05)
            signals = signal_summary(metrics, cluster["centroid_mpki"], target_values, limit=5)
            side_effects = [
                f"{sig_metric} {sig_value:.2f}MPKI ({sig_ratio:.1f}xT)"
                for sig_metric, sig_value, sig_ratio in signals
                if sig_metric != metric
            ][:3]
            candidates.append((ratio, value, cluster, side_effects))
        candidates.sort(key=lambda item: item[0], reverse=True)
        for rank, (ratio, value, cluster, side_effects) in enumerate(candidates[:top_per_metric], start=1):
            rep = cluster["representative"]["candidate"]
            rows.append(
                [
                    metric,
                    rank,
                    cluster["id"],
                    len(cluster["members"]),
                    module_mix(cluster["members"]),
                    f"{target_value:.3f}",
                    f"{value:.3f}",
                    f"{ratio:.2f}x",
                    f"{rep.module}:{rep.case}",
                    "; ".join(side_effects),
                ]
            )
    return rows


def write_dimension_coverage_csv(path, clusters, metrics, target_values):
    headers = [
        "metric",
        "rank",
        "cluster_id",
        "cluster_size",
        "modules",
        "target_mpki",
        "cluster_mpki",
        "ratio_to_target",
        "representative",
        "side_effects",
    ]
    rows = metric_coverage_rows(clusters, metrics, target_values, top_per_metric=5)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)


def markdown_table_rows_for_clusters(clusters, metrics, target_values, limit):
    rows = []
    for cluster in clusters[:limit]:
        rep = cluster["representative"]["candidate"]
        signals = signal_summary(metrics, cluster["centroid_mpki"], target_values)
        rows.append(
            [
                cluster["id"],
                len(cluster["members"]),
                module_mix(cluster["members"]),
                f"{rep.module}:{rep.case}",
                f"{cluster['representative']['distance']:.3f}",
                "; ".join(f"{metric} {value:.2f}MPKI ({ratio:.1f}xT)" for metric, value, ratio in signals[:4]),
            ]
        )
    return rows


def residual_rows(metrics, target_raw, pred):
    rows = []
    for metric, value in zip(metrics, pred):
        target_value = float(target_raw[metric])
        delta = float(value) - target_value
        rel = delta / max(abs(target_value), 1.0)
        rows.append(
            [
                metric,
                format_metric_value(metric, target_value),
                format_metric_value(metric, float(value)),
                format_metric_value(metric, delta),
                f"{rel * 100.0:+.2f}%",
            ]
        )
    rows.sort(key=lambda row: abs(float(row[4].replace("%", ""))), reverse=True)
    return rows


def write_report(path, config, candidates, cleaned_candidates, cleaning_stats, clusters, metrics, target_values, reps, coeffs, pred, target_raw, args):
    active = [(cluster, rep, coeff) for cluster, rep, coeff in zip(clusters, reps, coeffs) if coeff > 1e-6]
    active.sort(key=lambda item: float(item[2]), reverse=True)
    residual = []
    for metric, value in zip(metrics, pred):
        target_value = float(target_raw[metric])
        rel = (float(value) - target_value) / max(abs(target_value), 1.0)
        residual.append((metric, rel, float(value), target_value))
    under = sorted([item for item in residual if item[1] < 0.0], key=lambda item: item[1])[:8]
    over = sorted([item for item in residual if item[1] > 0.0], key=lambda item: item[1], reverse=True)[:8]

    lines = [
        "# Module Space Analysis",
        "",
        "## Summary",
        "",
        f"- candidate_csv: `{config['candidate_csv']}`",
        f"- raw candidates: {len(candidates)}",
        f"- cleaned candidates: {len(cleaned_candidates)}",
        f"- dominated_removed: {cleaning_stats.dominated_removed}",
        f"- clustered_removed_by_cleaning: {cleaning_stats.clustered_removed}",
        f"- shape_cluster_threshold: {args.cluster_threshold}",
        f"- shape_clusters: {len(clusters)}",
        f"- analysis_metrics: {', '.join(metrics)}",
        "",
        "这份报告只描述候选库的形状空间，不等价于真机线性验证。cluster 代表的是 MPKI shape 相似；模块是否能入库仍然要看单模块 count 线性和组合线性。",
        "",
        "## Target Shape",
        "",
        render_table(
            ["metric", "target_raw", "target_mpki"],
            [[metric, format_metric_value(metric, target_raw[metric]), f"{target_mpki(target_raw, metric):.6f}"] for metric in metrics],
            indent="",
        ),
        "",
        "## Cluster Overview",
        "",
        render_table(
            ["cluster", "size", "modules", "representative", "dist", "main_signals"],
            markdown_table_rows_for_clusters(clusters, metrics, target_values, args.top_clusters),
            indent="",
        ),
        "",
        "## Metric Coverage Map",
        "",
        "每个指标列出当前最强的 3 个 cluster。`side_effects` 用来判断这个维度是否能被相对纯净地补充，还是总会带来别的过量信号。",
        "",
        render_table(
            [
                "metric",
                "rank",
                "cluster",
                "size",
                "modules",
                "target_mpki",
                "cluster_mpki",
                "ratio",
                "representative",
                "side_effects",
            ],
            metric_coverage_rows(clusters, metrics, target_values, top_per_metric=3),
            indent="",
        ),
        "",
        "## Representative NNLS Coverage",
        "",
        "使用每个 cluster 的代表 case 做一次非负最小二乘，只看现有簇空间能覆盖 target 到什么程度。这个结果用于诊断缺失维度，不是最终 fit plan。",
        "",
    ]
    active_rows = []
    for cluster, rep, coeff in active[:40]:
        signals = signal_summary(metrics, cluster["centroid_mpki"], target_values)
        active_rows.append(
            [
                cluster["id"],
                rep.module,
                rep.case,
                f"{float(coeff):.3f}",
                "; ".join(f"{metric} {value:.2f}MPKI" for metric, value, _ratio in signals[:3]),
            ]
        )
    lines.append(render_table(["cluster", "module", "case", "coeff", "signals"], active_rows, indent=""))
    lines.extend(
        [
            "",
            "## Residual",
            "",
            render_table(["metric", "target", "cluster_pred", "delta", "rel_error"], residual_rows(metrics, target_raw, pred), indent=""),
            "",
            "## Missing / Oversupplied Dimensions",
            "",
            "Under-covered dimensions:",
            "",
            render_table(
                ["metric", "rel_error", "target", "pred"],
                [[metric, f"{rel * 100.0:+.2f}%", format_metric_value(metric, target), format_metric_value(metric, pred_value)] for metric, rel, pred_value, target in under],
                indent="",
            ),
            "",
            "Over-covered dimensions:",
            "",
            render_table(
                ["metric", "rel_error", "target", "pred"],
                [[metric, f"{rel * 100.0:+.2f}%", format_metric_value(metric, target), format_metric_value(metric, pred_value)] for metric, rel, pred_value, target in over],
                indent="",
            ),
            "",
            "## How To Use This",
            "",
            "- 如果某个 target 维度长期 under-covered，优先找是否已有 cluster 主信号覆盖它；没有则说明缺新模块维度。",
            "- 如果某个维度能覆盖但总伴随另一个维度 oversupplied，说明需要更纯的模块 shape，例如高 `br_retired` 但低 `br_mis_pred`。",
            "- 如果 cluster 代表来自未验证模块，只能说明形状有参考价值，不能直接入库。",
            "",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    args = parse_args()
    config = dict(FIT_CONFIG)
    cleaning = dict(config.get("candidate_cleaning", {}) or {})
    if args.disable_cleaning:
        cleaning["enabled"] = False
    cleaning["pareto_max_checks_per_module"] = int(args.pareto_checks)
    config["candidate_cleaning"] = cleaning

    target = ensure_target(config)
    target_raw = build_target_raw_counts(target, float(config["fit_total_instructions"]), config=config)
    raw_vector_metrics = list(target_raw.keys())
    primary_metrics, secondary_metrics = resolve_metric_partition(raw_vector_metrics, target_raw, config=config)
    analysis_metrics = build_analysis_metrics(raw_vector_metrics, target_raw, args.include_small_metrics)

    candidates = load_candidates(config)
    cleaned_candidates, _original_indices, cleaning_stats = clean_candidates(
        candidates,
        raw_vector_metrics,
        target_raw,
        primary_metrics,
        secondary_metrics,
        config=config,
    )
    clusters, target_values = cluster_candidates(cleaned_candidates, analysis_metrics, target_raw, args.cluster_threshold)
    reps, coeffs, pred = fit_cluster_representatives(clusters, analysis_metrics, target_raw, args.max_nnls_iter)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_clusters_csv(out_dir / "clusters.csv", clusters, analysis_metrics, target_values)
    write_residual_csv(out_dir / "cluster_residual.csv", analysis_metrics, target_raw, pred)
    write_family_summary_csv(out_dir / "module_family_summary.csv", cleaned_candidates, clusters, analysis_metrics, target_values)
    write_dimension_coverage_csv(out_dir / "dimension_coverage.csv", clusters, analysis_metrics, target_values)
    payload = {
        "candidate_csv": str(config["candidate_csv"]),
        "raw_candidate_count": len(candidates),
        "cleaned_candidate_count": len(cleaned_candidates),
        "cluster_count": len(clusters),
        "analysis_metrics": analysis_metrics,
        "cleaning": {
            "dominated_removed": cleaning_stats.dominated_removed,
            "clustered_removed": cleaning_stats.clustered_removed,
            "by_module_before": cleaning_stats.by_module_before,
            "by_module_after": cleaning_stats.by_module_after,
        },
    }
    (out_dir / "summary.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    write_report(
        out_dir / "module_space_report.md",
        config,
        candidates,
        cleaned_candidates,
        cleaning_stats,
        clusters,
        analysis_metrics,
        target_values,
        reps,
        coeffs,
        pred,
        target_raw,
        args,
    )
    print(f"module space report written to {out_dir / 'module_space_report.md'}")
    print(f"clusters written to {out_dir / 'clusters.csv'}")
    print(f"residual written to {out_dir / 'cluster_residual.csv'}")


if __name__ == "__main__":
    main()
