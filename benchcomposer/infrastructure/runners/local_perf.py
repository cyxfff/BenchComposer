from __future__ import annotations

import json
import os
import platform
import queue
import signal
import subprocess
import threading
import time
import uuid
from pathlib import Path

from benchcomposer.config.models import LocalTargetProfile, MetricProfile, TargetProfile
from benchcomposer.domain.artifacts import BinaryArtifact, RawRunArtifact
from benchcomposer.domain.errors import ErrorContext, RunError
from benchcomposer.domain.requests import RunOptions


class _CapturedProcess:
    def __init__(self, argv: list[str], *, cwd: Path) -> None:
        self.process = subprocess.Popen(
            argv,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            shell=False,
        )
        self.queue: queue.Queue[tuple[str, str]] = queue.Queue()
        self.stdout: list[str] = []
        self.stderr: list[str] = []
        self._threads = (
            threading.Thread(target=self._reader, args=("stdout", self.process.stdout), daemon=True),
            threading.Thread(target=self._reader, args=("stderr", self.process.stderr), daemon=True),
        )
        for thread in self._threads:
            thread.start()

    def _reader(self, stream: str, handle) -> None:
        assert handle is not None
        for line in iter(handle.readline, ""):
            self.queue.put((stream, line))
        handle.close()

    def drain(self) -> list[tuple[str, str]]:
        values = []
        while True:
            try:
                stream, line = self.queue.get_nowait()
            except queue.Empty:
                break
            getattr(self, stream).append(line)
            values.append((stream, line))
        return values

    def finish(self) -> None:
        for thread in self._threads:
            thread.join(timeout=2.0)
        self.drain()


def _run_error(message: str, binary: BinaryArtifact) -> RunError:
    return RunError(
        message,
        context=ErrorContext(stage="run", benchmark_id=binary.benchmark_id, artifact_path=binary.binary_path),
    )


def _json_line(kind: str, **fields) -> str:
    return "BCPERF " + json.dumps(
        {"schema_version": 1, "type": kind, **fields},
        ensure_ascii=True,
        separators=(",", ":"),
    )


def _protocol_record(line: str, binary: BinaryArtifact) -> dict[str, object] | None:
    if not line.startswith("BCLOG "):
        return None
    try:
        value = json.loads(line[len("BCLOG ") :])
    except json.JSONDecodeError as exc:
        raise _run_error("benchmark emitted malformed BCLOG before ready", binary) from exc
    if (
        not isinstance(value, dict)
        or value.get("schema_version") != 1
        or not isinstance(value.get("type"), str)
        or value.get("benchmark_id") != binary.benchmark_id
        or any(isinstance(item, (dict, list)) for item in value.values())
    ):
        raise _run_error("benchmark emitted invalid BCLOG before ready", binary)
    return value


def _terminate(process: _CapturedProcess) -> None:
    if process.process.poll() is None:
        process.process.terminate()
        try:
            process.process.wait(timeout=2.0)
        except subprocess.TimeoutExpired:
            process.process.kill()
            process.process.wait()
    process.finish()


