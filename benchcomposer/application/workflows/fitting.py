from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

from benchcomposer.application.ports import ReportWriter
from benchcomposer.application.workflows.common import create_workflow_root
from benchcomposer.domain.results import CandidateLibrary
from benchcomposer.fitting.config import FitConfig
from benchcomposer.fitting.models import FitResult
from benchcomposer.fitting.solver import solve_fit
from benchcomposer.fitting.target import FitTarget


@dataclass(frozen=True, slots=True)
class FitRequest:
    library: CandidateLibrary
    target: FitTarget
    config: FitConfig
    output_dir: Path


class FittingWorkflow:
    def __init__(self, reports: ReportWriter) -> None:
        self._reports = reports

    def run(self, request: FitRequest) -> FitResult:
        workflow_id, root = create_workflow_root(request.output_dir, request.target.target_id)
        result = FitResult(2, workflow_id, request.target, request.config, solve_fit(request.library, request.target, request.config), None)
        reports = self._reports.render_fit(result, root / "results")
        return replace(result, reports=reports)
