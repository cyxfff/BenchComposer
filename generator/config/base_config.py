#!/usr/bin/env python3

from copy import deepcopy

from .metrics import DERIVED_KEYS
from .run_config import load_run_config, run_config_section


ATTACHED_DATA_DEFAULT = {
    "data_pool_nodes": 0,
    "data_pages": 0,
    "data_nodes_per_page": 8,
    "data_mode": "linear",
    "data_stride_nodes": 1,
    "data_stride_lines": 1,
    "data_stride_pages": 1,
    "fusion_ldr_per_unit": 0,
}


BASE_CONFIG_TEMPLATE = {
    "modules": {
        "cold_block_sequence": {
            **ATTACHED_DATA_DEFAULT,
            "blocks": 0,
            "block_align": 64,
            "direct_run_len": 0,
            "region_reps": 1,
            "layout": "in_page_shuffle",
            "pos": 3,
        },
        "fetch_amplifier": {
            **ATTACHED_DATA_DEFAULT,
            "blocks": 0,
            "block_align": 64,
            "direct_run_len": 1,
            "branch_pairs_per_block": 0,
            "block_slots": 16,
            "region_reps": 0,
            "layout": "linear",
            "pos": 4,
        },
        "fetch_pressure": {
            "blocks": 0,
            "block_align": 64,
            "direct_run_len": 1,
            "branch_pairs_per_block": 0,
            "block_slots": 16,
            "data_pool_nodes": 0,
            "data_pages": 0,
            "data_nodes_per_page": 1,
            "data_mode": "linear",
            "data_stride_nodes": 1,
            "data_stride_lines": 1,
            "data_stride_pages": 1,
            "access_count": 0,
            "region_reps": 0,
            "layout": "linear",
            "pos": 5,
        },
        "hot_region_loop": {
            **ATTACHED_DATA_DEFAULT,
            "size": 8192,
            "branch_pairs_per_unit": 3,
            "region_reps": 0,
            "pos": 1,
        },
        "itlb": {
            **ATTACHED_DATA_DEFAULT,
            "funcs": 0,
            "lines_per_page": 1,
            "region_reps": 1,
            "mode": "chain",
            "direct_run_len": 0,
            "pos": 2,
        },
        "data_pressure": {
            "data_pool_nodes": 0,
            "data_pages": 0,
            "data_nodes_per_page": 1,
            "data_mode": "page_stride",
            "data_stride_nodes": 1,
            "data_stride_lines": 1,
            "data_stride_pages": 1,
            "access_count": 0,
            "region_reps": 0,
            "pos": 6,
        },
        "branch_pressure": {
            "size": 0,
            "branch_pairs_per_unit": 3,
            "data_pool_nodes": 0,
            "data_pages": 0,
            "data_nodes_per_page": 1,
            "data_mode": "linear",
            "data_stride_nodes": 1,
            "data_stride_lines": 1,
            "data_stride_pages": 1,
            "access_count": 0,
            "region_reps": 0,
            "pos": 7,
        },
    },
    "build": {
        "seed": 1337,
        "opt_level": 0,
    },
    "run": {
        "iters": 1,
        "warmup_iters": 1,
        "rounds": 1,
        "cpu_core": 0,
        "jobs": 1,
        "cpu_cores": [0],
    },
    "memory": {
        "allocator": "posix",
        "advice": "default",
        "arena_gap_bytes": 0,
        "arena_hint": 0,
        "prefault": 0,
    },
}


def _load_benchmark_defaults():
    section = run_config_section(load_run_config(), "benchmark_defaults")
    return {
        "seed": int(section.get("seed", 1337)),
        "opt_level": int(section.get("opt_level", 0)),
        "iters": max(1, int(section.get("iters", 1))),
        "warmup_iters": max(0, int(section.get("warmup_iters", 1))),
        "rounds": max(1, int(section.get("rounds", 1))),
        "cpu_core": int(section.get("cpu_core", 0)),
        "jobs": max(1, int(section.get("jobs", 1))),
        "cpu_cores": [int(item) for item in section.get("cpu_cores", [0])],
        "allocator": str(section.get("allocator", "posix")),
        "advice": str(section.get("advice", "default")),
        "arena_gap_bytes": int(section.get("arena_gap_bytes", 0)),
        "arena_hint": int(section.get("arena_hint", 0)),
        "prefault": int(section.get("prefault", 0)),
    }


