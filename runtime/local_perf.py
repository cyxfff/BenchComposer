#!/usr/bin/env python3

import os
import shutil
import signal
import subprocess
import time
from pathlib import Path


def _format_event_groups(event_groups):
    return "\n".join(",".join(group) for group in event_groups)


def _event_group_lines(event_groups):
    return [line for line in _format_event_groups(event_groups).splitlines() if line.strip()]


def _read_text(path):
    return Path(path).read_text(encoding="utf-8", errors="replace") if Path(path).exists() else ""


def _start_target(bin_path, iters, cpu_core, workdir, log_path):
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    Path(log_path).write_text("", encoding="utf-8")
    os.chmod(bin_path, os.stat(bin_path).st_mode | 0o111)

    cmd = [str(bin_path), str(iters)]
    if cpu_core is not None and shutil.which("taskset"):
        cmd = ["taskset", "-c", str(cpu_core), *cmd]

    log_handle = open(log_path, "w", encoding="utf-8")
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(workdir),
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            text=True,
        )
    except Exception:
        log_handle.close()
        raise
    proc._icache_log_handle = log_handle
    return proc


def _close_target(proc):
    log_handle = getattr(proc, "_icache_log_handle", None)
    if log_handle is not None:
        log_handle.close()


def _wait_ready(proc, log_path, timeout_seconds=10.0):
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError("[ERROR] benchmark exited before ready\n" + _read_text(log_path))
        if "PROXYBENCH_READY" in _read_text(log_path):
            return
        time.sleep(0.05)

    proc.kill()
    raise RuntimeError("[ERROR] timeout waiting for PROXYBENCH_READY\n" + _read_text(log_path))


def _run_group(events, cfg, bin_path, workdir, log_path, perf_log_path):
    target = _start_target(bin_path, cfg["iters"], cfg.get("cpu_core"), workdir, log_path)
    try:
        _wait_ready(target, log_path)

        perf_cmd = ["perf", "stat", "-e", events, "-p", str(target.pid)]
        with open(perf_log_path, "w", encoding="utf-8") as perf_log:
            perf_log.write(f"events={events}\n")
            perf_log.flush()
            perf_proc = subprocess.Popen(
                perf_cmd,
                stdout=perf_log,
                stderr=subprocess.STDOUT,
                text=True,
            )

        time.sleep(1.0)
        if perf_proc.poll() is not None:
            target.terminate()
            target.wait(timeout=5)
            raise RuntimeError("[ERROR] perf exited before benchmark start\n" + _read_text(perf_log_path))

        target.send_signal(signal.SIGUSR1)
        target.wait()
        try:
            perf_proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            perf_proc.terminate()
            try:
                perf_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                perf_proc.kill()
                perf_proc.wait()

        return _read_text(perf_log_path) + _read_text(log_path)
    finally:
        perf_proc = locals().get("perf_proc")
        if perf_proc is not None and perf_proc.poll() is None:
            perf_proc.terminate()
            try:
                perf_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                perf_proc.kill()
                perf_proc.wait()
        if target.poll() is None:
            target.terminate()
            try:
                target.wait(timeout=5)
            except subprocess.TimeoutExpired:
                target.kill()
                target.wait()
        _close_target(target)


def run_local_perf(local_workdir, local_bin, cfg, event_groups):
    """Run a generated benchmark locally with perf, replacing run_linux.sh."""

    if not shutil.which("perf"):
        raise FileNotFoundError("perf not found")

    workdir = Path(local_workdir).resolve()
    workdir.mkdir(parents=True, exist_ok=True)
    bin_path = Path(local_bin).resolve()
    log_path = workdir / "icache_test_run.log"
    perf_log_path = workdir / "icache_test_perf.log"
    log_path.write_text("", encoding="utf-8")
    perf_log_path.write_text("", encoding="utf-8")

    output = []
    for round_id in range(1, int(cfg["rounds"]) + 1):
        output.append(f"===== round {round_id}/{cfg['rounds']} =====\n")
        group_lines = _event_group_lines(event_groups)
        for group_index, events in enumerate(group_lines, start=1):
            group_run_log_path = workdir / f"icache_test_run.group{group_index:02d}.log"
            group_perf_log_path = workdir / f"icache_test_perf.group{group_index:02d}.log"
            output.append("===== perf group =====\n")
            output.append(f"group_index={group_index}\n")
            output.append(f"iters={cfg['iters']}\n")
            output.append(f"cpu_core={cfg.get('cpu_core', 0)}\n")
            group_output = _run_group(events, cfg, bin_path, workdir, group_run_log_path, group_perf_log_path)
            log_path.write_text(log_path.read_text(encoding="utf-8", errors="replace") + _read_text(group_run_log_path), encoding="utf-8")
            perf_log_path.write_text(
                perf_log_path.read_text(encoding="utf-8", errors="replace")
                + f"===== perf group {group_index:02d} =====\n"
                + _read_text(group_perf_log_path)
                + "\n",
                encoding="utf-8",
            )
            output.append(group_output)
            output.append("\n")
    return "".join(output)
