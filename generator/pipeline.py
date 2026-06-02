#!/usr/bin/env python3

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    from generator.args import namespace_from_flat_cfg, parse_args
    from generator.constants import (
        ATTACHED_DATA_SPECS,
        FETCH_AMPLIFIER,
        MAIN_LAYOUT_CHOICES,
        MEMORY_ADVICE_CHOICES,
        MEMORY_ALLOCATOR_CHOICES,
        MIXED_REGION,
        MODULES,
    )
    from generator.memory import (
        build_attached_data_slot,
        build_data_pressure_slot,
        emit_memory_allocation_calls,
        emit_memory_layout_printer,
        emit_memory_region_allocator,
    )
    from generator.snippets import emit_chain_runner, emit_direct_call_runner, emit_module_loop, format_u32_array
else:
    from .args import namespace_from_flat_cfg, parse_args
    from .constants import (
        ATTACHED_DATA_SPECS,
        FETCH_AMPLIFIER,
        MAIN_LAYOUT_CHOICES,
        MEMORY_ADVICE_CHOICES,
        MEMORY_ALLOCATOR_CHOICES,
        MIXED_REGION,
        MODULES,
    )
    from .memory import (
        build_attached_data_slot,
        build_data_pressure_slot,
        emit_memory_allocation_calls,
        emit_memory_layout_printer,
        emit_memory_region_allocator,
    )
    from .snippets import emit_chain_runner, emit_direct_call_runner, emit_module_loop, format_u32_array


