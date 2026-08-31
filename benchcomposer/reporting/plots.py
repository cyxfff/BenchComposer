from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _save(fig, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


def library_plot(result, path: Path, style: str) -> Path:
    with plt.style.context(style):
        fig, axis = plt.subplots(figsize=(8, 4))
        candidates = result.candidate_library.candidates
        events = [event for event in result.candidate_library.canonical_events if event != "instructions:u"][:12]
        if candidates and events:
            data = []
            for candidate in candidates:
                instructions = candidate.observed_raw_counts.values.get("instructions:u") or 1
                data.append([float(candidate.observed_raw_counts.values.get(event) or 0) / float(instructions) for event in events])
            transposed = [list(column) for column in zip(*data)]
            image = axis.imshow(transposed, aspect="auto")
            fig.colorbar(image, ax=axis)
            axis.set_yticks(range(len(events)), labels=events)
            axis.set_xlabel("Candidate")
        else:
            axis.text(0.5, 0.5, "No candidates", ha="center", va="center")
        axis.set_title("Library Metric Coverage")
        return _save(fig, path)


def fit_plots(result, directory: Path, style: str) -> tuple[Path, ...]:
    solution = result.computation.solutions[0]
    metrics = list(result.computation.target_raw)
    target = [float(result.computation.target_raw[metric]) for metric in metrics]
    denominator = [abs(value) if value else 1.0 for value in target]
    prediction = [
        solution.raw_prediction[metric] / divisor
        for metric, divisor in zip(metrics, denominator)
    ]
    with plt.style.context(style):
        fig, axis = plt.subplots(figsize=(max(8, len(metrics) * 0.45), 4))
        x = list(range(len(metrics)))
        axis.bar(
            [value - 0.2 for value in x],
            [value / divisor for value, divisor in zip(target, denominator)],
            0.4,
            label="Target",
        )
        axis.bar(
            [value + 0.2 for value in x], prediction, 0.4, label="MILP prediction"
        )
        axis.set_xticks(x, metrics, rotation=60, ha="right")
        axis.set_title("Fit Predictions (Normalized)")
        axis.legend()
        first = _save(fig, directory / "fit_predictions.png")
        fig, axis = plt.subplots(figsize=(max(8, len(metrics) * 0.45), 4))
        axis.bar(x, [solution.raw_relative_errors[metric] for metric in metrics])
        axis.set_xticks(x, metrics, rotation=60, ha="right")
        axis.set_title("Fit Relative Error")
        second = _save(fig, directory / "fit_relative_error.png")
    return first, second


def validation_plots(result, directory: Path, style: str) -> tuple[Path, ...]:
    metrics = [item.metric for item in result.comparisons]
    target = [float(item.target) for item in result.comparisons]
    denominator = [abs(value) if value else 1.0 for value in target]
    predicted = [(0.0 if item.predicted is None else item.predicted) / divisor for item, divisor in zip(result.comparisons, denominator)]
    measured = [(0.0 if item.measured is None else item.measured) / divisor for item, divisor in zip(result.comparisons, denominator)]
    with plt.style.context(style):
        x = list(range(len(metrics)))
        fig, axis = plt.subplots(figsize=(max(8, len(metrics) * 0.5), 4))
        axis.bar([value - 0.25 for value in x], [value / divisor for value, divisor in zip(target, denominator)], 0.25, label="Target")
        axis.bar(x, predicted, 0.25, label="Predicted")
        axis.bar([value + 0.25 for value in x], measured, 0.25, label="Measured")
        axis.set_xticks(x, metrics, rotation=60, ha="right")
        axis.set_title("Validation Comparison (Normalized)")
        axis.legend()
        first = _save(fig, directory / "validation_comparison.png")
        fig, axis = plt.subplots(figsize=(max(8, len(metrics) * 0.5), 4))
        values = [0 if item.measured_relative_error is None else item.measured_relative_error for item in result.comparisons]
        axis.bar(x, values)
        axis.set_xticks(x, metrics, rotation=60, ha="right")
        axis.set_title("Validation Relative Error")
        second = _save(fig, directory / "validation_relative_error.png")
    return first, second


def linearity_plots(result, directory: Path, style: str) -> tuple[Path, ...]:
    paths = []
    with plt.style.context(style):
        for case in result.cases:
            comparisons = case.combined_results[0].comparisons
            metrics = [item.metric for item in comparisons if item.expected is not None and item.observed is not None][:20]
            selected = [item for item in comparisons if item.metric in metrics]
            target = [float(item.expected) for item in selected]
            denominator = [abs(value) if value else 1.0 for value in target]
            observed = [float(item.observed) for item in selected]
            x = list(range(len(metrics)))
            fig, axis = plt.subplots(figsize=(max(8, len(metrics) * 0.45), 4))
            axis.bar([value - 0.2 for value in x], [value / divisor for value, divisor in zip(target, denominator)], 0.4, label="Expected")
            axis.bar([value + 0.2 for value in x], [value / divisor for value, divisor in zip(observed, denominator)], 0.4, label="Observed")
            axis.set_xticks(x, metrics, rotation=60, ha="right")
            axis.set_title(f"Linearity {case.combination_id}")
            axis.legend()
            paths.append(_save(fig, directory / f"linearity_{case.combination_id}.png"))
    return tuple(paths)


def analysis_plots(result, directory: Path, style: str) -> tuple[Path, ...]:
    paths = []
    with plt.style.context(style):
        fig, axis = plt.subplots(figsize=(8, 4))
        values = [item.median_per_instruction for item in result.family_summary]
        axis.bar(range(len(values)), values)
        axis.set_title("Family Coverage")
        paths.append(_save(fig, directory / "family_coverage.png"))
        fig, axis = plt.subplots(figsize=(8, 4))
        axis.bar(range(len(result.clusters)), [len(item.candidate_ids) for item in result.clusters])
        axis.set_title("Cluster Sizes")
        paths.append(_save(fig, directory / "cluster_sizes.png"))
        if result.target_residuals:
            fig, axis = plt.subplots(figsize=(8, 4))
            axis.bar(range(len(result.target_residuals)), [item.absolute_residual for item in result.target_residuals])
            axis.set_xticks(range(len(result.target_residuals)), [item.metric for item in result.target_residuals], rotation=60, ha="right")
            axis.set_title("Target Residual")
            paths.append(_save(fig, directory / "target_residual.png"))
    return tuple(paths)
