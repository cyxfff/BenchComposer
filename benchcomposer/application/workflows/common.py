from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path

from benchcomposer.domain.errors import BenchComposerError
from benchcomposer.domain.results import ErrorInfo


def create_workflow_root(parent: Path, business_id: str) -> tuple[str, Path]:
    root = Path(parent).resolve(strict=False)
    root.mkdir(parents=True, exist_ok=True)
    while True:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        workflow_id = f"{business_id}_{timestamp}_{uuid.uuid4().hex[:8]}"
        child = root / workflow_id
        try:
            child.mkdir(parents=False, exist_ok=False)
        except FileExistsError:
            continue
        return workflow_id, child


def error_info(error: BaseException, benchmark_id: str | None = None) -> ErrorInfo:
    stage = "workflow"
    cause_type = None
    if isinstance(error, BenchComposerError):
        stage = error.context.stage
        benchmark_id = error.context.benchmark_id or benchmark_id
        cause_type = None if error.cause is None else type(error.cause).__name__
    return ErrorInfo(type(error).__name__, stage, str(error), benchmark_id, cause_type)

