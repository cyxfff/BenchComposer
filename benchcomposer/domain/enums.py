from enum import Enum


class InstructionFamily(str, Enum):
    HOT_LOOP = "hot_loop"
    BLOCK_CHAIN = "block_chain"
    ITLB_WALK = "itlb_walk"
    DATA_ACCESS_LOOP = "data_access_loop"


class BlockLayout(str, Enum):
    LINEAR = "linear"
    IN_PAGE_SHUFFLE = "in_page_shuffle"
    PAGE_SHUFFLE = "page_shuffle"
    FULL_SHUFFLE = "full_shuffle"


class ItlbMode(str, Enum):
    CHAIN = "chain"
    FOR_CALL = "for_call"


class MemoryAllocator(str, Enum):
    POSIX = "posix"
    ARENA = "arena"


class MemoryAdvice(str, Enum):
    DEFAULT = "default"
    RANDOM = "random"
    SEQUENTIAL = "sequential"
    HUGEPAGE = "hugepage"
    NO_HUGEPAGE = "nohugepage"


class TargetKind(str, Enum):
    LOCAL = "local"
    HDC = "hdc"


class CollectorKind(str, Enum):
    PERF = "perf"
    HIPERF = "hiperf"


class ItemStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
