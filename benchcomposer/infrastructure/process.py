from __future__ import annotations

import subprocess
import time

from benchcomposer.application.ports import ProcessRequest, ProcessResult


class SubprocessExecutor:
    def execute(self, request: ProcessRequest) -> ProcessResult:
        started = time.monotonic()
        completed = subprocess.run(
            list(request.argv),
            cwd=request.cwd,
            env=None if request.env is None else dict(request.env),
            timeout=request.timeout_seconds,
            text=True,
            capture_output=True,
            check=False,
            shell=False,
        )
        return ProcessResult(
            return_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            duration_seconds=time.monotonic() - started,
        )

