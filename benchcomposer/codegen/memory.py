from __future__ import annotations

from dataclasses import dataclass

from benchcomposer.codegen.fragments import CFragment, DataPlan
from benchcomposer.domain.benchmark import MemorySpec
from benchcomposer.domain.enums import MemoryAdvice, MemoryAllocator


@dataclass(frozen=True, slots=True)
class MemoryRegionPlan:
    instance_id: str
    symbol: str
    size_bytes: int
    alignment: int
    arena_offset: int | None


@dataclass(frozen=True, slots=True)
class MemoryLayoutPlan:
    allocator: MemoryAllocator
    regions: tuple[MemoryRegionPlan, ...]
    arena_size_bytes: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "regions", tuple(self.regions))


def _align(value: int, alignment: int) -> int:
    return (value + alignment - 1) // alignment * alignment


def build_memory_layout(
    spec: MemorySpec,
    data_plans: tuple[DataPlan, ...],
) -> MemoryLayoutPlan:
    if spec.allocator is MemoryAllocator.POSIX:
        return MemoryLayoutPlan(
            allocator=spec.allocator,
            regions=tuple(
                MemoryRegionPlan(data.instance_id, data.pool_symbol, data.pool_bytes, 4096, None)
                for data in data_plans
            ),
            arena_size_bytes=0,
        )
    offset = 0
    regions = []
    for data in data_plans:
        offset = _align(offset, 4096)
        regions.append(MemoryRegionPlan(data.instance_id, data.pool_symbol, data.pool_bytes, 4096, offset))
        offset += data.pool_bytes + spec.arena_gap_bytes
    return MemoryLayoutPlan(spec.allocator, tuple(regions), _align(offset, 4096) if regions else 0)


_ADVICE = {
    MemoryAdvice.RANDOM: "MADV_RANDOM",
    MemoryAdvice.SEQUENTIAL: "MADV_SEQUENTIAL",
    MemoryAdvice.HUGEPAGE: "MADV_HUGEPAGE",
    MemoryAdvice.NO_HUGEPAGE: "MADV_NOHUGEPAGE",
}


def emit_memory_fragment(
    spec: MemorySpec,
    layout: MemoryLayoutPlan,
    data_plans: tuple[DataPlan, ...],
) -> CFragment:
    if not layout.regions:
        return CFragment()
    includes = frozenset({"errno.h", "stddef.h", "stdint.h", "stdlib.h", "string.h", "sys/mman.h"})
    declarations = ["static void bc_log_error(const char *stage, const char *message);"]
    init: list[str] = []
    cleanup: list[str] = []
    macros = (
        "#ifndef MADV_HUGEPAGE\n#define MADV_HUGEPAGE 14\n#endif",
        "#ifndef MADV_NOHUGEPAGE\n#define MADV_NOHUGEPAGE 15\n#endif",
    )
    if layout.allocator is MemoryAllocator.POSIX:
        for region in layout.regions:
            init.append(
                f"if (posix_memalign((void **)&{region.symbol}, {region.alignment}, {region.size_bytes}) != 0) "
                "{ bc_log_error(\"memory\", \"posix_memalign failed\"); status = 2; goto cleanup; }"
            )
            init.append(f"memset({region.symbol}, 0, {region.size_bytes});")
            cleanup.append(f"free({region.symbol}); {region.symbol} = NULL;")
    else:
        declarations.append("static uint8_t *bc_memory_arena;")
        hint = "NULL" if spec.arena_hint_address is None else f"(void *)(uintptr_t){spec.arena_hint_address}ULL"
        init.append(
            f"bc_memory_arena = mmap({hint}, {layout.arena_size_bytes}, PROT_READ | PROT_WRITE, "
            "MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);"
        )
        init.append(
            "if (bc_memory_arena == MAP_FAILED) { bc_memory_arena = NULL; "
            "bc_log_error(\"memory\", \"mmap failed\"); status = 2; goto cleanup; }"
        )
        for region in layout.regions:
            assert region.arena_offset is not None
            init.append(f"{region.symbol} = bc_memory_arena + {region.arena_offset};")
            init.append(f"memset({region.symbol}, 0, {region.size_bytes});")
        cleanup.append(
            f"if (bc_memory_arena != NULL) {{ munmap(bc_memory_arena, {layout.arena_size_bytes}); bc_memory_arena = NULL; }}"
        )
    advice = _ADVICE.get(spec.advice)
    for region in layout.regions:
        if advice is not None:
            init.append(
                f"if (madvise({region.symbol}, {region.size_bytes}, {advice}) != 0) "
                "{ bc_log_error(\"memory\", \"madvise failed\"); status = 2; goto cleanup; }"
            )
        if spec.prefault:
            init.append(
                f"for (size_t bc_prefault_{region.instance_id} = 0; bc_prefault_{region.instance_id} < {region.size_bytes}; "
                f"bc_prefault_{region.instance_id} += 4096) ((volatile uint8_t *){region.symbol})[bc_prefault_{region.instance_id}] = 0;"
            )
    return CFragment(
        includes=includes,
        macros=macros,
        declarations=tuple(declarations),
        init_statements=tuple(init),
        cleanup_statements=tuple(cleanup),
    )

