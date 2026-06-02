#!/usr/bin/env python3

import argparse

from .constants import MAIN_LAYOUT_CHOICES, MEMORY_ADVICE_CHOICES, MEMORY_ALLOCATOR_CHOICES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate an Android/AArch64 I-cache microbenchmark.")
    parser.add_argument("--out", required=True, help="Output C file path")

    parser.add_argument("--main-blocks", type=int, default=0, help="Number of block-loop basic blocks")
    parser.add_argument("--block-align", type=int, default=64, help="Alignment for block-loop blocks, in bytes")
    parser.add_argument(
        "--direct-run-len",
        type=int,
        default=16,
        help="Direct-branch streak length before one block-loop indirect dispatch",
    )
    parser.add_argument(
        "--main-region-reps",
        type=int,
        default=1,
        help="Block-loop replay count per outer iteration",
    )
    parser.add_argument(
        "--main-layout",
        "--layout",
        dest="main_layout",
        choices=list(MAIN_LAYOUT_CHOICES),
        default="in_page_shuffle",
        help="Physical layout policy for the block-loop module",
    )
    parser.add_argument("--main-pos", type=int, default=6, help="Execution order position of the block-loop module")

    parser.add_argument("--fetch-blocks", type=int, default=0, help="Number of fetch-amplifier basic blocks")
    parser.add_argument("--fetch-block-align", type=int, default=64, help="Alignment for fetch-amplifier blocks, in bytes")
    parser.add_argument(
        "--fetch-direct-run-len",
        type=int,
        default=1,
        help="Direct-branch streak length before one fetch-amplifier indirect dispatch",
    )
    parser.add_argument(
        "--fetch-branch-pairs-per-block",
        type=int,
        default=0,
        help="How many always-not-taken conditional branch pairs to emit in each fetch block",
    )
    parser.add_argument(
        "--fetch-block-slots",
        type=int,
        default=16,
        help="Number of 4-byte instruction slots to emit in each fetch block",
    )
    parser.add_argument(
        "--fetch-region-reps",
        type=int,
        default=0,
        help="Fetch-amplifier replay count per outer iteration",
    )
    parser.add_argument(
        "--fetch-layout",
        choices=list(MAIN_LAYOUT_CHOICES),
        default="linear",
        help="Physical layout policy for the fetch-amplifier module",
    )
    parser.add_argument("--fetch-pos", type=int, default=3, help="Execution order position of the fetch-amplifier module")

    parser.add_argument("--hot-l1-size", type=int, default=0, help="Hot L1 loop region size in bytes")
    parser.add_argument(
        "--hot-l1-branch-pairs-per-unit",
        type=int,
        default=3,
        help="How many always-not-taken conditional branch pairs to emit in each 64B hot unit",
    )
    parser.add_argument("--hot-l1-region-reps", type=int, default=0, help="Hot L1 replay count per outer iteration")
    parser.add_argument("--hot-l1-pos", type=int, default=1, help="Execution order position of the hot L1 module")

    parser.add_argument("--itlb-funcs", type=int, default=0, help="Number of 4KB-aligned code pages in the ITLB pool")
    parser.add_argument(
        "--itlb-lines-per-page",
        type=int,
        default=1,
        help="How many 64B cache lines to execute on each ITLB page",
    )
    parser.add_argument("--itlb-region-reps", type=int, default=0, help="ITLB replay count per outer iteration")
    parser.add_argument(
        "--itlb-mode",
        choices=["chain", "for"],
        default="chain",
        help="Execute the ITLB region as a chained function sequence or via a direct call loop",
    )
    parser.add_argument(
        "--itlb-direct-run-len",
        type=int,
        default=0,
        help="Direct-branch streak length before one ITLB indirect dispatch in chain mode",
    )
    parser.add_argument("--itlb-pos", type=int, default=2, help="Execution order position of the ITLB module")

    parser.add_argument("--data-pressure-pages", type=int, default=0, help="Number of data-pressure pages")
    parser.add_argument(
        "--data-pressure-nodes-per-page",
        type=int,
        default=1,
        help="Pointer nodes per data-pressure page",
    )
    parser.add_argument(
        "--data-pressure-mode",
        default="page_stride",
        help="Pointer order for data-pressure: linear, node_stride, page_stride, random, etc.",
    )
    parser.add_argument("--data-pressure-stride-nodes", type=int, default=1, help="Node stride for data-pressure")
    parser.add_argument("--data-pressure-stride-pages", type=int, default=1, help="Page stride for data-pressure")
    parser.add_argument("--data-pressure-access-count", type=int, default=0, help="Pointer loads per data-pressure call")
    parser.add_argument("--data-pressure-region-reps", type=int, default=0, help="Data-pressure replay count per outer iteration")
    parser.add_argument("--data-pressure-pos", type=int, default=5, help="Execution order position of data-pressure")

    parser.add_argument("--branch-pressure-size", type=int, default=0, help="Branch-pressure hot code size in bytes")
    parser.add_argument("--branch-pressure-branch-pairs-per-unit", type=int, default=3, help="Branch pairs per 64B unit in branch-pressure")
    parser.add_argument("--branch-pressure-pages", type=int, default=0, help="Number of branch-pressure data pages")
    parser.add_argument("--branch-pressure-nodes-per-page", type=int, default=1, help="Pointer nodes per branch-pressure page")
    parser.add_argument("--branch-pressure-mode", default="linear", help="Pointer order for branch-pressure")
    parser.add_argument("--branch-pressure-stride-nodes", type=int, default=1, help="Node stride for branch-pressure")
    parser.add_argument("--branch-pressure-stride-pages", type=int, default=1, help="Page stride for branch-pressure")
    parser.add_argument("--branch-pressure-access-count", type=int, default=0, help="Pointer loads per branch-pressure call")
    parser.add_argument("--branch-pressure-region-reps", type=int, default=0, help="Branch-pressure replay count per outer iteration")
    parser.add_argument("--branch-pressure-pos", type=int, default=6, help="Execution order position of branch-pressure")

    parser.add_argument(
        "--memory-allocator",
        choices=list(MEMORY_ALLOCATOR_CHOICES),
        default="posix",
        help="How to allocate benchmark data regions: independent posix_memalign buffers or one shared mmap arena.",
    )
    parser.add_argument(
        "--memory-advice",
        choices=list(MEMORY_ADVICE_CHOICES),
        default="default",
        help="Optional madvise hint for anonymous data regions. hugepage/nohugepage probes THP influence.",
    )
    parser.add_argument(
        "--memory-arena-gap-bytes",
        type=int,
        default=0,
        help="Padding bytes to insert between data regions when --memory-allocator=arena.",
    )
    parser.add_argument(
        "--memory-arena-hint",
        type=lambda value: int(value, 0),
        default=0,
        help="Optional virtual-address hint for the shared arena mmap, e.g. 0x4000000000.",
    )
    parser.add_argument(
        "--memory-prefault",
        type=int,
        choices=[0, 1],
        default=0,
        help="Touch each allocated page once after allocation so first-touch faults do not leak into the run.",
    )
    parser.add_argument(
        "--warmup-iters",
        type=int,
        default=0,
        help="Warmup loop iterations before PROXYBENCH_READY; not counted by perf.",
    )
    parser.add_argument("--seed", type=int, default=1337, help="Shuffle seed for the benchmark")
    return parser.parse_args()


