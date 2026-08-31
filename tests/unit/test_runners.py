import subprocess
from pathlib import Path

from benchcomposer.application.ports import ProcessResult
from benchcomposer.config.models import HdcTargetProfile
from benchcomposer.domain.enums import CollectorKind, TargetKind
from benchcomposer.infrastructure.hdc import CommandHdcTransport
from benchcomposer.infrastructure.runners.target_script import render_target_run_script


class RecordingExecutor:
    def __init__(self):
        self.requests = []

    def execute(self, request):
        self.requests.append(request)
        return ProcessResult(0, "", "", 0.01)


def profile():
    return HdcTargetProfile(
        profile_id="device",
        kind=TargetKind.HDC,
        remote_workdir="/data/local/tmp/benchcomposer",
        hdc_path=Path("/bin/echo"),
        hdc_target="serial-1",
        collector_kind=CollectorKind.HIPERF,
        collector_command="hiperf",
        taskset_command="taskset",
        checksum_command="sha256sum",
        timeout_command="timeout",
        collector_start_grace_seconds=0.2,
        timeout_seconds=10.0,
    )


def test_hdc_transport_builds_argv_and_quotes_remote_arguments_once():
    executor = RecordingExecutor()
    transport = CommandHdcTransport(profile(), executor)
    transport.execute(("tool", "value with space", "plain"), cwd="/remote dir")
    argv = executor.requests[-1].argv
    assert argv[:3] == ("/bin/echo", "-t", "serial-1")
    assert argv[3] == "shell"
    assert argv[4] == "cd '/remote dir' && tool 'value with space' plain"


def test_target_script_is_posix_shell_and_signals_real_benchmark_pid(tmp_path):
    script = render_target_run_script(profile())
    path = tmp_path / "run_case.sh"
    path.write_text(script, encoding="utf-8")
    result = subprocess.run(["/bin/sh", "-n", str(path)], text=True, capture_output=True, check=False)
    assert result.returncode == 0, result.stderr
    assert 'kill -USR1 "$benchmark_pid"' in script
    assert 'timeout_seconds" "$TASKSET_COMMAND"' not in script
    assert '"$TIMEOUT_COMMAND" "$timeout_seconds" "$COLLECTOR_COMMAND"' in script
    assert '(cd "$log_directory" && "$CHECKSUM_COMMAND" "$log_name")' in script
    assert 'run_worker "$cpu_core" &' in script
