from __future__ import annotations

import shlex
from pathlib import Path

from benchcomposer.application.ports import ProcessExecutor, ProcessRequest, ProcessResult
from benchcomposer.config.models import HdcTargetProfile
from benchcomposer.domain.errors import ErrorContext, TransportError


class CommandHdcTransport:
    def __init__(self, profile: HdcTargetProfile, executor: ProcessExecutor) -> None:
        self.profile = profile
        self._executor = executor

    def _base(self) -> list[str]:
        command = [str(self.profile.hdc_path)]
        if self.profile.hdc_target is not None:
            command.extend(("-t", self.profile.hdc_target))
        return command

    def _call(self, argv: tuple[str, ...], *, check: bool = True) -> ProcessResult:
        try:
            result = self._executor.execute(ProcessRequest(tuple((*self._base(), *argv)), timeout_seconds=self.profile.timeout_seconds))
        except Exception as exc:
            raise TransportError("HDC command failed", context=ErrorContext(stage="transport"), cause=exc) from exc
        if check and result.return_code != 0:
            raise TransportError(
                f"HDC command exited with status {result.return_code}: {result.stderr}",
                context=ErrorContext(stage="transport"),
            )
        return result

    def ensure_dir(self, remote_dir: str) -> None:
        result = self.execute(("mkdir", "-p", remote_dir), cwd="/")
        if result.return_code != 0:
            raise TransportError("remote mkdir failed", context=ErrorContext(stage="transport"))

    def send(self, local_path: Path, remote_path: str) -> None:
        self._call(("file", "send", str(local_path), remote_path))

    def fetch(self, remote_path: str, local_path: Path) -> None:
        local_path.parent.mkdir(parents=True, exist_ok=True)
        self._call(("file", "recv", remote_path, str(local_path)))

    def chmod_executable(self, remote_path: str) -> None:
        result = self.execute(("chmod", "+x", remote_path), cwd="/")
        if result.return_code != 0:
            raise TransportError("remote chmod failed", context=ErrorContext(stage="transport"))

    def execute(self, remote_argv: tuple[str, ...], *, cwd: str) -> ProcessResult:
        remote_command = "cd " + shlex.quote(cwd) + " && " + " ".join(shlex.quote(argument) for argument in remote_argv)
        return self._call(("shell", remote_command), check=False)