def build_base_cfg():
    cfg = deepcopy(BASE_CONFIG_TEMPLATE)
    defaults = _load_benchmark_defaults()

    cfg["build"]["seed"] = defaults["seed"]
    cfg["build"]["opt_level"] = defaults["opt_level"]

    cfg["run"]["iters"] = defaults["iters"]
    cfg["run"]["warmup_iters"] = defaults["warmup_iters"]
    cfg["run"]["rounds"] = defaults["rounds"]
    cfg["run"]["cpu_core"] = defaults["cpu_core"]
    cfg["run"]["jobs"] = defaults["jobs"]
    cfg["run"]["cpu_cores"] = list(defaults["cpu_cores"]) or [defaults["cpu_core"]]

    cfg["memory"]["allocator"] = defaults["allocator"]
    cfg["memory"]["advice"] = defaults["advice"]
    cfg["memory"]["arena_gap_bytes"] = defaults["arena_gap_bytes"]
    cfg["memory"]["arena_hint"] = defaults["arena_hint"]
    cfg["memory"]["prefault"] = defaults["prefault"]
    return cfg


def _module_entries(module_name, module_cfg, fields):
    entries = {}
    for field_name, default_value in fields:
        entries[f"{module_name}_{field_name}"] = module_cfg.get(field_name, default_value)
    return entries


def flatten_cfg(cfg):
    modules = cfg["modules"]
    build = cfg["build"]
    run = cfg["run"]
    memory = cfg.get("memory", {})

    flat = {}
    flat.update(_module_entries("cold_block_sequence", modules["cold_block_sequence"], [
        ("blocks", 0),
        ("block_align", 64),
        ("direct_run_len", 0),
        ("region_reps", 0),
        ("layout", "in_page_shuffle"),
        ("pos", 3),
        ("data_pages", 0),
        ("data_pool_nodes", 0),
        ("data_nodes_per_page", 8),
        ("data_mode", "linear"),
        ("data_stride_nodes", modules["cold_block_sequence"].get("data_stride_lines", 1)),
        ("data_stride_lines", 1),
        ("data_stride_pages", 1),
        ("fusion_ldr_per_unit", 0),
    ]))
    flat.update(_module_entries("fetch_amplifier", modules["fetch_amplifier"], [
        ("blocks", 0),
        ("block_align", 64),
        ("direct_run_len", 1),
        ("branch_pairs_per_block", 0),
        ("block_slots", 16),
        ("region_reps", 0),
        ("layout", "linear"),
        ("pos", 4),
        ("data_pages", 0),
        ("data_pool_nodes", 0),
        ("data_nodes_per_page", 8),
        ("data_mode", "linear"),
        ("data_stride_nodes", modules["fetch_amplifier"].get("data_stride_lines", 1)),
        ("data_stride_lines", 1),
        ("data_stride_pages", 1),
        ("fusion_ldr_per_unit", 0),
    ]))
    flat.update(_module_entries("fetch_pressure", modules["fetch_pressure"], [
        ("blocks", 0),
        ("block_align", 64),
        ("direct_run_len", 1),
        ("branch_pairs_per_block", 0),
        ("block_slots", 16),
        ("data_pages", 0),
        ("data_pool_nodes", 0),
        ("data_nodes_per_page", 1),
        ("data_mode", "linear"),
        ("data_stride_nodes", modules["fetch_pressure"].get("data_stride_lines", 1)),
        ("data_stride_lines", 1),
        ("data_stride_pages", 1),
        ("access_count", 0),
        ("region_reps", 0),
        ("layout", "linear"),
        ("pos", 5),
    ]))
    flat.update(_module_entries("hot_region_loop", modules["hot_region_loop"], [
        ("size", 0),
        ("branch_pairs_per_unit", 3),
        ("region_reps", 0),
        ("pos", 1),
        ("data_pages", 0),
        ("data_pool_nodes", 0),
        ("data_nodes_per_page", 8),
        ("data_mode", "linear"),
        ("data_stride_nodes", modules["hot_region_loop"].get("data_stride_lines", 1)),
        ("data_stride_lines", 1),
        ("data_stride_pages", 1),
        ("fusion_ldr_per_unit", 0),
    ]))
    flat.update(_module_entries("itlb", modules["itlb"], [
        ("funcs", 0),
        ("lines_per_page", 1),
        ("region_reps", 0),
        ("mode", "chain"),
        ("direct_run_len", 0),
        ("pos", 2),
        ("data_pages", 0),
        ("data_pool_nodes", 0),
        ("data_nodes_per_page", 8),
        ("data_mode", "linear"),
        ("data_stride_nodes", modules["itlb"].get("data_stride_lines", 1)),
        ("data_stride_lines", 1),
        ("data_stride_pages", 1),
        ("fusion_ldr_per_unit", 0),
    ]))
    flat.update(_module_entries("data_pressure", modules["data_pressure"], [
        ("data_pages", 0),
        ("data_pool_nodes", 0),
        ("data_nodes_per_page", 1),
        ("data_mode", "page_stride"),
        ("data_stride_nodes", modules["data_pressure"].get("data_stride_lines", 1)),
        ("data_stride_lines", 1),
        ("data_stride_pages", 1),
        ("access_count", 0),
        ("region_reps", 0),
        ("pos", 6),
    ]))
    flat.update(_module_entries("branch_pressure", modules["branch_pressure"], [
        ("size", 0),
        ("branch_pairs_per_unit", 3),
        ("data_pages", 0),
        ("data_pool_nodes", 0),
        ("data_nodes_per_page", 1),
        ("data_mode", "linear"),
        ("data_stride_nodes", modules["branch_pressure"].get("data_stride_lines", 1)),
        ("data_stride_lines", 1),
        ("data_stride_pages", 1),
        ("access_count", 0),
        ("region_reps", 0),
        ("pos", 7),
    ]))

    flat.update({
        "seed": build["seed"],
        "opt_level": build["opt_level"],
        "iters": run["iters"],
        "warmup_iters": run.get("warmup_iters", 0),
        "rounds": run["rounds"],
        "cpu_core": run["cpu_core"],
        "jobs": run.get("jobs", 1),
        "cpu_cores": run.get("cpu_cores", [run["cpu_core"]]),
        "memory_allocator": memory.get("allocator", "posix"),
        "memory_advice": memory.get("advice", "default"),
        "memory_arena_gap_bytes": memory.get("arena_gap_bytes", 0),
        "memory_arena_hint": memory.get("arena_hint", 0),
        "memory_prefault": memory.get("prefault", 0),
    })
    return flat


