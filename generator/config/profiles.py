#!/usr/bin/env python3

from copy import deepcopy
from pathlib import Path

from .metrics import METRIC_KEYS


ACTIVE_PROFILE = "linux"


PROFILE_PRESETS = {
    "ohos": {
        "build": {
            "cc": "/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/native/llvm/bin/clang",
            "target": "aarch64-linux-ohos",
            "sysroot": "/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/native/sysroot",
            "extra_cflags": [
                "-march=armv8-a+simd",
            ],
            "extra_ldflags": [],
        },
        "run": {
            "kind": "hdc",
            "script": "generator/runners/run_hiperf.sh",
            "workdir": "/data/local/tmp/synthesis_hiperf",
            "hdc": "/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/toolchains/hdc",
            "env": {
                "CPU_MASK": "800",
            },
        },
        "metrics": {
            "group_marker": "===== perf group =====",
            "normalize_to_event": "raw-instruction-retired:u",
            "event_groups": [
                [
                    "raw-cpu-cycles:u",
                    "raw-instruction-retired:u",
                    "raw-br-mis-pred:u",
                    "raw-br-retired:u",
                ],
                [
                    "raw-instruction-retired:u",
                    "raw-l1-icache:u",
                    "raw-l1-icache-refill:u",
                    "raw-l2-icache:u",
                    "raw-l2-icache-refill:u",
                ],
                [
                    "raw-instruction-retired:u",
                    "raw-l1-itlb:u",
                    "raw-l1-itlb-refill:u",
                    "raw-l2-itlb:u",
                    "raw-l2-itlb-refill:u",
                ],
            ],
            "event_aliases": {
                "raw-cpu-cycles:u": "cpu-cycles:u",
                "raw-instruction-retired:u": "instructions:u",
                "raw-br-retired:u": "br_retired:u",
                "raw-br-mis-pred:u": "br_mis_pred:u",
                "raw-l1-icache:u": "l1i_cache:u",
                "raw-l1-icache-refill:u": "l1i_cache_refill:u",
                "raw-l2-icache:u": "l2i_cache:u",
                "raw-l2-icache-refill:u": "l2i_cache_refill:u",
                "raw-l1-itlb:u": "l1i_tlb:u",
                "raw-l1-itlb-refill:u": "l1i_tlb_refill:u",
                "raw-l2-itlb:u": "l2i_tlb:u",
                "raw-l2-itlb-refill:u": "l2i_tlb_refill:u",
            },
        },
    },
    "linux": {
        "build": {
            "cc": "gcc",
            "target": None,
            "sysroot": None,
            "extra_cflags": [
                "-march=native",
            ],
            "extra_ldflags": [],
        },
        "run": {
            "kind": "local",
            "script": "generator/runners/run_linux.sh",
            "runner": "python",
            "workdir": None,
            "hdc": None,
            "env": {},
        },
        "metrics": {
            "group_marker": "===== perf group =====",
            "normalize_to_event": "instructions:u",
            "event_groups": [
                [
                    "cpu-cycles:u",
                    "instructions:u",
                    "br_retired:u",
                    "br_mis_pred:u",
                    "l1i_cache:u",
                    "l1i_cache_refill:u",
                    "l1i_tlb:u",
                    "l1i_tlb_refill:u",
                    "l2i_cache:u",
                    "l2i_cache_refill:u",
                    "l2i_tlb:u",
                    "l2i_tlb_refill:u",
                ],
                [
                    "cpu-cycles:u",
                    "instructions:u",
                    "l1d_cache:u",
                    "l1d_cache_refill:u",
                    "l1d_tlb:u",
                    "l1d_tlb_refill:u",
                    "l2d_cache:u",
                    "l2d_cache_refill:u",
                    "l2d_tlb:u",
                    "l2d_tlb_refill:u",
                    "ll_cache:u",
                    "ll_cache_miss:u",
                ],
            ],
            "event_aliases": {
                "cpu-cycles:u": "cpu-cycles:u",
                "instructions:u": "instructions:u",
                "br_retired:u": "br_retired:u",
                "br_mis_pred:u": "br_mis_pred:u",
                "l1i_cache:u": "l1i_cache:u",
                "l1i_cache_refill:u": "l1i_cache_refill:u",
                "l1i_tlb:u": "l1i_tlb:u",
                "l1i_tlb_refill:u": "l1i_tlb_refill:u",
                "l2i_cache:u": "l2i_cache:u",
                "l2i_cache_refill:u": "l2i_cache_refill:u",
                "l2i_tlb:u": "l2i_tlb:u",
                "l2i_tlb_refill:u": "l2i_tlb_refill:u",
                "l1d_cache:u": "l1d_cache:u",
                "l1d_cache_refill:u": "l1d_cache_refill:u",
                "l1d_tlb:u": "l1d_tlb:u",
                "l1d_tlb_refill:u": "l1d_tlb_refill:u",
                "l2d_cache:u": "l2d_cache:u",
                "l2d_cache_refill:u": "l2d_cache_refill:u",
                "l2d_tlb:u": "l2d_tlb:u",
                "l2d_tlb_refill:u": "l2d_tlb_refill:u",
                "ll_cache:u": "ll_cache:u",
                "ll_cache_miss:u": "ll_cache_miss:u",
            },
        },
    },
}


def _resolve_local_runner_workdir(root, build_dir, configured_workdir, artifact_stem):
    if configured_workdir:
        workdir = Path(configured_workdir)
        if not workdir.is_absolute():
            workdir = root / workdir
        return str(workdir.resolve())
    return str((build_dir / f"{artifact_stem}_run").resolve())


def build_knobs(root, artifact_stem="icache_bench"):
    root = Path(root).resolve()
    build_dir = root / "build"
    if ACTIVE_PROFILE not in PROFILE_PRESETS:
        raise KeyError(f"unknown ACTIVE_PROFILE={ACTIVE_PROFILE!r}, choose from {sorted(PROFILE_PRESETS)}")

    preset = deepcopy(PROFILE_PRESETS[ACTIVE_PROFILE])
    build_cfg = preset["build"]
    run_cfg = preset["run"]
    metrics_cfg = preset["metrics"]

    runner_workdir = run_cfg.get("workdir")
    if run_cfg["kind"] == "local":
        runner_workdir = _resolve_local_runner_workdir(root, build_dir, runner_workdir, artifact_stem)

    return {
        "profile_name": ACTIVE_PROFILE,
        "out_c": str(build_dir / f"{artifact_stem}.c"),
        "out_bin": str(build_dir / artifact_stem),
        "runner_sh": str((root / run_cfg["script"]).resolve()),
        "runner_kind": run_cfg["kind"],
        "runner_impl": run_cfg.get("runner", "shell"),
        "runner_workdir": runner_workdir,
        "cc": build_cfg["cc"],
        "target": build_cfg.get("target"),
        "sysroot": build_cfg.get("sysroot"),
        "hdc": run_cfg.get("hdc"),
        "extra_cflags": build_cfg.get("extra_cflags", []),
        "extra_ldflags": build_cfg.get("extra_ldflags", []),
        "runner_env": run_cfg.get("env", {}),
        "group_marker": metrics_cfg.get("group_marker", "===== perf group ====="),
        "metric_groups": metrics_cfg["event_groups"],
        "metric_aliases": metrics_cfg["event_aliases"],
        "normalize_to_event": metrics_cfg.get("normalize_to_event"),
        "events": METRIC_KEYS,
    }
