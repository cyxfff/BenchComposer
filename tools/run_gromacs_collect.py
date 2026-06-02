#!/usr/bin/env python3

import argparse
import os
import shlex
import signal
import subprocess
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from generator.config.profiles import build_knobs
from generator.config.run_config import DEFAULT_RUN_CONFIG, load_run_config, run_config_section
from generator.benchmark import calc_derived, format_value, parse_perf_stat, unique_event_list


def parse_args():
    parser = argparse.ArgumentParser(description="Collect perf counters for single-process GROMACS.")
    parser.add_argument(
        "--config",
        default=str(DEFAULT_RUN_CONFIG),
        help="Workflow config TOML. Defaults to generator/config/run_config.toml.",
    )
    return parser.parse_args()


def load_gromacs_settings(config_path):
    section = run_config_section(load_run_config(config_path), "gromacs")
    return {
        "gmx_bin": str(section.get("gmx_bin", "/home/tchen/local/gromacs/bin/gmx_mpi")),
        "tpr": str(section.get("tpr", "/home/tchen/Gromacs/Files_tpr/3case/stmv_28M.tpr")),
        "workdir": str(section.get("workdir", "output/gromacs_collect")),
        "deffnm": str(section.get("deffnm", "gromacs_stmv_28M_np1")),
        "log_path": str(section.get("log_path", "output/gromacs_collect/gromacs_stmv_28M_np1_collect.log")),
        "cpu_core": int(section.get("cpu_core", 0)),
        "omp_threads": max(1, int(section.get("omp_threads", 1))),
        "skip_seconds": float(section.get("skip_seconds", 60)),
        "sample_seconds": float(section.get("sample_seconds", 3)),
        "extra_args": [str(item) for item in section.get("extra_args", ["-cpt", "-1", "-noappend"])],
    }


def command_text(cmd):
    return shlex.join(str(item) for item in cmd)


def ensure_exists(path_str, label):
    path = Path(path_str).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"{label} not found: {path}")
    return path


def build_target_command(settings, workdir):
    gmx_bin = ensure_exists(settings["gmx_bin"], "gmx_bin")
    tpr = ensure_exists(settings["tpr"], "tpr")

    cmd = [
        str(gmx_bin),
        "mdrun",
        "-s",
        str(tpr),
        "-ntomp",
        str(settings["omp_threads"]),
        "-deffnm",
        settings["deffnm"],
        *settings["extra_args"],
    ]
    if settings["cpu_core"] is not None:
        cmd = ["taskset", "-c", str(settings["cpu_core"]), *cmd]
    return cmd


def wait_until_running(proc, stdout_path, deadline_seconds):
    deadline = time.monotonic() + deadline_seconds
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            output = stdout_path.read_text(encoding="utf-8", errors="replace") if stdout_path.exists() else ""
            raise RuntimeError("GROMACS exited before warmup completed.\n" + output)
        time.sleep(0.5)


def stop_process(proc):
    if proc.poll() is not None:
        return
    proc.send_signal(signal.SIGINT)
    try:
        proc.wait(timeout=10)
        return
    except subprocess.TimeoutExpired:
        pass
    proc.terminate()
    try:
        proc.wait(timeout=10)
        return
    except subprocess.TimeoutExpired:
        pass
    proc.kill()
    proc.wait()


def format_metric_block(title, keys, values):
    lines = [title]
    for key in keys:
        lines.append(f"{key}={format_value(values.get(key), 6)}")
    return "\n".join(lines) + "\n"


def main():
    args = parse_args()
    settings = load_gromacs_settings(args.config)
    knobs = build_knobs(PROJECT_ROOT, artifact_stem="gromacs_collect")
    events = unique_event_list(knobs["metric_groups"])

    workdir = Path(settings["workdir"]).expanduser()
    if not workdir.is_absolute():
        workdir = PROJECT_ROOT / workdir
    workdir = workdir.resolve()
    workdir.mkdir(parents=True, exist_ok=True)

    log_path = Path(settings["log_path"]).expanduser()
    if not log_path.is_absolute():
        log_path = PROJECT_ROOT / log_path
    log_path = log_path.resolve()
    log_path.parent.mkdir(parents=True, exist_ok=True)

    stdout_path = workdir / f"{settings['deffnm']}.stdout.log"
    perf_path = workdir / f"{settings['deffnm']}.perf.log"

    target_cmd = build_target_command(settings, workdir)
    perf_cmd = [
        "perf",
        "stat",
        "-e",
        ",".join(events),
        "-p",
        None,
        "sleep",
        str(settings["sample_seconds"]),
    ]

    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = str(settings["omp_threads"])
    env["GMX_MAXBACKUP"] = "-1"

    with stdout_path.open("w", encoding="utf-8") as stdout_handle:
        proc = subprocess.Popen(
            target_cmd,
            cwd=str(workdir),
            env=env,
            stdout=stdout_handle,
            stderr=subprocess.STDOUT,
            text=True,
        )

    try:
        wait_until_running(proc, stdout_path, settings["skip_seconds"])
        perf_cmd[5] = str(proc.pid)
        perf_completed = subprocess.run(
            perf_cmd,
            cwd=str(workdir),
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
    finally:
        stop_process(proc)

    perf_text = (perf_completed.stdout or "") + (perf_completed.stderr or "")
    perf_path.write_text(perf_text, encoding="utf-8")

    metrics = parse_perf_stat(perf_text, events)
    derived = calc_derived(metrics)
    stdout_text = stdout_path.read_text(encoding="utf-8", errors="replace")

    lines = [
        "# GROMACS perf collect log",
        "",
        f"workdir={workdir}",
        f"log_path={log_path}",
        f"stdout_path={stdout_path}",
        f"perf_path={perf_path}",
        f"skip_seconds={settings['skip_seconds']}",
        f"sample_seconds={settings['sample_seconds']}",
        f"cpu_core={settings['cpu_core']}",
        f"omp_threads={settings['omp_threads']}",
        "",
        "[target_command]",
        command_text(target_cmd),
        "",
        "[perf_command]",
        command_text(perf_cmd),
        "",
        format_metric_block("[raw_metrics]", events, metrics).rstrip(),
        "",
        format_metric_block("[derived_metrics]", list(derived.keys()), derived).rstrip(),
        "",
        "[perf_output]",
        perf_text.rstrip(),
        "",
        "[gromacs_stdout]",
        stdout_text.rstrip(),
        "",
    ]
    log_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"GROMACS collect log written to {log_path}")
    print(f"GROMACS stdout written to {stdout_path}")
    print(f"Perf raw output written to {perf_path}")


if __name__ == "__main__":
    main()
