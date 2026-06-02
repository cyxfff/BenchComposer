from .data_pressure import DataPressureBuilder


class BranchPressureBuilder(DataPressureBuilder):
    @staticmethod
    def normalize_size(size: int) -> int:
        return max(0, int(size))