def namespace_from_flat_cfg(out_path, flat_cfg) -> argparse.Namespace:
    cfg = dict(flat_cfg)

    def _mixed_slot_extra(slot_id):
        # canonical names first, fall back to legacy names
        return {
            "size": int(cfg.get(f"mixed_region_loop_{slot_id}_instr_size_bytes", cfg.get(f"mixed_region_loop_{slot_id}_size", 0))),
            "ldr_count_per_unit": int(cfg.get(f"mixed_region_loop_{slot_id}_fusion_ldr_per_unit", cfg.get(f"mixed_region_loop_{slot_id}_ldr_count_per_unit", 0))),
            "data_mode": str(cfg.get(f"mixed_region_loop_{slot_id}_data_mode", "linear")),
            "pool_nodes": int(cfg.get(f"mixed_region_loop_{slot_id}_data_pool_nodes", cfg.get(f"mixed_region_loop_{slot_id}_pool_nodes", 0))),
            "pages": int(cfg.get(f"mixed_region_loop_{slot_id}_data_pages", cfg.get(f"mixed_region_loop_{slot_id}_pages", 1))),
            "lines_per_page": int(cfg.get(f"mixed_region_loop_{slot_id}_data_nodes_per_page", cfg.get(f"mixed_region_loop_{slot_id}_nodes_per_page", cfg.get(f"mixed_region_loop_{slot_id}_lines_per_page", 8)))),
            "nodes_per_page": int(cfg.get(f"mixed_region_loop_{slot_id}_data_nodes_per_page", cfg.get(f"mixed_region_loop_{slot_id}_nodes_per_page", cfg.get(f"mixed_region_loop_{slot_id}_lines_per_page", 8)))),
            "stride_nodes": int(cfg.get(f"mixed_region_loop_{slot_id}_data_stride_nodes", cfg.get(f"mixed_region_loop_{slot_id}_stride_nodes", cfg.get(f"mixed_region_loop_{slot_id}_data_stride_lines", cfg.get(f"mixed_region_loop_{slot_id}_stride_lines", 1))))),
            "stride_lines": int(cfg.get(f"mixed_region_loop_{slot_id}_data_stride_lines", cfg.get(f"mixed_region_loop_{slot_id}_stride_lines", 1))),
            "stride_pages": int(cfg.get(f"mixed_region_loop_{slot_id}_data_stride_pages", cfg.get(f"mixed_region_loop_{slot_id}_stride_pages", 1))),
            "region_reps": int(cfg.get(f"mixed_region_loop_{slot_id}_region_reps", 0)),
            "pos": int(cfg.get(f"mixed_region_loop_{slot_id}_pos", 2 + slot_id)),
        }

    mixed_region_extra_slots = [_mixed_slot_extra(slot_id) for slot_id in range(1, 7)]
    return argparse.Namespace(
        out=str(out_path),
        main_blocks=int(cfg["cold_block_sequence_blocks"]),
        block_align=int(cfg["cold_block_sequence_block_align"]),
        direct_run_len=int(cfg["cold_block_sequence_direct_run_len"]),
        main_region_reps=int(cfg["cold_block_sequence_region_reps"]),
        main_layout=str(cfg["cold_block_sequence_layout"]),
        main_pos=int(cfg["cold_block_sequence_pos"]),
        main_data_pool_nodes=int(cfg.get("cold_block_sequence_data_pool_nodes", 0)),
        main_data_pages=int(cfg.get("cold_block_sequence_data_pages", 0)),
        main_data_nodes_per_page=int(cfg.get("cold_block_sequence_data_nodes_per_page", 8)),
        main_data_mode=str(cfg.get("cold_block_sequence_data_mode", "linear")),
        main_data_stride_nodes=int(cfg.get("cold_block_sequence_data_stride_nodes", cfg.get("cold_block_sequence_data_stride_lines", 1))),
        main_data_stride_lines=int(cfg.get("cold_block_sequence_data_stride_lines", 1)),
        main_data_stride_pages=int(cfg.get("cold_block_sequence_data_stride_pages", 1)),
        main_fusion_ldr_per_unit=int(cfg.get("cold_block_sequence_fusion_ldr_per_unit", 0)),
        fetch_blocks=int(cfg["fetch_amplifier_blocks"]),
        fetch_block_align=int(cfg["fetch_amplifier_block_align"]),
        fetch_direct_run_len=int(cfg["fetch_amplifier_direct_run_len"]),
        fetch_branch_pairs_per_block=int(cfg["fetch_amplifier_branch_pairs_per_block"]),
        fetch_block_slots=int(cfg.get("fetch_amplifier_block_slots", 16)),
        fetch_region_reps=int(cfg["fetch_amplifier_region_reps"]),
        fetch_layout=str(cfg["fetch_amplifier_layout"]),
        fetch_pos=int(cfg["fetch_amplifier_pos"]),
        fetch_data_pool_nodes=int(cfg.get("fetch_amplifier_data_pool_nodes", 0)),
        fetch_data_pages=int(cfg.get("fetch_amplifier_data_pages", 0)),
        fetch_data_nodes_per_page=int(cfg.get("fetch_amplifier_data_nodes_per_page", 8)),
        fetch_data_mode=str(cfg.get("fetch_amplifier_data_mode", "linear")),
        fetch_data_stride_nodes=int(cfg.get("fetch_amplifier_data_stride_nodes", cfg.get("fetch_amplifier_data_stride_lines", 1))),
        fetch_data_stride_lines=int(cfg.get("fetch_amplifier_data_stride_lines", 1)),
        fetch_data_stride_pages=int(cfg.get("fetch_amplifier_data_stride_pages", 1)),
        fetch_fusion_ldr_per_unit=int(cfg.get("fetch_amplifier_fusion_ldr_per_unit", 0)),
        fetch_pressure_blocks=int(cfg.get("fetch_pressure_blocks", 0)),
        fetch_pressure_block_align=int(cfg.get("fetch_pressure_block_align", 64)),
        fetch_pressure_direct_run_len=int(cfg.get("fetch_pressure_direct_run_len", 1)),
        fetch_pressure_branch_pairs_per_block=int(cfg.get("fetch_pressure_branch_pairs_per_block", 0)),
        fetch_pressure_block_slots=int(cfg.get("fetch_pressure_block_slots", 16)),
        fetch_pressure_data_pool_nodes=int(cfg.get("fetch_pressure_data_pool_nodes", 0)),
        fetch_pressure_data_pages=int(cfg.get("fetch_pressure_data_pages", 0)),
        fetch_pressure_data_nodes_per_page=int(cfg.get("fetch_pressure_data_nodes_per_page", 1)),
        fetch_pressure_data_mode=str(cfg.get("fetch_pressure_data_mode", "linear")),
        fetch_pressure_data_stride_nodes=int(cfg.get("fetch_pressure_data_stride_nodes", cfg.get("fetch_pressure_data_stride_lines", 1))),
        fetch_pressure_data_stride_lines=int(cfg.get("fetch_pressure_data_stride_lines", 1)),
        fetch_pressure_data_stride_pages=int(cfg.get("fetch_pressure_data_stride_pages", 1)),
        fetch_pressure_access_count=int(cfg.get("fetch_pressure_access_count", 0)),
        fetch_pressure_region_reps=int(cfg.get("fetch_pressure_region_reps", 0)),
        fetch_pressure_layout=str(cfg.get("fetch_pressure_layout", "linear")),
        fetch_pressure_pos=int(cfg.get("fetch_pressure_pos", 5)),
        hot_l1_size=int(cfg["hot_region_loop_size"]),
        hot_l1_branch_pairs_per_unit=int(cfg["hot_region_loop_branch_pairs_per_unit"]),
        hot_l1_region_reps=int(cfg["hot_region_loop_region_reps"]),
        hot_l1_pos=int(cfg["hot_region_loop_pos"]),
        hot_l1_data_pool_nodes=int(cfg.get("hot_region_loop_data_pool_nodes", 0)),
        hot_l1_data_pages=int(cfg.get("hot_region_loop_data_pages", 0)),
        hot_l1_data_nodes_per_page=int(cfg.get("hot_region_loop_data_nodes_per_page", 8)),
        hot_l1_data_mode=str(cfg.get("hot_region_loop_data_mode", "linear")),
        hot_l1_data_stride_nodes=int(cfg.get("hot_region_loop_data_stride_nodes", cfg.get("hot_region_loop_data_stride_lines", 1))),
        hot_l1_data_stride_lines=int(cfg.get("hot_region_loop_data_stride_lines", 1)),
        hot_l1_data_stride_pages=int(cfg.get("hot_region_loop_data_stride_pages", 1)),
        hot_l1_fusion_ldr_per_unit=int(cfg.get("hot_region_loop_fusion_ldr_per_unit", 0)),
        hot_l2_size=0,
        hot_l2_region_reps=0,
        hot_l2_pos=max(int(cfg["hot_region_loop_pos"]) + 1, 7),
        mixed_region_size=int(cfg.get("mixed_region_loop_instr_size_bytes", cfg.get("mixed_region_loop_size", 0))),
        mixed_region_ldr_count_per_unit=int(cfg.get("mixed_region_loop_fusion_ldr_per_unit", cfg.get("mixed_region_loop_ldr_count_per_unit", 0))),
        mixed_region_data_mode=str(cfg.get("mixed_region_loop_data_mode", "linear")),
        mixed_region_pool_nodes=int(cfg.get("mixed_region_loop_data_pool_nodes", cfg.get("mixed_region_loop_pool_nodes", 0))),
        mixed_region_pages=int(cfg.get("mixed_region_loop_data_pages", cfg.get("mixed_region_loop_pages", 1))),
        mixed_region_lines_per_page=int(cfg.get("mixed_region_loop_data_nodes_per_page", cfg.get("mixed_region_loop_lines_per_page", 8))),
        mixed_region_nodes_per_page=int(
            cfg.get("mixed_region_loop_data_nodes_per_page", cfg.get("mixed_region_loop_nodes_per_page", cfg.get("mixed_region_loop_lines_per_page", 8)))
        ),
        mixed_region_stride_nodes=int(cfg.get("mixed_region_loop_data_stride_nodes", cfg.get("mixed_region_loop_stride_nodes", cfg.get("mixed_region_loop_data_stride_lines", cfg.get("mixed_region_loop_stride_lines", 1))))),
        mixed_region_stride_lines=int(cfg.get("mixed_region_loop_data_stride_lines", cfg.get("mixed_region_loop_stride_lines", 1))),
        mixed_region_stride_pages=int(cfg.get("mixed_region_loop_data_stride_pages", cfg.get("mixed_region_loop_stride_pages", 1))),
        mixed_region_region_reps=int(cfg.get("mixed_region_loop_region_reps", 0)),
        mixed_region_pos=int(cfg.get("mixed_region_loop_pos", 2)),
        mixed_region_extra_slots=mixed_region_extra_slots,
        data_stream_size=int(cfg.get("data_stream_size", 0)),
        data_stream_stride=int(cfg.get("data_stream_stride", 64)),
        data_stream_region_reps=int(cfg.get("data_stream_region_reps", 0)),
        data_stream_pos=int(cfg.get("data_stream_pos", 5)),
        data_pointer_chase_pages=int(cfg.get("data_pointer_chase_pages", 0)),
        data_pointer_chase_lines_per_page=int(cfg.get("data_pointer_chase_lines_per_page", 1)),
        data_pointer_chase_region_reps=int(cfg.get("data_pointer_chase_region_reps", 0)),
        data_pointer_chase_pos=int(cfg.get("data_pointer_chase_pos", 6)),
        data_page_stride_pages=int(cfg.get("data_page_stride_pages", 0)),
        data_page_stride_page_stride=int(cfg.get("data_page_stride_page_stride", 1)),
        data_page_stride_line_index=int(cfg.get("data_page_stride_line_index", 0)),
        data_page_stride_region_reps=int(cfg.get("data_page_stride_region_reps", 0)),
        data_page_stride_pos=int(cfg.get("data_page_stride_pos", 7)),
        data_indirect_gather_pages=int(cfg.get("data_indirect_gather_pages", 0)),
        data_indirect_gather_lines_per_page=int(cfg.get("data_indirect_gather_lines_per_page", 1)),
        data_indirect_gather_index_stride=int(cfg.get("data_indirect_gather_index_stride", 1)),
        data_indirect_gather_region_reps=int(cfg.get("data_indirect_gather_region_reps", 0)),
        data_indirect_gather_pos=int(cfg.get("data_indirect_gather_pos", 8)),
        data_hot_stride_access_count=int(cfg.get("data_hot_stride_access_count", 0)),
        data_hot_stride_stride=int(cfg.get("data_hot_stride_stride", 4)),
        data_hot_stride_region_reps=int(cfg.get("data_hot_stride_region_reps", 0)),
        data_hot_stride_pos=int(cfg.get("data_hot_stride_pos", 9)),
        data_cold_stride_access_count=int(cfg.get("data_cold_stride_access_count", 0)),
        data_cold_stride_stride=int(cfg.get("data_cold_stride_stride", 256)),
        data_cold_stride_region_reps=int(cfg.get("data_cold_stride_region_reps", 0)),
        data_cold_stride_pos=int(cfg.get("data_cold_stride_pos", 10)),
        data_tlb_indirect_pages=int(cfg.get("data_tlb_indirect_pages", 0)),
        data_tlb_indirect_line_index=int(cfg.get("data_tlb_indirect_line_index", 0)),
        data_tlb_indirect_region_reps=int(cfg.get("data_tlb_indirect_region_reps", 0)),
        data_tlb_indirect_pos=int(cfg.get("data_tlb_indirect_pos", 11)),
        itlb_funcs=int(cfg["itlb_funcs"]),
        itlb_lines_per_page=int(cfg["itlb_lines_per_page"]),
        itlb_region_reps=int(cfg["itlb_region_reps"]),
        itlb_mode=str(cfg["itlb_mode"]),
        itlb_direct_run_len=int(cfg["itlb_direct_run_len"]),
        itlb_pos=int(cfg["itlb_pos"]),
        itlb_data_pool_nodes=int(cfg.get("itlb_data_pool_nodes", 0)),
        itlb_data_pages=int(cfg.get("itlb_data_pages", 0)),
        itlb_data_nodes_per_page=int(cfg.get("itlb_data_nodes_per_page", 8)),
        itlb_data_mode=str(cfg.get("itlb_data_mode", "linear")),
        itlb_data_stride_nodes=int(cfg.get("itlb_data_stride_nodes", cfg.get("itlb_data_stride_lines", 1))),
        itlb_data_stride_lines=int(cfg.get("itlb_data_stride_lines", 1)),
        itlb_data_stride_pages=int(cfg.get("itlb_data_stride_pages", 1)),
        itlb_fusion_ldr_per_unit=int(cfg.get("itlb_fusion_ldr_per_unit", 0)),
        data_pressure_data_pool_nodes=int(cfg.get("data_pressure_data_pool_nodes", 0)),
        data_pressure_data_pages=int(cfg.get("data_pressure_data_pages", 0)),
        data_pressure_data_nodes_per_page=int(cfg.get("data_pressure_data_nodes_per_page", 1)),
        data_pressure_data_mode=str(cfg.get("data_pressure_data_mode", "page_stride")),
        data_pressure_data_stride_nodes=int(cfg.get("data_pressure_data_stride_nodes", cfg.get("data_pressure_data_stride_lines", 1))),
        data_pressure_data_stride_lines=int(cfg.get("data_pressure_data_stride_lines", 1)),
        data_pressure_data_stride_pages=int(cfg.get("data_pressure_data_stride_pages", 1)),
        data_pressure_access_count=int(cfg.get("data_pressure_access_count", 0)),
        data_pressure_region_reps=int(cfg.get("data_pressure_region_reps", 0)),
        data_pressure_pos=int(cfg.get("data_pressure_pos", 6)),
        branch_pressure_size=int(cfg.get("branch_pressure_size", 0)),
        branch_pressure_branch_pairs_per_unit=int(cfg.get("branch_pressure_branch_pairs_per_unit", 3)),
        branch_pressure_data_pool_nodes=int(cfg.get("branch_pressure_data_pool_nodes", 0)),
        branch_pressure_data_pages=int(cfg.get("branch_pressure_data_pages", 0)),
        branch_pressure_data_nodes_per_page=int(cfg.get("branch_pressure_data_nodes_per_page", 1)),
        branch_pressure_data_mode=str(cfg.get("branch_pressure_data_mode", "linear")),
        branch_pressure_data_stride_nodes=int(cfg.get("branch_pressure_data_stride_nodes", cfg.get("branch_pressure_data_stride_lines", 1))),
        branch_pressure_data_stride_lines=int(cfg.get("branch_pressure_data_stride_lines", 1)),
        branch_pressure_data_stride_pages=int(cfg.get("branch_pressure_data_stride_pages", 1)),
        branch_pressure_access_count=int(cfg.get("branch_pressure_access_count", 0)),
        branch_pressure_region_reps=int(cfg.get("branch_pressure_region_reps", 0)),
        branch_pressure_pos=int(cfg.get("branch_pressure_pos", 7)),
        call_ret_funcs=int(cfg.get("call_ret_funcs", 0)),
        call_ret_lines_per_func=int(cfg.get("call_ret_lines_per_func", 1)),
        call_ret_region_reps=int(cfg.get("call_ret_region_reps", 0)),
        call_ret_pos=int(cfg.get("call_ret_pos", 4)),
        plt_stub_funcs=int(cfg.get("plt_stub_funcs", 0)),
        plt_stub_region_reps=int(cfg.get("plt_stub_region_reps", 0)),
        plt_stub_pos=int(cfg.get("plt_stub_pos", 5)),
        indirect_target_count=int(cfg.get("indirect_target_count", 0)),
        indirect_target_block_align=int(cfg.get("indirect_target_block_align", 64)),
        indirect_target_region_reps=int(cfg.get("indirect_target_region_reps", 0)),
        indirect_target_pos=int(cfg.get("indirect_target_pos", 6)),
        memory_allocator=str(cfg.get("memory_allocator", "posix")),
        memory_advice=str(cfg.get("memory_advice", "default")),
        memory_arena_gap_bytes=int(cfg.get("memory_arena_gap_bytes", 0)),
        memory_arena_hint=int(cfg.get("memory_arena_hint", 0)),
        memory_prefault=int(cfg.get("memory_prefault", 0)),
        warmup_iters=int(cfg.get("warmup_iters", 0)),
        seed=int(cfg["seed"]),
    )
