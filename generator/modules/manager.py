from .block_loop import BlockLoopBuilder
from .branch_pressure import BranchPressureBuilder
from .data_pressure import DataPressureBuilder
from .fetch_pressure import FetchPressureBuilder
from .hot_region import HotRegionBuilder
from .tlb_region import TLBRegionBuilder


class SynthesisModuleManager:
    def __init__(self):
        self.cold_block_sequence = BlockLoopBuilder()
        self.block_loop = self.cold_block_sequence
        self.fetch_amplifier = BlockLoopBuilder()
        self.fetch_pressure = FetchPressureBuilder()
        self.hot_region_loop = HotRegionBuilder()
        self.hot_region = self.hot_region_loop
        self.tlb_region = TLBRegionBuilder()
        self.data_pressure = DataPressureBuilder()
        self.branch_pressure = BranchPressureBuilder()
