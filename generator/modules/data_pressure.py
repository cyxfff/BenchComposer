from .mixed_region import MixedRegionBuilder


class DataPressureBuilder:
    @staticmethod
    def normalize_access_count(access_count: int) -> int:
        return max(0, int(access_count))

    @staticmethod
    def normalize_region_reps(region_reps: int) -> int:
        return max(0, int(region_reps))

    @staticmethod
    def emit_runner_function(prefix: str, enabled: bool) -> str:
        out = [
            "__attribute__((used, noinline))\n",
            f"static void run_{prefix}_once(void) {{\n",
        ]
        if enabled:
            out.append(f"    {prefix}_burst();\n")
        out.append("}\n\n")
        return "".join(out)

    @staticmethod
    def emit_pointer_burst_function(prefix: str, load_count: int) -> str:
        return MixedRegionBuilder.emit_pointer_burst_function(prefix, load_count)