def build_csv_headers(metric_keys, cfg):
    return [*flatten_cfg(cfg).keys(), *metric_keys, *DERIVED_KEYS]


def zero_all_modules(cfg):
    cold_block_sequence = cfg["modules"]["cold_block_sequence"]
    fetch_amplifier = cfg["modules"]["fetch_amplifier"]
    fetch_pressure = cfg["modules"]["fetch_pressure"]
    hot_region_loop = cfg["modules"]["hot_region_loop"]
    itlb = cfg["modules"]["itlb"]
    data_pressure = cfg["modules"]["data_pressure"]
    branch_pressure = cfg["modules"]["branch_pressure"]

    cold_block_sequence["blocks"] = 0
    cold_block_sequence["direct_run_len"] = 4
    cold_block_sequence["region_reps"] = 0
    cold_block_sequence.update(deepcopy(ATTACHED_DATA_DEFAULT))

    fetch_amplifier["blocks"] = 0
    fetch_amplifier["direct_run_len"] = 1
    fetch_amplifier["branch_pairs_per_block"] = 0
    fetch_amplifier["block_slots"] = 16
    fetch_amplifier["region_reps"] = 0
    fetch_amplifier["layout"] = "linear"
    fetch_amplifier.update(deepcopy(ATTACHED_DATA_DEFAULT))

    fetch_pressure["blocks"] = 0
    fetch_pressure["block_align"] = 64
    fetch_pressure["direct_run_len"] = 1
    fetch_pressure["branch_pairs_per_block"] = 0
    fetch_pressure["block_slots"] = 16
    fetch_pressure["data_pool_nodes"] = 0
    fetch_pressure["data_pages"] = 0
    fetch_pressure["data_nodes_per_page"] = 1
    fetch_pressure["data_mode"] = "linear"
    fetch_pressure["data_stride_nodes"] = 1
    fetch_pressure["data_stride_lines"] = 1
    fetch_pressure["data_stride_pages"] = 1
    fetch_pressure["access_count"] = 0
    fetch_pressure["region_reps"] = 0
    fetch_pressure["layout"] = "linear"

    hot_region_loop["size"] = 0
    hot_region_loop["branch_pairs_per_unit"] = 3
    hot_region_loop["region_reps"] = 0
    hot_region_loop.update(deepcopy(ATTACHED_DATA_DEFAULT))

    itlb["funcs"] = 0
    itlb["lines_per_page"] = 1
    itlb["region_reps"] = 0
    itlb["mode"] = "chain"
    itlb["direct_run_len"] = 0
    itlb.update(deepcopy(ATTACHED_DATA_DEFAULT))

    data_pressure["data_pool_nodes"] = 0
    data_pressure["data_pages"] = 0
    data_pressure["data_nodes_per_page"] = 1
    data_pressure["data_mode"] = "page_stride"
    data_pressure["data_stride_nodes"] = 1
    data_pressure["data_stride_lines"] = 1
    data_pressure["data_stride_pages"] = 1
    data_pressure["access_count"] = 0
    data_pressure["region_reps"] = 0

    branch_pressure["size"] = 0
    branch_pressure["branch_pairs_per_unit"] = 3
    branch_pressure["data_pool_nodes"] = 0
    branch_pressure["data_pages"] = 0
    branch_pressure["data_nodes_per_page"] = 1
    branch_pressure["data_mode"] = "linear"
    branch_pressure["data_stride_nodes"] = 1
    branch_pressure["data_stride_lines"] = 1
    branch_pressure["data_stride_pages"] = 1
    branch_pressure["access_count"] = 0
    branch_pressure["region_reps"] = 0
