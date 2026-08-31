from __future__ import annotations

import json
import time
import uuid
from pathlib import Path, PurePosixPath

from benchcomposer.application.ports import HdcTransport
from benchcomposer.config.models import HdcTargetProfile, MetricProfile, TargetProfile
from benchcomposer.domain.artifacts import BinaryArtifact, RawRunArtifact
from benchcomposer.domain.errors import ErrorContext, RunError
from benchcomposer.domain.requests import RunOptions
from benchcomposer.infrastructure.runners.target_script import render_target_run_script


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


class HdcPerfRunner:
    def __init__(self, transport: HdcTransport, profile_id: str) -> None:
        self._transport = transport
        self._profile_id = profile_id

    def run(
        self,
        binary: BinaryArtifact,
        target: TargetProfile,
        metrics: MetricProfile,
        options: RunOptions,
        output_dir: Path,
    ) -> RawRunArtifact:
        if not isinstance(target, HdcTargetProfile) or target.profile_id != self._profile_id:
            raise RunError("HdcPerfRunner target does not match its transport", context=ErrorContext(stage="run", benchmark_id=binary.benchmark_id))
        if options.iterations is None or options.warmup_iterations is None:
            raise RunError("runner requires resolved iterations and warmup", context=ErrorContext(stage="run", benchmark_id=binary.benchmark_id))
        run_id = str(uuid.uuid4())
        run_dir = Path(output_dir).resolve(strict=False) / run_id
        run_dir.mkdir(parents=True, exist_ok=False)
        script_path = run_dir / "run_case.sh"
        manifest_path = run_dir / "manifest.tsv"
        groups_path = run_dir / "event_groups.tsv"
        _write(script_path, render_target_run_script(target))
        _write(
            groups_path,
            "group\tcomma_events\tjson_events\n"
            + "\n".join(
                f"{index}\t{','.join(group)}\t{json.dumps(list(group), separators=(',', ':'))}"
                for index, group in enumerate(metrics.event_groups, start=1)
            )
            + "\n",
        )
        timeout = options.timeout_seconds if options.timeout_seconds is not None else target.timeout_seconds
        _write(
            manifest_path,
            "artifact_key\tcase_id\tbinary\tlog\tchecksum_file\titerations\twarmup\trounds\tcpu_core\ttimeout_seconds\n"
            f"single\tsingle\tprogram\tcombined.log\tcombined.sha256\t{options.iterations}\t{options.warmup_iterations}\t{options.rounds}\t{options.cpu_core}\t{timeout}\n",
        )
        remote_dir = str(PurePosixPath(target.remote_workdir) / run_id)
        started = time.monotonic()
        try:
            self._transport.ensure_dir(remote_dir)
            for local, name in ((binary.binary_path, "program"), (script_path, "run_case.sh"), (manifest_path, "manifest.tsv"), (groups_path, "event_groups.tsv")):
                self._transport.send(local, str(PurePosixPath(remote_dir) / name))
            self._transport.chmod_executable(str(PurePosixPath(remote_dir) / "program"))
            self._transport.chmod_executable(str(PurePosixPath(remote_dir) / "run_case.sh"))
            result = self._transport.execute(("./run_case.sh", "manifest.tsv", "event_groups.tsv"), cwd=remote_dir)
            log_path = run_dir / "combined.log"
            self._transport.fetch(str(PurePosixPath(remote_dir) / "combined.log"), log_path)
        except Exception as exc:
            raise RunError("HDC benchmark run failed", context=ErrorContext(stage="run", benchmark_id=binary.benchmark_id), cause=exc) from exc
        if result.return_code != 0 or not log_path.is_file() or '"type":"completed"' not in log_path.read_text(encoding="utf-8"):
            raise RunError("HDC run returned incomplete/nonzero result", context=ErrorContext(stage="run", benchmark_id=binary.benchmark_id, artifact_path=log_path))
        duration = time.monotonic() - started
        _write(run_dir / "run.json", json.dumps({"schema_version": 1, "run_id": run_id, "benchmark_id": binary.benchmark_id, "exit_code": 0, "duration_seconds": duration}, indent=2, sort_keys=True) + "\n")
        return RawRunArtifact(run_id, binary.benchmark_id, run_dir, log_path, 0, duration)


class DispatchingHdcPerfRunner:
    def __init__(self, runners: dict[str, HdcPerfRunner]) -> None:
        self._runners = dict(runners)

    def run(self, binary, target, metrics, options, output_dir):
        runner = self._runners.get(target.profile_id)
        if runner is None:
            raise RunError(
                f"no HDC transport configured for target {target.profile_id!r}",
                context=ErrorContext(stage="run", benchmark_id=binary.benchmark_id),
            )
        return runner.run(binary, target, metrics, options, output_dir)
