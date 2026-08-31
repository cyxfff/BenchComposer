from __future__ import annotations


def simple_report(title: str, workflow_id: str, lines: tuple[str, ...]) -> str:
    body = [f"# {title}", "", f"- Workflow ID: `{workflow_id}`"]
    body.extend(("", *lines))
    return "\n".join(body).rstrip() + "\n"


def run_markdown(result) -> str:
    lines = ["## Metrics", "", "| Metric | Value |", "|---|---:|"]
    for metric, value in (*result.raw_counts.values.items(), *result.derived_metrics.values.items()):
        lines.append(f"| {metric} | {'N/A' if value is None else value} |")
    return simple_report("Benchmark Run Report", result.workflow_id, tuple(lines))


def library_markdown(result) -> str:
    success = sum(item.status.value == "success" for item in result.items)
    failed = len(result.items) - success
    return simple_report("Module Library Report", result.workflow_id, (f"- Suite: `{result.suite_id}`", f"- Successful cases: {success}", f"- Failed cases: {failed}", f"- Candidates: {len(result.candidate_library.candidates)}"))


def fit_markdown(result) -> str:
    search = result.computation.search
    minimum_distance = (
        "N/A"
        if search.minimum_pairwise_jaccard_distance is None
        else f"{search.minimum_pairwise_jaccard_distance:.4f}"
    )
    channels = ", ".join(
        f"{name}={count}" for name, count in search.pool_channel_counts.items()
    )
    return simple_report(
        "Fitting Report",
        result.workflow_id,
        (
            f"- Target: `{result.target.target_id}`",
            f"- Algorithm: `{search.algorithm}` / `{search.objective_mode}`",
            f"- Solutions: {len(result.computation.solutions)}",
            f"- Candidates after cleaning: {result.computation.cleaning.output_count}",
            f"- Candidate pool: {search.pool_candidate_count}",
            f"- Pool channels: {channels or 'N/A'}",
            f"- MILP solve attempts: {search.solve_attempts}",
            f"- Minimum pairwise Jaccard distance: {minimum_distance}",
        ),
    )


def validation_markdown(result) -> str:
    return simple_report("Validation Report", result.workflow_id, (f"- Solution rank: {result.solution_rank}", f"- Metrics: {len(result.comparisons)}"))


def linearity_markdown(result) -> str:
    return simple_report("Linearity Report", result.workflow_id, (f"- Combination cases: {len(result.cases)}",))


def analysis_markdown(result) -> str:
    return simple_report("Library Analysis Report", result.workflow_id, (f"- Clusters: {len(result.clusters)}", f"- Coverage dimensions: {len(result.dimension_coverage)}", f"- Target residuals: {len(result.target_residuals)}"))