class LocalPerfRunner:
    def run(
        self,
        binary: BinaryArtifact,
        target: TargetProfile,
        metrics: MetricProfile,
        options: RunOptions,
        output_dir: Path,
    ) -> RawRunArtifact:
        if not isinstance(target, LocalTargetProfile):
            raise _run_error("LocalPerfRunner requires a local target", binary)
        if platform.system() != "Linux":
            raise _run_error("LocalPerfRunner is supported only on Linux", binary)
        run_id = str(uuid.uuid4())
        run_dir = Path(output_dir).resolve(strict=False) / run_id
        run_dir.mkdir(parents=True, exist_ok=False)
        target.workdir.mkdir(parents=True, exist_ok=True)
        iterations = options.iterations
        if iterations is None:
            raise _run_error("runner requires resolved iterations from ExecutionService", binary)
        if options.warmup_iterations is None:
            raise _run_error("runner requires resolved warmup iterations from ExecutionService", binary)
        warmup = options.warmup_iterations
        timeout = options.timeout_seconds if options.timeout_seconds is not None else target.timeout_seconds
        started = time.monotonic()
        combined: list[str] = []
        for round_index in range(1, options.rounds + 1):
            for group_index, events in enumerate(metrics.event_groups, start=1):
                group_dir = run_dir / f"round_{round_index:02d}" / f"group_{group_index:02d}"
                group_dir.mkdir(parents=True, exist_ok=False)
                benchmark = _CapturedProcess(
                    [
                        target.taskset_command,
                        "-c",
                        str(options.cpu_core),
                        str(binary.binary_path),
                        str(iterations),
                        str(warmup),
                    ],
                    cwd=target.workdir,
                )
                deadline = time.monotonic() + timeout
                ready = False
                while time.monotonic() < deadline:
                    try:
                        for stream, line in benchmark.drain():
                            if stream != "stderr":
                                continue
                            record = _protocol_record(line, binary)
                            if record is not None and record["type"] == "error":
                                raise _run_error("benchmark emitted an error before ready", binary)
                            if record is not None and record["type"] == "ready":
                                ready = True
                    except RunError:
                        _terminate(benchmark)
                        raise
                    if ready:
                        break
                    if benchmark.process.poll() is not None:
                        benchmark.finish()
                        raise _run_error("benchmark exited before ready", binary)
                    time.sleep(0.01)
                if not ready:
                    _terminate(benchmark)
                    raise _run_error("benchmark timed out before ready", binary)
                collector = _CapturedProcess(
                    [target.perf_command, "stat", "-e", ",".join(events), "-p", str(benchmark.process.pid)],
                    cwd=target.workdir,
                )
                grace_deadline = time.monotonic() + target.collector_start_grace_seconds
                while time.monotonic() < grace_deadline:
                    collector.drain()
                    if collector.process.poll() is not None:
                        collector.finish()
                        benchmark.process.terminate()
                        benchmark.finish()
                        raise _run_error("collector exited during startup grace", binary)
                    time.sleep(0.01)
                os.kill(benchmark.process.pid, signal.SIGUSR1)
                remaining = max(0.01, deadline - time.monotonic())
                try:
                    benchmark.process.wait(timeout=remaining)
                except subprocess.TimeoutExpired:
                    benchmark.process.terminate()
                    try:
                        benchmark.process.wait(timeout=2.0)
                    except subprocess.TimeoutExpired:
                        benchmark.process.kill()
                        benchmark.process.wait()
                    collector.process.terminate()
                    collector.finish()
                    benchmark.finish()
                    raise _run_error("benchmark timed out", binary)
                benchmark.finish()
                try:
                    collector.process.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    collector.process.terminate()
                    collector.process.wait(timeout=2.0)
                collector.finish()
                benchmark_exit = int(benchmark.process.returncode or 0)
                collector_exit = int(collector.process.returncode or 0)
                combined.append(_json_line("group_start", round=round_index, group=group_index, events=list(events)))
                combined.extend(line.rstrip("\n") for line in benchmark.stdout)
                combined.extend(line.rstrip("\n") for line in benchmark.stderr)
                combined.extend(line.rstrip("\n") for line in collector.stdout)
                combined.extend(line.rstrip("\n") for line in collector.stderr)
                combined.append(_json_line("group_end", round=round_index, group=group_index, benchmark_exit=benchmark_exit, collector_exit=collector_exit))
                if benchmark_exit != 0 or collector_exit != 0:
                    raise _run_error(f"group failed benchmark={benchmark_exit} collector={collector_exit}", binary)
        log_path = run_dir / "combined.log"
        temporary = run_dir / ".combined.log.tmp"
        temporary.write_text("\n".join(combined) + "\n", encoding="utf-8")
        temporary.replace(log_path)
        duration = time.monotonic() - started
        run_payload = {
            "schema_version": 1,
            "run_id": run_id,
            "benchmark_id": binary.benchmark_id,
            "exit_code": 0,
            "duration_seconds": duration,
        }
        run_tmp = run_dir / ".run.json.tmp"
        run_tmp.write_text(json.dumps(run_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        run_tmp.replace(run_dir / "run.json")
        return RawRunArtifact(run_id, binary.benchmark_id, run_dir, log_path, 0, duration)
