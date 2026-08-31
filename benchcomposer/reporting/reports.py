from __future__ import annotations

import uuid
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable

from benchcomposer.application.ports import CsvTableStore, JsonDocumentStore
from benchcomposer.domain.results import ReportArtifacts, ReportFailure
from benchcomposer.domain.serialization import encode_candidate_library
from benchcomposer.fitting.serialization import encode_fit_result
from benchcomposer.reporting.markdown import (
    analysis_markdown,
    fit_markdown,
    library_markdown,
    linearity_markdown,
    run_markdown,
    validation_markdown,
)
from benchcomposer.reporting.plots import (
    analysis_plots,
    fit_plots,
    library_plot,
    linearity_plots,
    validation_plots,
)
from benchcomposer.reporting.tables import (
    analysis_tables,
    fit_tables,
    library_rows,
    linearity_rows,
    run_rows,
    validation_rows,
)


def _markdown(path: Path, value: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    temporary.write_text(value, encoding="utf-8")
    temporary.replace(path)
    return path


class ReportService:
    def __init__(
        self,
        matplotlib_style: str,
        json_store: JsonDocumentStore,
        csv_store: CsvTableStore,
    ) -> None:
        self._style = matplotlib_style
        self._json = json_store
        self._csv = csv_store

    def _render(
        self,
        result,
        output_dir: Path,
        *,
        encode: Callable[[Any], object] | None,
        auxiliary: tuple[tuple[str, object], ...],
        csv_specs: tuple[tuple[str, tuple[str, ...], tuple[dict, ...]], ...],
        markdown_value: str,
        plotter: Callable[[Path], tuple[Path, ...]],
    ) -> ReportArtifacts:
        root = Path(output_dir).resolve(strict=False)
        root.mkdir(parents=True, exist_ok=True)
        json_path = root / "result.json"

        def payload(value):
            return value if encode is None else encode(value)

        self._json.write(payload(replace(result, reports=None)), json_path)
        auxiliary_paths = []
        for name, value in auxiliary:
            auxiliary_paths.append(self._json.write(value, root / name))
        failures: list[ReportFailure] = []
        csv_paths = []
        for name, headers, rows in csv_specs:
            try:
                csv_paths.append(self._csv.write_rows(headers, rows, root / name))
            except Exception as exc:
                failures.append(ReportFailure(f"csv:{name}", str(exc)))
        markdown_path = None
        try:
            markdown_path = _markdown(root / "report.md", markdown_value)
        except Exception as exc:
            failures.append(ReportFailure("markdown", str(exc)))
        png_paths: tuple[Path, ...] = ()
        try:
            png_paths = plotter(root / "plots")
        except Exception as exc:
            failures.append(ReportFailure("png", str(exc)))
        artifacts = ReportArtifacts(
            json_path=json_path,
            auxiliary_json_paths=tuple(auxiliary_paths),
            csv_paths=tuple(csv_paths),
            markdown_path=markdown_path,
            png_paths=tuple(png_paths),
            failures=tuple(failures),
        )
        self._json.write(payload(replace(result, reports=artifacts)), json_path)
        return artifacts

    def render_run(self, result, output_dir: Path) -> ReportArtifacts:
        headers, rows = run_rows(result)
        return self._render(
            result,
            output_dir,
            encode=None,
            auxiliary=(),
            csv_specs=(("metrics.csv", headers, rows),),
            markdown_value=run_markdown(result),
            plotter=lambda directory: (),
        )

    def render_library(self, result, output_dir: Path) -> ReportArtifacts:
        headers, rows = library_rows(result)
        return self._render(
            result,
            output_dir,
            encode=None,
            auxiliary=(("candidate_library.json", encode_candidate_library(result.candidate_library)),),
            csv_specs=(("candidates.csv", headers, rows),),
            markdown_value=library_markdown(result),
            plotter=lambda directory: (library_plot(result, directory / "library_metric_coverage.png", self._style),),
        )

    def render_fit(self, result, output_dir: Path) -> ReportArtifacts:
        solutions, metrics, contributions = fit_tables(result)
        return self._render(
            result,
            output_dir,
            encode=encode_fit_result,
            auxiliary=(),
            csv_specs=(
                ("fit_solutions.csv", *solutions),
                ("fit_metrics.csv", *metrics),
                ("fit_contributions.csv", *contributions),
            ),
            markdown_value=fit_markdown(result),
            plotter=lambda directory: fit_plots(result, directory, self._style),
        )

    def render_validation(self, result, output_dir: Path) -> ReportArtifacts:
        headers, rows = validation_rows(result)
        return self._render(
            result,
            output_dir,
            encode=None,
            auxiliary=(),
            csv_specs=(("validation_metrics.csv", headers, rows),),
            markdown_value=validation_markdown(result),
            plotter=lambda directory: validation_plots(result, directory, self._style),
        )

    def render_linearity(self, result, output_dir: Path) -> ReportArtifacts:
        headers, rows = linearity_rows(result)
        return self._render(
            result,
            output_dir,
            encode=None,
            auxiliary=(),
            csv_specs=(("linearity_metrics.csv", headers, rows),),
            markdown_value=linearity_markdown(result),
            plotter=lambda directory: linearity_plots(result, directory, self._style),
        )

    def render_analysis(self, result, output_dir: Path) -> ReportArtifacts:
        clusters, family, coverage, residual = analysis_tables(result)
        csv_specs = [
            ("clusters.csv", *clusters),
            ("family_summary.csv", *family),
            ("dimension_coverage.csv", *coverage),
        ]
        if result.target_residuals:
            csv_specs.append(("target_residual.csv", *residual))
        return self._render(
            result,
            output_dir,
            encode=None,
            auxiliary=(),
            csv_specs=tuple(csv_specs),
            markdown_value=analysis_markdown(result),
            plotter=lambda directory: analysis_plots(result, directory, self._style),
        )
