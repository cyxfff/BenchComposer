from __future__ import annotations

from benchcomposer.codegen.fragments import CFragment
from benchcomposer.domain.benchmark import BenchmarkSpec


def emit_execution_fragment(spec: BenchmarkSpec) -> CFragment:
    declarations = tuple(f"extern void run_{module.instance_id}_once(void);" for module in spec.modules)
    lines = ["static void run_all_modules_once(void) {"]
    for module in spec.modules:
        entry = f"run_{module.instance_id}_once"
        if module.repeat_count == 1:
            lines.append(f"    {entry}();")
        else:
            lines.append(
                f"    for (uint64_t bc_repeat_{module.instance_id} = 0; bc_repeat_{module.instance_id} < {module.repeat_count}ULL; "
                f"++bc_repeat_{module.instance_id}) {entry}();"
            )
    lines.append("}")
    return CFragment(
        includes=frozenset({"stdint.h"}),
        declarations=declarations,
        definitions=("\n".join(lines),),
    )