def generate(args: argparse.Namespace) -> str:
    main_total_blocks = max(0, args.main_blocks)
    main_region_reps = 0 if main_total_blocks == 0 else max(1, args.main_region_reps)
    main_layout = args.main_layout
    main_pos = args.main_pos
    hot_l1_size = max(0, args.hot_l1_size)
    hot_l1_branch_pairs_per_unit = max(0, int(args.hot_l1_branch_pairs_per_unit))
    hot_l1_region_reps = 0 if hot_l1_size == 0 else max(1, args.hot_l1_region_reps)
    hot_l1_pos = args.hot_l1_pos

    fetch_total_blocks = max(0, args.fetch_blocks)

    memory_allocator = str(args.memory_allocator)
    if memory_allocator not in MEMORY_ALLOCATOR_CHOICES:
        raise ValueError(f"unsupported memory allocator: {memory_allocator}")
    memory_advice = str(args.memory_advice)
    if memory_advice not in MEMORY_ADVICE_CHOICES:
        raise ValueError(f"unsupported memory advice: {memory_advice}")
    memory_arena_gap_bytes = max(0, int(args.memory_arena_gap_bytes))
    memory_arena_hint = max(0, int(args.memory_arena_hint))
    memory_prefault = 1 if int(args.memory_prefault) else 0
    warmup_iters = max(0, int(args.warmup_iters))

    fetch_region_reps = 0 if fetch_total_blocks == 0 else max(1, args.fetch_region_reps)
    fetch_branch_pairs_per_block = max(0, int(args.fetch_branch_pairs_per_block))
    fetch_block_slots = max(1, int(args.fetch_block_slots))
    fetch_layout = args.fetch_layout
    fetch_pos = args.fetch_pos
    fetch_pressure_total_blocks = max(0, int(getattr(args, "fetch_pressure_blocks", 0)))
    fetch_pressure_region_reps = 0 if fetch_pressure_total_blocks == 0 else max(
        0,
        int(getattr(args, "fetch_pressure_region_reps", 0)),
    )
    fetch_pressure_branch_pairs_per_block = max(0, int(getattr(args, "fetch_pressure_branch_pairs_per_block", 0)))
    fetch_pressure_block_slots = max(1, int(getattr(args, "fetch_pressure_block_slots", 16)))
    fetch_pressure_layout = str(getattr(args, "fetch_pressure_layout", "linear"))
    fetch_pressure_pos = int(getattr(args, "fetch_pressure_pos", 5))

    itlb_funcs = max(0, args.itlb_funcs)
    itlb_lines_per_page = MODULES.tlb_region.normalize_lines_per_page(args.itlb_lines_per_page)
    itlb_region_reps = 0 if itlb_funcs == 0 else max(1, args.itlb_region_reps)
    itlb_mode = args.itlb_mode
    itlb_pos = args.itlb_pos

    if not hasattr(args, "data_pressure_data_pages"):
        args.data_pressure_data_pool_nodes = 0
        args.data_pressure_data_pages = int(getattr(args, "data_pressure_pages", 0))
        args.data_pressure_data_nodes_per_page = int(getattr(args, "data_pressure_nodes_per_page", 1))
        args.data_pressure_data_mode = str(getattr(args, "data_pressure_mode", "page_stride"))
        args.data_pressure_data_stride_nodes = int(getattr(args, "data_pressure_stride_nodes", 1))
        args.data_pressure_data_stride_lines = int(getattr(args, "data_pressure_stride_nodes", 1))
        args.data_pressure_data_stride_pages = int(getattr(args, "data_pressure_stride_pages", 1))

    data_pressure_access_count = MODULES.data_pressure.normalize_access_count(
        getattr(args, "data_pressure_access_count", 0)
    )
    data_pressure_region_reps = MODULES.data_pressure.normalize_region_reps(
        getattr(args, "data_pressure_region_reps", 0)
    )
    data_pressure_pos = int(getattr(args, "data_pressure_pos", 6))

    branch_pressure_size = MODULES.branch_pressure.normalize_size(
        getattr(args, "branch_pressure_size", 0)
    )
    if not hasattr(args, "branch_pressure_data_pages"):
        args.branch_pressure_data_pool_nodes = 0
        args.branch_pressure_data_pages = int(getattr(args, "branch_pressure_pages", 0))
        args.branch_pressure_data_nodes_per_page = int(getattr(args, "branch_pressure_nodes_per_page", 1))
        args.branch_pressure_data_mode = str(getattr(args, "branch_pressure_mode", "linear"))
        args.branch_pressure_data_stride_nodes = int(getattr(args, "branch_pressure_stride_nodes", 1))
        args.branch_pressure_data_stride_lines = int(getattr(args, "branch_pressure_stride_nodes", 1))
        args.branch_pressure_data_stride_pages = int(getattr(args, "branch_pressure_stride_pages", 1))
    branch_pressure_branch_pairs_per_unit = max(0, int(getattr(args, "branch_pressure_branch_pairs_per_unit", 3)))
    branch_pressure_access_count = MODULES.branch_pressure.normalize_access_count(
        getattr(args, "branch_pressure_access_count", 0)
    )
    branch_pressure_region_reps = MODULES.branch_pressure.normalize_region_reps(
        getattr(args, "branch_pressure_region_reps", 0)
    )
    branch_pressure_pos = int(getattr(args, "branch_pressure_pos", 7))
    if not hasattr(args, "fetch_pressure_data_pages"):
        args.fetch_pressure_data_pool_nodes = 0
        args.fetch_pressure_data_pages = int(getattr(args, "fetch_pressure_pages", 0))
        args.fetch_pressure_data_nodes_per_page = int(getattr(args, "fetch_pressure_nodes_per_page", 1))
        args.fetch_pressure_data_mode = str(getattr(args, "fetch_pressure_mode", "linear"))
        args.fetch_pressure_data_stride_nodes = int(getattr(args, "fetch_pressure_stride_nodes", 1))
        args.fetch_pressure_data_stride_lines = int(getattr(args, "fetch_pressure_stride_nodes", 1))
        args.fetch_pressure_data_stride_pages = int(getattr(args, "fetch_pressure_stride_pages", 1))
    fetch_pressure_access_count = MODULES.fetch_pressure.normalize_access_count(
        getattr(args, "fetch_pressure_access_count", 0)
    )

    attached_data_slots = {
        "hot_l1": build_attached_data_slot("hot_l1", args, args.seed ^ 0x16A3B1C5, hot_l1_size / 64, hot_l1_region_reps),
        "fetch": build_attached_data_slot("fetch", args, args.seed ^ 0x27D4EB2F, fetch_total_blocks, fetch_region_reps),
        "itlb": build_attached_data_slot("itlb", args, args.seed ^ 0x38F112D9, itlb_funcs * itlb_lines_per_page, itlb_region_reps),
        "main": build_attached_data_slot("main", args, args.seed ^ 0x49A77C63, main_total_blocks, main_region_reps),
    }
    data_pressure_slot = build_data_pressure_slot(args, args.seed ^ 0x5C6B7A89)
    data_pressure_enabled = (
        data_pressure_slot["pool_bytes"] > 0
        and data_pressure_access_count > 0
        and data_pressure_region_reps > 0
    )
    branch_pressure_slot = build_data_pressure_slot(
        argparse.Namespace(
            data_pressure_data_pool_nodes=int(getattr(args, "branch_pressure_data_pool_nodes", 0)),
            data_pressure_data_pages=int(getattr(args, "branch_pressure_data_pages", 0)),
            data_pressure_data_nodes_per_page=int(getattr(args, "branch_pressure_data_nodes_per_page", 1)),
            data_pressure_data_mode=str(getattr(args, "branch_pressure_data_mode", "linear")),
            data_pressure_data_stride_nodes=int(getattr(args, "branch_pressure_data_stride_nodes", getattr(args, "branch_pressure_data_stride_lines", 1))),
            data_pressure_data_stride_lines=int(getattr(args, "branch_pressure_data_stride_lines", 1)),
            data_pressure_data_stride_pages=int(getattr(args, "branch_pressure_data_stride_pages", 1)),
            data_pressure_access_count=branch_pressure_access_count,
            data_pressure_region_reps=branch_pressure_region_reps,
        ),
        args.seed ^ 0x6D7C8B9A,
    )
    branch_pressure_enabled = (
        branch_pressure_size > 0
        and branch_pressure_region_reps > 0
        and branch_pressure_access_count > 0
        and branch_pressure_slot["pool_bytes"] > 0
    )
    fetch_pressure_slot = build_data_pressure_slot(
        argparse.Namespace(
            data_pressure_data_pool_nodes=int(getattr(args, "fetch_pressure_data_pool_nodes", 0)),
            data_pressure_data_pages=int(getattr(args, "fetch_pressure_data_pages", 0)),
            data_pressure_data_nodes_per_page=int(getattr(args, "fetch_pressure_data_nodes_per_page", 1)),
            data_pressure_data_mode=str(getattr(args, "fetch_pressure_data_mode", "linear")),
            data_pressure_data_stride_nodes=int(getattr(args, "fetch_pressure_data_stride_nodes", getattr(args, "fetch_pressure_data_stride_lines", 1))),
            data_pressure_data_stride_lines=int(getattr(args, "fetch_pressure_data_stride_lines", 1)),
            data_pressure_data_stride_pages=int(getattr(args, "fetch_pressure_data_stride_pages", 1)),
            data_pressure_access_count=fetch_pressure_access_count,
            data_pressure_region_reps=fetch_pressure_region_reps,
        ),
        args.seed ^ 0x7E8F9A0B,
    )
    fetch_pressure_enabled = (
        fetch_pressure_total_blocks > 0
        and fetch_pressure_region_reps > 0
        and fetch_pressure_access_count > 0
        and fetch_pressure_slot["pool_bytes"] > 0
    )
    attached_data_enabled = any(
        slot["pool_bytes"] > 0 and slot["loads_per_call"] > 0
        for slot in attached_data_slots.values()
    )

    if (
        main_total_blocks == 0
        and fetch_total_blocks == 0
        and not fetch_pressure_enabled
        and hot_l1_size == 0
        and itlb_funcs == 0
        and not data_pressure_enabled
        and not branch_pressure_enabled
    ):
        raise ValueError("At least one module must be non-zero")

    main_block_align = max(64, args.block_align)
    fetch_block_align = max(64, args.fetch_block_align)
    fetch_pressure_block_align = max(64, int(getattr(args, "fetch_pressure_block_align", 64)))
    hot_l1_align = 64
    hot_l2_size = 0
    hot_l2_align = 64

    if main_layout in ("page_shuffle", "in_page_shuffle") and (4096 % main_block_align != 0):
        raise ValueError(
            f"layout={main_layout} requires block_align to divide 4096 exactly, got {main_block_align}"
        )
    if fetch_layout in ("page_shuffle", "in_page_shuffle") and (4096 % fetch_block_align != 0):
        raise ValueError(
            f"layout={fetch_layout} requires fetch_block_align to divide 4096 exactly, got {fetch_block_align}"
        )
    if fetch_pressure_layout in ("page_shuffle", "in_page_shuffle") and (4096 % fetch_pressure_block_align != 0):
        raise ValueError(
            f"layout={fetch_pressure_layout} requires fetch_pressure_block_align to divide 4096 exactly, got {fetch_pressure_block_align}"
        )

    main_direct_run_len = MODULES.block_loop.normalize_direct_run_len(main_total_blocks, args.direct_run_len)
    fetch_direct_run_len = FETCH_AMPLIFIER.normalize_direct_run_len(fetch_total_blocks, args.fetch_direct_run_len)
    fetch_pressure_direct_run_len = MODULES.fetch_pressure.normalize_direct_run_len(
        fetch_pressure_total_blocks,
        int(getattr(args, "fetch_pressure_direct_run_len", 1)),
    )
    itlb_direct_run_len = MODULES.tlb_region.normalize_direct_run_len(itlb_funcs, args.itlb_direct_run_len)

    main_physical_order = MODULES.block_loop.shuffled_block_order(
        main_total_blocks,
        main_block_align,
        args.seed,
        main_layout,
    )
    fetch_physical_order = FETCH_AMPLIFIER.shuffled_block_order(
        fetch_total_blocks,
        fetch_block_align,
        args.seed ^ 0x517CC1B7,
        fetch_layout,
    )
    fetch_pressure_physical_order = MODULES.fetch_pressure.shuffled_block_order(
        fetch_pressure_total_blocks,
        fetch_pressure_block_align,
        args.seed ^ 0x62DD1D91,
        fetch_pressure_layout,
    )
    itlb_phys_order = MODULES.tlb_region.shuffled_itlb_phys_order(itlb_funcs, args.seed ^ 0x9E3779B1)
    itlb_exec_order = MODULES.tlb_region.constrained_itlb_exec_order(itlb_phys_order, args.seed ^ 0x85EBCA77, 4)
    itlb_next_map, itlb_chain_pos_map = MODULES.tlb_region.build_chain_maps(itlb_funcs, itlb_exec_order, itlb_mode)

    arena_regions = [
        *[(slot["pool_bytes"], 4096) for slot in attached_data_slots.values()],
        (data_pressure_slot["pool_bytes"], 4096),
        (branch_pressure_slot["pool_bytes"], 4096),
        (fetch_pressure_slot["pool_bytes"], 4096),
    ]
    memory_arena_bytes = 0
    for bytes_value, align_value in arena_regions:
        if bytes_value <= 0:
            continue
        memory_arena_bytes += int(bytes_value) + int(align_value) + memory_arena_gap_bytes
    if memory_arena_bytes > 0:
        memory_arena_bytes += 4096

    hot_l1_insns = hot_l1_size // 4 if hot_l1_size > 0 else 0

    main_exec_samples = list(range(min(main_total_blocks, 8)))
    main_phys_samples = main_physical_order[: min(main_total_blocks, 8)]
    itlb_samples = itlb_exec_order[: min(itlb_funcs, 8)] if itlb_exec_order else []

    main_indirect_blocks_per_chain = MODULES.block_loop.count_indirect_blocks(main_total_blocks, main_direct_run_len)
    fetch_indirect_blocks_per_chain = FETCH_AMPLIFIER.count_indirect_blocks(fetch_total_blocks, fetch_direct_run_len)
    fetch_pressure_indirect_blocks_per_chain = MODULES.fetch_pressure.count_indirect_blocks(
        fetch_pressure_total_blocks,
        fetch_pressure_direct_run_len,
    )
    itlb_indirect_funcs_per_chain = MODULES.tlb_region.count_indirect_functions(
        itlb_funcs,
        itlb_mode,
        itlb_direct_run_len,
    )

    hot_l1_entries_per_iter = hot_l1_region_reps
    itlb_calls_per_iter = itlb_region_reps if itlb_mode == "chain" else itlb_funcs * itlb_region_reps
    main_block_entries_per_iter = main_total_blocks * main_region_reps
    fetch_block_entries_per_iter = fetch_total_blocks * fetch_region_reps
    fetch_pressure_block_entries_per_iter = fetch_pressure_total_blocks * fetch_pressure_region_reps
    attached_data_accesses_per_iter = sum(
        slot["loads_per_call"] * slot["region_reps"]
        for slot in attached_data_slots.values()
        if slot["pool_bytes"] > 0
    )

    total_frontend_units_per_iter = (
        hot_l1_entries_per_iter
        + attached_data_accesses_per_iter
        + fetch_block_entries_per_iter
        + fetch_pressure_block_entries_per_iter
        + itlb_calls_per_iter
        + main_block_entries_per_iter
        + (1 if data_pressure_enabled else 0)
        + (branch_pressure_region_reps if branch_pressure_enabled else 0)
    )

    ordered_module_loops = [
        (hot_l1_pos, "hot_l1", "CONFIG_HOT_L1_REGION_REPS", "CONFIG_HOT_L1_SIZE > 0", "run_hot_l1_once();"),
        (
            fetch_pos,
            "fetch_amplifier",
            "CONFIG_FETCH_REGION_REPS",
            "CONFIG_FETCH_TOTAL_BLOCKS > 0",
            "run_fetch_amplifier_once();",
        ),
        (
            fetch_pressure_pos,
            "fetch_pressure",
            "CONFIG_FETCH_PRESSURE_REGION_REPS",
            "CONFIG_FETCH_PRESSURE_TOTAL_BLOCKS > 0",
            "run_fetch_pressure_once();",
        ),
        (itlb_pos, "itlb", "CONFIG_ITLB_REGION_REPS", "CONFIG_ITLB_FUNCS > 0", "run_itlb_region_once();"),
        (
            main_pos,
            "block_loop",
            "CONFIG_MAIN_REGION_REPS",
            "CONFIG_MAIN_TOTAL_BLOCKS > 0",
            "run_block_loop_once();",
        ),
        (
            data_pressure_pos,
            "data_pressure",
            "CONFIG_DATA_PRESSURE_REGION_REPS",
            "CONFIG_DATA_PRESSURE_ACCESS_COUNT > 0",
            "run_data_pressure_once();",
        ),
        (
            branch_pressure_pos,
            "branch_pressure",
            "CONFIG_BRANCH_PRESSURE_REGION_REPS",
            "CONFIG_BRANCH_PRESSURE_SIZE > 0",
            "run_branch_pressure_once();",
        ),
    ]
    active_loop_names = set()
    if hot_l1_size > 0 and hot_l1_region_reps > 0:
        active_loop_names.add("hot_l1")
    if fetch_total_blocks > 0 and fetch_region_reps > 0:
        active_loop_names.add("fetch_amplifier")
    if fetch_pressure_enabled:
        active_loop_names.add("fetch_pressure")
    if itlb_funcs > 0 and itlb_region_reps > 0:
        active_loop_names.add("itlb")
    if main_total_blocks > 0 and main_region_reps > 0:
        active_loop_names.add("block_loop")
    if data_pressure_enabled:
        active_loop_names.add("data_pressure")
    if branch_pressure_enabled:
        active_loop_names.add("branch_pressure")

    ordered_module_loops = [
        item
        for item in ordered_module_loops
        if item[1] in active_loop_names
    ]

    ordered_module_loops.sort(key=lambda item: (item[0], item[1]))

    out = []
    out.append("#define _GNU_SOURCE\n")
    out.append("#include <errno.h>\n")
    out.append("#include <inttypes.h>\n")
    out.append("#include <signal.h>\n")
    out.append("#include <stdbool.h>\n")
    out.append("#include <stdint.h>\n")
    out.append("#include <stdio.h>\n")
    out.append("#include <stdlib.h>\n")
    out.append("#include <string.h>\n")
    out.append("#include <time.h>\n")
    out.append("#include <unistd.h>\n\n")
    out.append("#if defined(__linux__)\n")
    out.append("#include <sys/mman.h>\n")
    out.append("#endif\n\n")

    out.append(f"#define CONFIG_HOT_L1_SIZE {hot_l1_size}u\n")
    out.append(f"#define CONFIG_HOT_L1_INSNS {hot_l1_insns}u\n")
    out.append(f"#define CONFIG_HOT_L1_REGION_REPS {hot_l1_region_reps}u\n")
    out.append(f"#define CONFIG_HOT_L1_POS {hot_l1_pos}u\n")
    out.append(f"#define CONFIG_HOT_L1_ALIGN {hot_l1_align}u\n")

    for spec in ATTACHED_DATA_SPECS:
        slot = attached_data_slots[spec["key"]]
        key_upper = spec["key"].upper()
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_PAGE_COUNT {slot['pages']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_NODES_PER_PAGE {slot['nodes_per_page']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_NODE_COUNT {slot['node_count']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_STRIDE_LINES {slot['stride_lines']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_STRIDE_PAGES {slot['stride_pages']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_LDR_PER_UNIT {slot['ldr_per_unit']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_INSTR_UNITS {slot['instruction_units']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_INSTR_BYTES {slot['instruction_units'] * 64}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_POOL_BYTES {slot['pool_bytes']}u\n")
        out.append(f"#define CONFIG_{key_upper}_ATTACHED_REPS {slot['region_reps']}u\n")
        out.append(f'#define CONFIG_{key_upper}_ATTACHED_DATA_MODE_STR "{slot["data_mode"]}"\n')

    out.append(f"#define CONFIG_FETCH_TOTAL_BLOCKS {fetch_total_blocks}u\n")
    out.append(f"#define CONFIG_FETCH_BLOCK_ALIGN {fetch_block_align}u\n")
    out.append(f"#define CONFIG_FETCH_DIRECT_RUN_LEN {fetch_direct_run_len}u\n")
    out.append(f"#define CONFIG_FETCH_BRANCH_PAIRS_PER_BLOCK {fetch_branch_pairs_per_block}u\n")
    out.append(f"#define CONFIG_FETCH_BLOCK_SLOTS {fetch_block_slots}u\n")
    out.append(f"#define CONFIG_FETCH_REGION_REPS {fetch_region_reps}u\n")
    out.append(f"#define CONFIG_FETCH_POS {fetch_pos}u\n")
    out.append(f'#define CONFIG_FETCH_LAYOUT_STR "{fetch_layout}"\n')
    out.append(f"#define CONFIG_FETCH_PRESSURE_TOTAL_BLOCKS {fetch_pressure_total_blocks}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_BLOCK_ALIGN {fetch_pressure_block_align}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_DIRECT_RUN_LEN {fetch_pressure_direct_run_len}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_BRANCH_PAIRS_PER_BLOCK {fetch_pressure_branch_pairs_per_block}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_BLOCK_SLOTS {fetch_pressure_block_slots}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_REGION_REPS {fetch_pressure_region_reps}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_POS {fetch_pressure_pos}u\n")
    out.append(f'#define CONFIG_FETCH_PRESSURE_LAYOUT_STR "{fetch_pressure_layout}"\n')
    out.append(f"#define CONFIG_FETCH_PRESSURE_PAGE_COUNT {fetch_pressure_slot['pages']}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_NODES_PER_PAGE {fetch_pressure_slot['nodes_per_page']}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_NODE_COUNT {fetch_pressure_slot['node_count']}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_STRIDE_NODES {fetch_pressure_slot['stride_nodes']}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_STRIDE_PAGES {fetch_pressure_slot['stride_pages']}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_ACCESS_COUNT {fetch_pressure_access_count}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_POOL_BYTES {fetch_pressure_slot['pool_bytes']}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_CODE_BYTES {fetch_pressure_total_blocks * 64}u\n")
    out.append(f'#define CONFIG_FETCH_PRESSURE_DATA_MODE_STR "{fetch_pressure_slot["data_mode"]}"\n')

    out.append(f"#define CONFIG_ITLB_FUNCS {itlb_funcs}u\n")
    out.append(f"#define CONFIG_ITLB_LINES_PER_PAGE {itlb_lines_per_page}u\n")
    out.append(f"#define CONFIG_ITLB_REGION_REPS {itlb_region_reps}u\n")
    out.append("#define CONFIG_ITLB_FUNC_ALIGN 4096u\n")
    out.append(f"#define CONFIG_ITLB_DIRECT_RUN_LEN {itlb_direct_run_len}u\n")
    out.append(f"#define CONFIG_ITLB_POS {itlb_pos}u\n")
    out.append(f'#define CONFIG_ITLB_MODE_STR "{itlb_mode}"\n')

    out.append(f"#define CONFIG_DATA_PRESSURE_PAGE_COUNT {data_pressure_slot['pages']}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_NODES_PER_PAGE {data_pressure_slot['nodes_per_page']}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_NODE_COUNT {data_pressure_slot['node_count']}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_STRIDE_NODES {data_pressure_slot['stride_nodes']}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_STRIDE_PAGES {data_pressure_slot['stride_pages']}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_ACCESS_COUNT {data_pressure_access_count}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_REGION_REPS {data_pressure_region_reps}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_POS {data_pressure_pos}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_POOL_BYTES {data_pressure_slot['pool_bytes']}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_CODE_BYTES {max(0, data_pressure_access_count) * 4}u\n")
    out.append(f'#define CONFIG_DATA_PRESSURE_DATA_MODE_STR "{data_pressure_slot["data_mode"]}"\n')

    out.append(f"#define CONFIG_BRANCH_PRESSURE_SIZE {branch_pressure_size}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_BRANCH_PAIRS_PER_UNIT {branch_pressure_branch_pairs_per_unit}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_PAGE_COUNT {branch_pressure_slot['pages']}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_NODES_PER_PAGE {branch_pressure_slot['nodes_per_page']}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_NODE_COUNT {branch_pressure_slot['node_count']}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_STRIDE_NODES {branch_pressure_slot['stride_nodes']}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_STRIDE_PAGES {branch_pressure_slot['stride_pages']}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_ACCESS_COUNT {branch_pressure_access_count}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_REGION_REPS {branch_pressure_region_reps}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_POS {branch_pressure_pos}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_POOL_BYTES {branch_pressure_slot['pool_bytes']}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_CODE_BYTES {branch_pressure_size}u\n")
    out.append(f'#define CONFIG_BRANCH_PRESSURE_DATA_MODE_STR "{branch_pressure_slot["data_mode"]}"\n')

    out.append(f"#define CONFIG_MAIN_TOTAL_BLOCKS {main_total_blocks}u\n")
    out.append(f"#define CONFIG_MAIN_BLOCK_ALIGN {main_block_align}u\n")
    out.append(f"#define CONFIG_MAIN_DIRECT_RUN_LEN {main_direct_run_len}u\n")
    out.append(f"#define CONFIG_MAIN_REGION_REPS {main_region_reps}u\n")
    out.append(f"#define CONFIG_MAIN_POS {main_pos}u\n")
    out.append(f'#define CONFIG_MAIN_LAYOUT_STR "{main_layout}"\n')
    out.append(f'#define CONFIG_MEMORY_ALLOCATOR_STR "{memory_allocator}"\n')
    out.append(f'#define CONFIG_MEMORY_ADVICE_STR "{memory_advice}"\n')
    out.append(f"#define CONFIG_MEMORY_ARENA_GAP_BYTES {memory_arena_gap_bytes}ull\n")
    out.append(f"#define CONFIG_MEMORY_ARENA_HINT 0x{memory_arena_hint:x}ull\n")
    out.append(f"#define CONFIG_MEMORY_ARENA_BYTES {memory_arena_bytes}ull\n")
    out.append(f"#define CONFIG_MEMORY_PREFAULT {memory_prefault}u\n")
    out.append(f"#define CONFIG_WARMUP_ITERS {warmup_iters}ull\n")
    out.append(f"#define CONFIG_SEED {args.seed}u\n")

    out.append(f"#define CONFIG_HOT_L1_ENTRIES_PER_ITER {hot_l1_entries_per_iter}u\n")
    out.append(f"#define CONFIG_FETCH_BLOCK_ENTRIES_PER_ITER {fetch_block_entries_per_iter}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_BLOCK_ENTRIES_PER_ITER {fetch_pressure_block_entries_per_iter}u\n")
    out.append(f"#define CONFIG_ITLB_CALLS_PER_ITER {itlb_calls_per_iter}u\n")
    out.append(f"#define CONFIG_MAIN_BLOCK_ENTRIES_PER_ITER {main_block_entries_per_iter}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_ACCESS_PER_ITER {fetch_pressure_access_count * fetch_pressure_region_reps}u\n")
    out.append(f"#define CONFIG_DATA_PRESSURE_ACCESS_PER_ITER {data_pressure_access_count * data_pressure_region_reps}u\n")
    out.append(f"#define CONFIG_BRANCH_PRESSURE_ACCESS_PER_ITER {branch_pressure_access_count * branch_pressure_region_reps}u\n")
    out.append(f"#define CONFIG_TOTAL_FRONTEND_UNITS_PER_ITER {total_frontend_units_per_iter}u\n")
    out.append(f"#define CONFIG_FETCH_INDIRECT_BLOCKS_PER_CHAIN {fetch_indirect_blocks_per_chain}u\n")
    out.append(f"#define CONFIG_FETCH_PRESSURE_INDIRECT_BLOCKS_PER_CHAIN {fetch_pressure_indirect_blocks_per_chain}u\n")
    out.append(f"#define CONFIG_MAIN_INDIRECT_BLOCKS_PER_CHAIN {main_indirect_blocks_per_chain}u\n")
    out.append(f"#define CONFIG_ITLB_INDIRECT_FUNCS_PER_CHAIN {itlb_indirect_funcs_per_chain}u\n")
    out.append("#define DEFAULT_ITERS 10000ull\n\n")

    out.append(format_u32_array("kMainExecSamples", main_exec_samples))
    out.append(format_u32_array("kMainPhysicalOrder", main_physical_order))
    out.append(format_u32_array("kMainPhysSamples", main_phys_samples))
    out.append(format_u32_array("kFetchPhysicalOrder", fetch_physical_order))
    out.append(format_u32_array("kFetchPressurePhysicalOrder", fetch_pressure_physical_order))
    out.append(format_u32_array("kItlbPhysicalOrder", itlb_phys_order))
    out.append(format_u32_array("kItlbExecOrder", itlb_exec_order))
    out.append(format_u32_array("kItlbSamples", itlb_samples))
    for spec in ATTACHED_DATA_SPECS:
        slot = attached_data_slots[spec["key"]]
        symbol = "k" + "".join(part.capitalize() for part in spec["prefix"].split("_")) + "Offsets"
        out.append(format_u32_array(symbol, slot["offsets"]))
    out.append(format_u32_array("kDataPressureOffsets", data_pressure_slot["offsets"]))
    out.append(format_u32_array("kBranchPressureOffsets", branch_pressure_slot["offsets"]))
    out.append(format_u32_array("kFetchPressureOffsets", fetch_pressure_slot["offsets"]))

    for spec in ATTACHED_DATA_SPECS:
        out.append(MIXED_REGION.emit_storage(spec["prefix"], f"CONFIG_{spec['key'].upper()}_ATTACHED_POOL_BYTES"))
    out.append(MIXED_REGION.emit_storage("data_pressure", "CONFIG_DATA_PRESSURE_POOL_BYTES"))
    out.append(MIXED_REGION.emit_storage("branch_pressure", "CONFIG_BRANCH_PRESSURE_POOL_BYTES"))
    out.append(MIXED_REGION.emit_storage("fetch_pressure", "CONFIG_FETCH_PRESSURE_POOL_BYTES"))

    out.append("typedef void (*bench_func_t)(void);\n\n")
    out.append("static void *g_itlb_func_table[CONFIG_ITLB_FUNCS > 0 ? CONFIG_ITLB_FUNCS : 1u];\n")
    out.append("static void *g_fetch_table[CONFIG_FETCH_TOTAL_BLOCKS > 0 ? CONFIG_FETCH_TOTAL_BLOCKS : 1u];\n")
    out.append("static void *g_fetch_pressure_table[CONFIG_FETCH_PRESSURE_TOTAL_BLOCKS > 0 ? CONFIG_FETCH_PRESSURE_TOTAL_BLOCKS : 1u];\n")
    out.append("static void *g_main_table[CONFIG_MAIN_TOTAL_BLOCKS > 0 ? CONFIG_MAIN_TOTAL_BLOCKS : 1u];\n")
    out.append(emit_memory_region_allocator())

    out.append(
        '__attribute__((used, noinline))\n'
        'static void dispatch_fetch_indirect(uint64_t idx) {\n'
        '    ((bench_func_t)g_fetch_table[idx])();\n'
        '}\n\n'
    )
    out.append(
        '__attribute__((used, noinline))\n'
        'static void dispatch_fetch_pressure_indirect(uint64_t idx) {\n'
        '    ((bench_func_t)g_fetch_pressure_table[idx])();\n'
        '}\n\n'
    )

    out.append(
        '__attribute__((used, noinline))\n'
        'static void dispatch_main_indirect(uint64_t idx) {\n'
        '    ((bench_func_t)g_main_table[idx])();\n'
        '}\n\n'
    )

    if itlb_mode == "chain" and itlb_direct_run_len > 0:
        out.append(
            '__attribute__((used, noinline))\n'
            'static void dispatch_itlb_indirect(uint64_t idx) {\n'
            '    ((bench_func_t)g_itlb_func_table[idx])();\n'
            '}\n\n'
        )

    out.append(
        MODULES.hot_region.emit_region_function(
            "hot_l1_blob",
            hot_l1_size,
            hot_l1_align,
            hot_l1_branch_pairs_per_unit,
        )
    )
    out.append(MODULES.hot_region.emit_region_function("hot_l2_blob", hot_l2_size, hot_l2_align))
    out.append(
        MODULES.hot_region.emit_region_function(
            "branch_pressure_blob",
            branch_pressure_size,
            64,
            branch_pressure_branch_pairs_per_unit,
        )
    )
    for spec in ATTACHED_DATA_SPECS:
        key_upper = spec["key"].upper()
        symbol = "k" + "".join(part.capitalize() for part in spec["prefix"].split("_")) + "Offsets"
        out.append(
            MIXED_REGION.emit_init_function(
                spec["prefix"],
                symbol,
                f"CONFIG_{key_upper}_ATTACHED_NODE_COUNT",
            )
        )
    out.append(
        MIXED_REGION.emit_init_function(
            "data_pressure",
            "kDataPressureOffsets",
            "CONFIG_DATA_PRESSURE_NODE_COUNT",
        )
    )
    out.append(
        MIXED_REGION.emit_init_function(
            "branch_pressure",
            "kBranchPressureOffsets",
            "CONFIG_BRANCH_PRESSURE_NODE_COUNT",
        )
    )
    out.append(
        MIXED_REGION.emit_init_function(
            "fetch_pressure",
            "kFetchPressureOffsets",
            "CONFIG_FETCH_PRESSURE_NODE_COUNT",
        )
    )
    for spec in ATTACHED_DATA_SPECS:
        slot = attached_data_slots[spec["key"]]
        out.append(MIXED_REGION.emit_pointer_burst_function(spec["prefix"], slot["loads_per_call"]))
    out.append(MODULES.data_pressure.emit_pointer_burst_function("data_pressure", data_pressure_access_count))
    out.append(MODULES.branch_pressure.emit_pointer_burst_function("branch_pressure", branch_pressure_access_count))
    out.append(MODULES.fetch_pressure.emit_pointer_burst_function("fetch_pressure", fetch_pressure_access_count))

    for logical_id in fetch_physical_order:
        out.append(
            FETCH_AMPLIFIER.emit_segment_function(
                "fetch",
                logical_id,
                fetch_total_blocks,
                fetch_block_align,
                "dispatch_fetch_indirect",
                fetch_direct_run_len,
                fetch_branch_pairs_per_block,
                fetch_block_slots,
            )
        )
    for logical_id in fetch_pressure_physical_order:
        out.append(
            MODULES.fetch_pressure.emit_segment_function(
                "fetch_pressure",
                logical_id,
                fetch_pressure_total_blocks,
                fetch_pressure_block_align,
                "dispatch_fetch_pressure_indirect",
                fetch_pressure_direct_run_len,
                fetch_pressure_branch_pairs_per_block,
                fetch_pressure_block_slots,
            )
        )

    itlb_dispatcher = "dispatch_itlb_indirect" if itlb_mode == "chain" and itlb_direct_run_len > 0 else None
    for func_id in itlb_phys_order:
        out.append(
            MODULES.tlb_region.emit_function(
                "itlb",
                func_id,
                itlb_next_map[func_id],
                itlb_lines_per_page,
                itlb_mode,
                itlb_dispatcher,
                itlb_direct_run_len,
                itlb_chain_pos_map.get(func_id),
            )
        )

    out.append("__attribute__((used, noinline))\n")
    out.append("static void run_hot_l1_once(void) {\n")
    if hot_l1_size > 0:
        if attached_data_slots["hot_l1"]["pool_bytes"] > 0 and attached_data_slots["hot_l1"]["loads_per_call"] > 0:
            out.append("    hot_l1_attached_burst();\n")
        out.append("    hot_l1_blob();\n")
    out.append("}\n\n")

    out.append("__attribute__((used, noinline))\n")
    out.append("static void run_hot_l2_once(void) {\n")
    if hot_l2_size > 0:
        out.append("    hot_l2_blob();\n")
    out.append("}\n\n")

    out.append(emit_memory_layout_printer(attached_data_slots, data_pressure_slot, branch_pressure_slot, fetch_pressure_slot))
    out.append(MODULES.data_pressure.emit_runner_function("data_pressure", data_pressure_enabled))
    out.append("__attribute__((used, noinline))\n")
    out.append("static void run_branch_pressure_once(void) {\n")
    if branch_pressure_enabled:
        out.append("    branch_pressure_burst();\n")
        out.append("    branch_pressure_blob();\n")
    out.append("}\n\n")

    out.append("__attribute__((used, noinline))\n")
    out.append("static void run_fetch_amplifier_once(void) {\n")
    if fetch_total_blocks > 0:
        if attached_data_slots["fetch"]["pool_bytes"] > 0 and attached_data_slots["fetch"]["loads_per_call"] > 0:
            out.append("    fetch_attached_burst();\n")
        out.append("    ((bench_func_t)g_fetch_table[0])();\n")
    out.append("}\n\n")

    out.append("__attribute__((used, noinline))\n")
    out.append("static void run_fetch_pressure_once(void) {\n")
    if fetch_pressure_enabled:
        out.append("    fetch_pressure_burst();\n")
        out.append("    ((bench_func_t)g_fetch_pressure_table[0])();\n")
    out.append("}\n\n")

    out.append("__attribute__((used, noinline))\n")
    out.append("static void run_itlb_region_once(void) {\n")
    if itlb_funcs > 0:
        if attached_data_slots["itlb"]["pool_bytes"] > 0 and attached_data_slots["itlb"]["loads_per_call"] > 0:
            out.append("    itlb_attached_burst();\n")
        out.append("    asm volatile(\"mov x9, xzr\\n\\t\" \"mov x10, xzr\\n\\t\" ::: \"x9\", \"x10\", \"cc\", \"memory\");\n")
        if itlb_mode == "chain":
            if itlb_exec_order:
                out.append(f"    itlb_func_{itlb_exec_order[0]}();\n")
        else:
            for func_id in range(itlb_funcs):
                out.append(f"    itlb_func_{func_id}();\n")
    out.append("}\n\n")

    out.append("__attribute__((used, noinline))\n")
    out.append("static void run_block_loop_once(void) {\n")
    if main_total_blocks > 0:
        if attached_data_slots["main"]["pool_bytes"] > 0 and attached_data_slots["main"]["loads_per_call"] > 0:
            out.append("    main_attached_burst();\n")
        out.append("    ((bench_func_t)g_main_table[0])();\n")
    out.append("}\n\n")

    for logical_id in main_physical_order:
        out.append(
            MODULES.block_loop.emit_segment_function(
                "main",
                logical_id,
                main_total_blocks,
                main_block_align,
                "dispatch_main_indirect",
                main_direct_run_len,
            )
        )

    out.append("static volatile sig_atomic_t g_start = 0;\n")
    out.append("static volatile sig_atomic_t g_abort = 0;\n\n")

    out.append(
        "static void on_start(int signo) {\n"
        "    (void)signo;\n"
        "    g_start = 1;\n"
        "}\n\n"
    )
    out.append(
        "static void on_abort(int signo) {\n"
        "    (void)signo;\n"
        "    g_abort = 1;\n"
        "}\n\n"
    )
    out.append(
        "static uint64_t parse_u64(const char *text, uint64_t fallback) {\n"
        "    if (!text || !*text) return fallback;\n"
        "    errno = 0;\n"
        "    char *end = NULL;\n"
        "    unsigned long long value = strtoull(text, &end, 10);\n"
        "    if (errno != 0 || !end || *end != '\\0') {\n"
        "        return fallback;\n"
        "    }\n"
        "    return (uint64_t)value;\n"
        "}\n\n"
    )
    out.append(
        "static void wait_for_start_signal(void) {\n"
        "    sigset_t mask;\n"
        "    sigemptyset(&mask);\n"
        "    while (!g_start && !g_abort) {\n"
        "        sigsuspend(&mask);\n"
        "    }\n"
        "}\n\n"
    )

    out.append("int main(int argc, char **argv) {\n")
    out.append("    struct sigaction sa_start;\n")
    out.append("    struct sigaction sa_abort;\n")
    out.append("    sa_start.sa_handler = on_start;\n")
    out.append("    sigemptyset(&sa_start.sa_mask);\n")
    out.append("    sa_start.sa_flags = 0;\n")
    out.append("    sa_abort.sa_handler = on_abort;\n")
    out.append("    sigemptyset(&sa_abort.sa_mask);\n")
    out.append("    sa_abort.sa_flags = 0;\n")
    out.append("    sigaction(SIGUSR1, &sa_start, NULL);\n")
    out.append("    sigaction(SIGTERM, &sa_abort, NULL);\n")
    out.append("    sigaction(SIGINT, &sa_abort, NULL);\n\n")

    out.append("    uint64_t iters = DEFAULT_ITERS;\n")
    out.append("    if (argc > 1) iters = parse_u64(argv[1], iters);\n")
    out.append("    if (iters == 0) iters = 1;\n\n")

    for func_id in range(itlb_funcs):
        out.append(f"    g_itlb_func_table[{func_id}] = (void *)&itlb_func_{func_id};\n")
    if itlb_funcs == 0:
        out.append("    g_itlb_func_table[0] = NULL;\n")
    out.append("\n")

    for logical_id in range(fetch_total_blocks):
        out.append(f"    g_fetch_table[{logical_id}] = (void *)&fetch_block_{logical_id};\n")
    if fetch_total_blocks == 0:
        out.append("    g_fetch_table[0] = NULL;\n")
    out.append("\n")

    for logical_id in range(fetch_pressure_total_blocks):
        out.append(f"    g_fetch_pressure_table[{logical_id}] = (void *)&fetch_pressure_block_{logical_id};\n")
    if fetch_pressure_total_blocks == 0:
        out.append("    g_fetch_pressure_table[0] = NULL;\n")
    out.append("\n")

    for logical_id in range(main_total_blocks):
        out.append(f"    g_main_table[{logical_id}] = (void *)&main_block_{logical_id};\n")
    if main_total_blocks == 0:
        out.append("    g_main_table[0] = NULL;\n")
    out.append("\n")

    out.append(emit_memory_allocation_calls(attached_data_slots, data_pressure_slot, branch_pressure_slot, fetch_pressure_slot))
    out.append("\n")
    out.append("    print_memory_layout(iters);\n\n")

    for spec in ATTACHED_DATA_SPECS:
        slot = attached_data_slots[spec["key"]]
        if slot["pool_bytes"] > 0 and slot["loads_per_call"] > 0:
            out.append(f"    init_{spec['prefix']}_pool();\n")
    if data_pressure_enabled:
        out.append("    init_data_pressure_pool();\n")
    if branch_pressure_enabled:
        out.append("    init_branch_pressure_pool();\n")
    if fetch_pressure_enabled:
        out.append("    init_fetch_pressure_pool();\n")
    out.append("\n")

    out.append("    if (CONFIG_WARMUP_ITERS > 0u) {\n")
    out.append("        uint64_t warmup_done = 0;\n")
    out.append("        while (!g_abort && warmup_done < CONFIG_WARMUP_ITERS) {\n")
    for _, _, reps_macro, enable_macro, body in ordered_module_loops:
        out.append(emit_module_loop(reps_macro, enable_macro, body))
    out.append("            ++warmup_done;\n")
    out.append("        }\n")
    out.append("    }\n\n")

    out.append("    fflush(stdout);\n")
    out.append('    puts("PROXYBENCH_READY");\n')
    out.append("    fflush(stdout);\n")
    out.append("    wait_for_start_signal();\n")
    out.append("    struct timespec bench_start;\n")
    out.append("    struct timespec bench_end;\n")
    out.append("    clock_gettime(CLOCK_MONOTONIC, &bench_start);\n")
    out.append("    uint64_t completed_iters = 0;\n")
    out.append("    while (!g_abort && completed_iters < iters) {\n")
    for _, _, reps_macro, enable_macro, body in ordered_module_loops:
        out.append(emit_module_loop(reps_macro, enable_macro, body))

    out.append("        ++completed_iters;\n")
    out.append("    }\n\n")
    out.append("    clock_gettime(CLOCK_MONOTONIC, &bench_end);\n")
    out.append(
        "    double bench_seconds = (double)(bench_end.tv_sec - bench_start.tv_sec) + "
        "1e-9 * (double)(bench_end.tv_nsec - bench_start.tv_nsec);\n"
    )
    out.append('    printf("completed_iters=%" PRIu64 "\\n", completed_iters);\n')
    out.append('    printf("bench_seconds=%.9f\\n", bench_seconds);\n')
    out.append("    fflush(stdout);\n")
    out.append("    return g_abort ? 130 : 0;\n")
    out.append("}\n")

    return "".join(out)




def write_source(out_path, source: str) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="ascii") as handle:
        handle.write(source)


def generate_from_flat_cfg(out_path, flat_cfg) -> str:
    args = namespace_from_flat_cfg(out_path, flat_cfg)
    source = generate(args)
    write_source(out_path, source)
    return source


def main() -> None:
    args = parse_args()
    source = generate(args)
    write_source(args.out, source)


if __name__ == "__main__":
    main()
