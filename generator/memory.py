#!/usr/bin/env python3

import argparse

from .constants import ATTACHED_DATA_SPECS, MIXED_REGION


def build_attached_data_slot(module_key: str, args: argparse.Namespace, seed: int, instruction_units: int, region_reps: int) -> dict:
    pool_nodes = max(
        0,
        int(
            getattr(
                args,
                f"{module_key}_data_pool_nodes",
                0,
            )
            or 0
        ),
    )
    nodes_per_page = MIXED_REGION.normalize_nodes_per_page(int(getattr(args, f"{module_key}_data_nodes_per_page", 8)))
    data_mode = MIXED_REGION.normalize_data_mode(str(getattr(args, f"{module_key}_data_mode", "linear")))
    stride_nodes = MIXED_REGION.normalize_stride(
        int(
            getattr(
                args,
                f"{module_key}_data_stride_nodes",
                getattr(args, f"{module_key}_data_stride_lines", 1),
            )
        )
    )
    stride_pages = MIXED_REGION.normalize_stride(int(getattr(args, f"{module_key}_data_stride_pages", 1)))
    ldr_per_unit = MIXED_REGION.normalize_ldr_count_per_unit(int(getattr(args, f"{module_key}_fusion_ldr_per_unit", 0)))
    pages = MIXED_REGION.normalize_pages(int(getattr(args, f"{module_key}_data_pages", 0)))
    if pool_nodes > 0:
        pages = max(pages, (pool_nodes + nodes_per_page - 1) // nodes_per_page)
    else:
        pool_nodes = pages * nodes_per_page

    slot = {
        "pool_nodes": pool_nodes,
        "pages": pages,
        "nodes_per_page": nodes_per_page,
        "data_mode": data_mode,
        "stride_nodes": stride_nodes,
        "stride_lines": stride_nodes,
        "stride_pages": stride_pages,
        "ldr_per_unit": ldr_per_unit,
        "instruction_units": max(0, int(instruction_units)),
        "region_reps": max(0, int(region_reps)),
    }

    slot["loads_per_call"] = slot["instruction_units"] * ldr_per_unit
    if pages <= 0 or slot["loads_per_call"] <= 0 or slot["region_reps"] <= 0:
        slot["offsets"] = []
        slot["node_count"] = 0
        slot["pool_bytes"] = 0
        return slot

    offsets = MIXED_REGION.build_pointer_offsets(
        pages,
        nodes_per_page,
        data_mode,
        seed,
        stride_lines=stride_nodes,
        stride_pages=stride_pages,
        nodes_per_page=nodes_per_page,
        stride_nodes=stride_nodes,
    )
    slot["offsets"] = offsets
    slot["node_count"] = len(offsets)
    slot["pool_bytes"] = pages * 4096
    return slot


def build_data_pressure_slot(args: argparse.Namespace, seed: int) -> dict:
    pool_nodes = max(0, int(getattr(args, "data_pressure_data_pool_nodes", 0) or 0))
    nodes_per_page = MIXED_REGION.normalize_nodes_per_page(
        int(getattr(args, "data_pressure_data_nodes_per_page", 1) or 1)
    )
    data_mode = MIXED_REGION.normalize_data_mode(str(getattr(args, "data_pressure_data_mode", "page_stride")))
    stride_nodes = MIXED_REGION.normalize_stride(
        int(
            getattr(
                args,
                "data_pressure_data_stride_nodes",
                getattr(args, "data_pressure_data_stride_lines", 1),
            )
            or 1
        )
    )
    stride_pages = MIXED_REGION.normalize_stride(int(getattr(args, "data_pressure_data_stride_pages", 1) or 1))
    pages = MIXED_REGION.normalize_pages(int(getattr(args, "data_pressure_data_pages", 0) or 0))
    access_count = max(0, int(getattr(args, "data_pressure_access_count", 0) or 0))
    region_reps = max(0, int(getattr(args, "data_pressure_region_reps", 0) or 0))

    if pool_nodes > 0:
        pages = max(pages, (pool_nodes + nodes_per_page - 1) // nodes_per_page)
    else:
        pool_nodes = pages * nodes_per_page

    slot = {
        "pool_nodes": pool_nodes,
        "pages": pages,
        "nodes_per_page": nodes_per_page,
        "data_mode": data_mode,
        "stride_nodes": stride_nodes,
        "stride_lines": stride_nodes,
        "stride_pages": stride_pages,
        "access_count": access_count,
        "region_reps": region_reps,
        "loads_per_call": access_count,
    }

    if pages <= 0 or access_count <= 0 or region_reps <= 0:
        slot["offsets"] = []
        slot["node_count"] = 0
        slot["pool_bytes"] = 0
        return slot

    offsets = MIXED_REGION.build_pointer_offsets(
        pages,
        nodes_per_page,
        data_mode,
        seed,
        stride_lines=stride_nodes,
        stride_pages=stride_pages,
        nodes_per_page=nodes_per_page,
        stride_nodes=stride_nodes,
    )
    slot["offsets"] = offsets
    slot["node_count"] = len(offsets)
    slot["pool_bytes"] = pages * 4096
    return slot


def emit_attached_data_alloc_calls(attached_data_slots) -> str:
    calls = []
    for spec in ATTACHED_DATA_SPECS:
        slot = attached_data_slots[spec["key"]]
        if slot["pool_bytes"] <= 0:
            continue
        calls.append(
            emit_memory_allocation_call(
                spec["label"],
                f"g_{spec["prefix"]}_pool",
                f"CONFIG_{spec["key"].upper()}_ATTACHED_POOL_BYTES",
                4096,
            )
        )
    return "".join(calls)


def emit_memory_layout_printer(
    attached_data_slots,
    data_pressure_slot=None,
    branch_pressure_slot=None,
    fetch_pressure_slot=None,
) -> str:
    regions = []
    for spec in ATTACHED_DATA_SPECS:
        regions.append(
            (
                "attached-data",
                spec["label"],
                f"g_{spec["prefix"]}_pool",
                f"CONFIG_{spec["key"].upper()}_ATTACHED_POOL_BYTES",
                f"CONFIG_{spec["key"].upper()}_ATTACHED_PAGE_COUNT",
                f"CONFIG_{spec["key"].upper()}_ATTACHED_NODE_COUNT",
                f"CONFIG_{spec["key"].upper()}_ATTACHED_REPS",
            )
        )
    if data_pressure_slot is not None:
        regions.append(
            (
                "data-pressure",
                "data_pressure",
                "g_data_pressure_pool",
                "CONFIG_DATA_PRESSURE_POOL_BYTES",
                "CONFIG_DATA_PRESSURE_PAGE_COUNT",
                "CONFIG_DATA_PRESSURE_NODE_COUNT",
                "CONFIG_DATA_PRESSURE_REGION_REPS",
            )
        )
    if branch_pressure_slot is not None:
        regions.append(
            (
                "branch-pressure",
                "branch_pressure",
                "g_branch_pressure_pool",
                "CONFIG_BRANCH_PRESSURE_POOL_BYTES",
                "CONFIG_BRANCH_PRESSURE_PAGE_COUNT",
                "CONFIG_BRANCH_PRESSURE_NODE_COUNT",
                "CONFIG_BRANCH_PRESSURE_REGION_REPS",
            )
        )
    if fetch_pressure_slot is not None:
        regions.append(
            (
                "fetch-pressure",
                "fetch_pressure",
                "g_fetch_pressure_pool",
                "CONFIG_FETCH_PRESSURE_POOL_BYTES",
                "CONFIG_FETCH_PRESSURE_PAGE_COUNT",
                "CONFIG_FETCH_PRESSURE_NODE_COUNT",
                "CONFIG_FETCH_PRESSURE_REGION_REPS",
            )
        )
    entries = "".join(
        (
            f'        {{"{kind}", "{name}", {base}, (uint64_t)({bytes_macro}), '
            f"(uint64_t)({pages_macro}), (uint64_t)({nodes_macro}), (uint64_t)({reps_macro})}},\n"
        )
        for kind, name, base, bytes_macro, pages_macro, nodes_macro, reps_macro in regions
    )
    code_regions = []
    for spec in ATTACHED_DATA_SPECS:
        slot = attached_data_slots[spec["key"]]
        if slot["loads_per_call"] <= 0 or slot["pool_bytes"] <= 0:
            continue
        key_upper = spec["key"].upper()
        code_regions.append(
            (
                "attached-code",
                spec["label"],
                f"{spec["prefix"]}_burst",
                f"CONFIG_{key_upper}_ATTACHED_INSTR_BYTES",
                f"CONFIG_{key_upper}_ATTACHED_LDR_PER_UNIT",
                f"CONFIG_{key_upper}_ATTACHED_REPS",
            )
        )
    if data_pressure_slot is not None and data_pressure_slot["loads_per_call"] > 0 and data_pressure_slot["pool_bytes"] > 0:
        code_regions.append(
            (
                "data-pressure-code",
                "data_pressure",
                "data_pressure_burst",
                "CONFIG_DATA_PRESSURE_CODE_BYTES",
                "CONFIG_DATA_PRESSURE_ACCESS_COUNT",
                "CONFIG_DATA_PRESSURE_REGION_REPS",
            )
        )
    if branch_pressure_slot is not None and branch_pressure_slot["loads_per_call"] > 0 and branch_pressure_slot["pool_bytes"] > 0:
        code_regions.append(
            (
                "branch-pressure-code",
                "branch_pressure",
                "branch_pressure_burst",
                "CONFIG_BRANCH_PRESSURE_CODE_BYTES",
                "CONFIG_BRANCH_PRESSURE_ACCESS_COUNT",
                "CONFIG_BRANCH_PRESSURE_REGION_REPS",
            )
        )
    if fetch_pressure_slot is not None and fetch_pressure_slot["loads_per_call"] > 0 and fetch_pressure_slot["pool_bytes"] > 0:
        code_regions.append(
            (
                "fetch-pressure-code",
                "fetch_pressure",
                "fetch_pressure_burst",
                "CONFIG_FETCH_PRESSURE_CODE_BYTES",
                "CONFIG_FETCH_PRESSURE_ACCESS_COUNT",
                "CONFIG_FETCH_PRESSURE_REGION_REPS",
            )
        )

    code_entries = "".join(
        (
            f'        {{"{kind}", "{name}", "{entry}", (const void *)(uintptr_t)&{entry}, '
            f"(uint64_t)({bytes_macro}), "
            f"(uint64_t)(({bytes_macro}) / 64u), "
            f"(uint64_t)({ldr_macro}), (uint64_t)({reps_macro})}},\n"
        )
        for kind, name, entry, bytes_macro, ldr_macro, reps_macro in code_regions
    )
    if not code_entries:
        code_entries = '        {"code", "none", "none", NULL, 0u, 0u, 0u, 0u},\n'

    return (
        "typedef struct memory_region_info {\n"
        "    const char *kind;\n"
        "    const char *name;\n"
        "    const void *base;\n"
        "    uint64_t bytes;\n"
        "    uint64_t pages;\n"
        "    uint64_t nodes;\n"
        "    uint64_t reps;\n"
        "} memory_region_info_t;\n\n"
        "typedef struct code_region_info {\n"
        "    const char *kind;\n"
        "    const char *name;\n"
        "    const char *symbol;\n"
        "    const void *entry;\n"
        "    uint64_t payload_bytes;\n"
        "    uint64_t cache_lines;\n"
        "    uint64_t ldr_per_unit;\n"
        "    uint64_t reps;\n"
        "} code_region_info_t;\n\n"
        "static int compare_memory_region_info(const void *lhs, const void *rhs) {\n"
        "    const memory_region_info_t *left = (const memory_region_info_t *)lhs;\n"
        "    const memory_region_info_t *right = (const memory_region_info_t *)rhs;\n"
        "    uintptr_t left_addr = (uintptr_t)left->base;\n"
        "    uintptr_t right_addr = (uintptr_t)right->base;\n"
        "    return (left_addr > right_addr) - (left_addr < right_addr);\n"
        "}\n\n"
        "static int compare_code_region_info(const void *lhs, const void *rhs) {\n"
        "    const code_region_info_t *left = (const code_region_info_t *)lhs;\n"
        "    const code_region_info_t *right = (const code_region_info_t *)rhs;\n"
        "    uintptr_t left_addr = (uintptr_t)left->entry;\n"
        "    uintptr_t right_addr = (uintptr_t)right->entry;\n"
        "    return (left_addr > right_addr) - (left_addr < right_addr);\n"
        "}\n\n"
        "static void print_memory_layout(uint64_t iters) {\n"
        "    memory_region_info_t regions[] = {\n"
        f"{entries}"
        "    };\n"
        "    code_region_info_t code_regions[] = {\n"
        f"{code_entries}"
        "    };\n"
        "    const size_t region_count = sizeof(regions) / sizeof(regions[0]);\n"
        "    const size_t code_region_count = sizeof(code_regions) / sizeof(code_regions[0]);\n"
        "    qsort(regions, region_count, sizeof(regions[0]), compare_memory_region_info);\n"
        "    qsort(code_regions, code_region_count, sizeof(code_regions[0]), compare_code_region_info);\n"
        "    uint64_t total_data_bytes = 0;\n"
        "    size_t active_regions = 0;\n"
        "    uintptr_t active_start = UINTPTR_MAX;\n"
        "    uintptr_t active_end = 0u;\n"
        "    for (size_t idx = 0; idx < region_count; ++idx) {\n"
        "        if (regions[idx].bytes == 0 || regions[idx].reps == 0) continue;\n"
        "        uintptr_t start = (uintptr_t)regions[idx].base;\n"
        "        uintptr_t end = start + (uintptr_t)regions[idx].bytes;\n"
        "        if (start < active_start) active_start = start;\n"
        "        if (end > active_end) active_end = end;\n"
        "        total_data_bytes += regions[idx].bytes;\n"
        "        ++active_regions;\n"
        "    }\n"
        "    puts(\"===== memory layout =====\");\n"
        "    printf(\"iters=%\" PRIu64 \" active_data_regions=%zu total_data_bytes=%\" PRIu64 \" allocator=%s advice=%s arena_gap_bytes=%\" PRIu64 \" arena_bytes=%\" PRIu64 \" arena_hint=0x%\" PRIx64 \" prefault=%u warmup_iters=%\" PRIu64 \"\\n\",\n"
        "           iters,\n"
        "           active_regions,\n"
        "           total_data_bytes,\n"
        "           CONFIG_MEMORY_ALLOCATOR_STR,\n"
        "           CONFIG_MEMORY_ADVICE_STR,\n"
        "           (uint64_t)CONFIG_MEMORY_ARENA_GAP_BYTES,\n"
        "           (uint64_t)CONFIG_MEMORY_ARENA_BYTES,\n"
        "           (uint64_t)CONFIG_MEMORY_ARENA_HINT,\n"
        "           (unsigned)CONFIG_MEMORY_PREFAULT,\n"
        "           (uint64_t)CONFIG_WARMUP_ITERS);\n"
        "    if (strcmp(CONFIG_MEMORY_ALLOCATOR_STR, \"arena\") == 0 && active_regions > 0 && active_start != UINTPTR_MAX) {\n"
        "        printf(\"arena_span start=0x%\" PRIxPTR \" end=0x%\" PRIxPTR \" span_bytes=%\" PRIu64 \" mapped_bytes=%\" PRIu64 \"\\n\",\n"
        "               active_start,\n"
        "               active_end,\n"
        "               (uint64_t)(active_end - active_start),\n"
        "               (uint64_t)CONFIG_MEMORY_ARENA_BYTES);\n"
        "    }\n"
        "    for (size_t idx = 0; idx < region_count; ++idx) {\n"
        "        if (regions[idx].bytes == 0 || regions[idx].reps == 0) continue;\n"
        "        uintptr_t start = (uintptr_t)regions[idx].base;\n"
        "        uintptr_t end = start + (uintptr_t)regions[idx].bytes;\n"
        "        if (strcmp(CONFIG_MEMORY_ALLOCATOR_STR, \"arena\") == 0 && active_start != UINTPTR_MAX) {\n"
        "            printf(\"data_region kind=%s name=%s start=0x%\" PRIxPTR \" end=0x%\" PRIxPTR \" bytes=%\" PRIu64 \" pages=%\" PRIu64 \" nodes=%\" PRIu64 \" reps=%\" PRIu64 \" arena_off=0x%\" PRIxPTR \"\\n\",\n"
        "                   regions[idx].kind,\n"
        "                   regions[idx].name,\n"
        "                   start,\n"
        "                   end,\n"
        "                   regions[idx].bytes,\n"
        "                   regions[idx].pages,\n"
        "                   regions[idx].nodes,\n"
        "                   regions[idx].reps,\n"
        "                   (uintptr_t)(start - active_start));\n"
        "        } else {\n"
        "            printf(\"data_region kind=%s name=%s start=0x%\" PRIxPTR \" end=0x%\" PRIxPTR \" bytes=%\" PRIu64 \" pages=%\" PRIu64 \" nodes=%\" PRIu64 \" reps=%\" PRIu64 \"\\n\",\n"
        "                   regions[idx].kind,\n"
        "                   regions[idx].name,\n"
        "                   start,\n"
        "                   end,\n"
        "                   regions[idx].bytes,\n"
        "                   regions[idx].pages,\n"
        "                   regions[idx].nodes,\n"
        "                   regions[idx].reps);\n"
        "        }\n"
        "    }\n"
        "    for (size_t idx = 0; idx < code_region_count; ++idx) {\n"
        "        if (code_regions[idx].payload_bytes == 0) continue;\n"
        "        uintptr_t entry = (uintptr_t)code_regions[idx].entry;\n"
        "        uintptr_t approx_end = entry + (uintptr_t)code_regions[idx].payload_bytes;\n"
        "        printf(\"code_region kind=%s name=%s symbol=%s entry=0x%\" PRIxPTR \" approx_payload_end=0x%\" PRIxPTR \" payload_bytes=%\" PRIu64 \" cache_lines=%\" PRIu64 \" ldr_per_unit=%\" PRIu64 \" reps=%\" PRIu64 \"\\n\",\n"
        "               code_regions[idx].kind,\n"
        "               code_regions[idx].name,\n"
        "               code_regions[idx].symbol,\n"
        "               entry,\n"
        "               approx_end,\n"
        "               code_regions[idx].payload_bytes,\n"
        "               code_regions[idx].cache_lines,\n"
        "               code_regions[idx].ldr_per_unit,\n"
        "               code_regions[idx].reps);\n"
        "    }\n"
        "    fflush(stdout);\n"
        "}\n\n"
    )


def emit_memory_region_allocator() -> str:
    return (
        "static uint8_t *g_memory_arena_base = NULL;\n"
        "static uint64_t g_memory_arena_size = 0;\n"
        "static uint64_t g_memory_arena_cursor = 0;\n\n"
        "static uint64_t round_up_u64(uint64_t value, uint64_t align) {\n"
        "    if (align <= 1u) return value;\n"
        "    uint64_t rem = value % align;\n"
        "    return rem == 0u ? value : value + (align - rem);\n"
        "}\n\n"
        "static void prefault_memory_region(void *ptr, uint64_t bytes) {\n"
        "    if (!ptr || bytes == 0 || !CONFIG_MEMORY_PREFAULT) return;\n"
        "    volatile uint8_t *cursor = (volatile uint8_t *)ptr;\n"
        "    const uint64_t page_bytes = 4096u;\n"
        "    for (uint64_t off = 0; off < bytes; off += page_bytes) {\n"
        "        cursor[off] = 0;\n"
        "    }\n"
        "    cursor[bytes - 1u] = 0;\n"
        "}\n\n"
        "static void apply_memory_advice(void *ptr, uint64_t bytes, const char *name) {\n"
        "    if (!ptr || bytes == 0) return;\n"
        "#if defined(__linux__)\n"
        "    int advice = 0;\n"
        "    const uintptr_t page_bytes = 4096u;\n"
        "    uintptr_t start = ((uintptr_t)ptr) & ~(page_bytes - 1u);\n"
        "    uintptr_t end = round_up_u64((uint64_t)((uintptr_t)ptr + bytes), page_bytes);\n"
        "    size_t advise_len = (size_t)(end - start);\n"
        "    if (strcmp(CONFIG_MEMORY_ADVICE_STR, \"random\") == 0) {\n"
        "#ifdef MADV_RANDOM\n"
        "        advice = MADV_RANDOM;\n"
        "#endif\n"
        "    } else if (strcmp(CONFIG_MEMORY_ADVICE_STR, \"sequential\") == 0) {\n"
        "#ifdef MADV_SEQUENTIAL\n"
        "        advice = MADV_SEQUENTIAL;\n"
        "#endif\n"
        "    } else if (strcmp(CONFIG_MEMORY_ADVICE_STR, \"hugepage\") == 0) {\n"
        "#ifdef MADV_HUGEPAGE\n"
        "        advice = MADV_HUGEPAGE;\n"
        "#endif\n"
        "    } else if (strcmp(CONFIG_MEMORY_ADVICE_STR, \"nohugepage\") == 0) {\n"
        "#ifdef MADV_NOHUGEPAGE\n"
        "        advice = MADV_NOHUGEPAGE;\n"
        "#endif\n"
        "    }\n"
        "    if (advice != 0) {\n"
        "        int rc = madvise((void *)start, advise_len, advice);\n"
        "        if (rc != 0) {\n"
        "            fprintf(stderr, \"[WARN] madvise failed for %s advice=%s start=0x%\" PRIxPTR \" len=%zu errno=%d\\n\", name, CONFIG_MEMORY_ADVICE_STR, start, advise_len, errno);\n"
        "        }\n"
        "    }\n"
        "#else\n"
        "    (void)name;\n"
        "#endif\n"
        "}\n\n"
        "static bool ensure_memory_arena(void) {\n"
        "    if (strcmp(CONFIG_MEMORY_ALLOCATOR_STR, \"arena\") != 0) return true;\n"
        "    if (g_memory_arena_base != NULL) return true;\n"
        "#if defined(__linux__)\n"
        "    if (CONFIG_MEMORY_ARENA_BYTES == 0u) return true;\n"
        "    void *hint = CONFIG_MEMORY_ARENA_HINT == 0u ? NULL : (void *)(uintptr_t)CONFIG_MEMORY_ARENA_HINT;\n"
        "    void *base = mmap(hint, (size_t)CONFIG_MEMORY_ARENA_BYTES, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);\n"
        "    if (base == MAP_FAILED) {\n"
        "        fprintf(stderr, \"[ERROR] mmap arena failed bytes=%\" PRIu64 \" hint=0x%\" PRIx64 \" errno=%d\\n\", (uint64_t)CONFIG_MEMORY_ARENA_BYTES, (uint64_t)CONFIG_MEMORY_ARENA_HINT, errno);\n"
        "        return false;\n"
        "    }\n"
        "    g_memory_arena_base = (uint8_t *)base;\n"
        "    g_memory_arena_size = (uint64_t)CONFIG_MEMORY_ARENA_BYTES;\n"
        "    g_memory_arena_cursor = 0u;\n"
        "    return true;\n"
        "#else\n"
        "    fprintf(stderr, \"[WARN] arena allocator requested but mmap arena is only implemented on linux; falling back to posix allocator\\n\");\n"
        "    return true;\n"
        "#endif\n"
        "}\n\n"
        "static bool allocate_memory_region(void **ptr, uint64_t bytes, size_t alignment, const char *name) {\n"
        "    if (bytes == 0) return true;\n"
        "    if (bytes > (uint64_t)((size_t)-1)) {\n"
        "        fprintf(stderr, \"[ERROR] %s bytes=%\" PRIu64 \" exceeds size_t max\\n\", name, bytes);\n"
        "        return false;\n"
        "    }\n"
        "    *ptr = NULL;\n"
        "    if (strcmp(CONFIG_MEMORY_ALLOCATOR_STR, \"arena\") == 0) {\n"
        "        if (!ensure_memory_arena()) return false;\n"
        "#if defined(__linux__)\n"
        "        if (g_memory_arena_base != NULL) {\n"
        "            uint64_t offset = round_up_u64(g_memory_arena_cursor, (uint64_t)alignment);\n"
        "            if (offset + bytes > g_memory_arena_size) {\n"
        "                fprintf(stderr, \"[ERROR] arena overflow for %s need=%\" PRIu64 \" offset=%\" PRIu64 \" arena=%\" PRIu64 \"\\n\", name, bytes, offset, g_memory_arena_size);\n"
        "                return false;\n"
        "            }\n"
        "            *ptr = (void *)(g_memory_arena_base + offset);\n"
        "            g_memory_arena_cursor = offset + bytes + (uint64_t)CONFIG_MEMORY_ARENA_GAP_BYTES;\n"
        "            apply_memory_advice(*ptr, bytes, name);\n"
        "            prefault_memory_region(*ptr, bytes);\n"
        "            return true;\n"
        "        }\n"
        "#endif\n"
        "    }\n"
        "    int rc = posix_memalign(ptr, alignment, (size_t)bytes);\n"
        "    if (rc != 0 || *ptr == NULL) {\n"
        "        fprintf(stderr, \"[ERROR] failed to allocate %s bytes=%\" PRIu64 \" align=%zu rc=%d\\n\", name, bytes, alignment, rc);\n"
        "        return false;\n"
        "    }\n"
        "    apply_memory_advice(*ptr, bytes, name);\n"
        "    prefault_memory_region(*ptr, bytes);\n"
        "    return true;\n"
        "}\n\n"
    )


def emit_memory_allocation_call(name: str, symbol: str, bytes_macro: str, align: int) -> str:
    return (
        f"    if (!allocate_memory_region((void **)&{symbol}, (uint64_t)({bytes_macro}), "
        f"{align}u, \"{name}\")) return 2;\n"
    )


def emit_data_pressure_alloc_call(data_pressure_slot) -> str:
    if data_pressure_slot is None or data_pressure_slot["pool_bytes"] <= 0:
        return ""
    return emit_memory_allocation_call(
        "data_pressure",
        "g_data_pressure_pool",
        "CONFIG_DATA_PRESSURE_POOL_BYTES",
        4096,
    )


def emit_branch_pressure_alloc_call(branch_pressure_slot) -> str:
    if branch_pressure_slot is None or branch_pressure_slot["pool_bytes"] <= 0:
        return ""
    return emit_memory_allocation_call(
        "branch_pressure",
        "g_branch_pressure_pool",
        "CONFIG_BRANCH_PRESSURE_POOL_BYTES",
        4096,
    )


def emit_fetch_pressure_alloc_call(fetch_pressure_slot) -> str:
    if fetch_pressure_slot is None or fetch_pressure_slot["pool_bytes"] <= 0:
        return ""
    return emit_memory_allocation_call(
        "fetch_pressure",
        "g_fetch_pressure_pool",
        "CONFIG_FETCH_PRESSURE_POOL_BYTES",
        4096,
    )


def emit_memory_allocation_calls(
    attached_data_slots,
    data_pressure_slot=None,
    branch_pressure_slot=None,
    fetch_pressure_slot=None,
) -> str:
    return (
        emit_attached_data_alloc_calls(attached_data_slots)
        + emit_data_pressure_alloc_call(data_pressure_slot)
        + emit_branch_pressure_alloc_call(branch_pressure_slot)
        + emit_fetch_pressure_alloc_call(fetch_pressure_slot)
    )
