#!/usr/bin/env python3

if __package__ in (None, ""):
    import sys
    from pathlib import Path

    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    from generator.modules.manager import SynthesisModuleManager
    from generator.modules.mixed_region import MixedRegionBuilder
else:
    try:
        from .modules.manager import SynthesisModuleManager
        from .modules.mixed_region import MixedRegionBuilder
    except ImportError:
        from generator.modules.manager import SynthesisModuleManager
        from generator.modules.mixed_region import MixedRegionBuilder


MODULES = SynthesisModuleManager()
FETCH_AMPLIFIER = MODULES.fetch_amplifier
MIXED_REGION = MixedRegionBuilder()

MAIN_LAYOUT_CHOICES = ("linear", "page_shuffle", "in_page_shuffle", "full_shuffle")
ATTACHED_DATA_SPECS = (
    {"key": "hot_l1", "label": "hot_region_loop", "prefix": "hot_l1_attached", "seed": 0x16A3B1C5},
    {"key": "fetch", "label": "fetch_amplifier", "prefix": "fetch_attached", "seed": 0x27D4EB2F},
    {"key": "itlb", "label": "itlb", "prefix": "itlb_attached", "seed": 0x38F112D9},
    {"key": "main", "label": "cold_block_sequence", "prefix": "main_attached", "seed": 0x49A77C63},
)

MEMORY_ALLOCATOR_CHOICES = ("posix", "arena")
MEMORY_ADVICE_CHOICES = ("default", "random", "sequential", "hugepage", "nohugepage")
