#!/usr/bin/env python3

from typing import List, Optional


def format_u32_array(name: str, values: List[int]) -> str:
    safe_values = values if values else [0]
    chunks = []
    for start in range(0, len(safe_values), 12):
        part = ", ".join(str(v) for v in safe_values[start:start + 12])
        chunks.append(f"    {part},")
    body = "\n".join(chunks)
    return f"static const uint32_t {name}[{len(safe_values)}] = {{\n{body}\n}};\n\n"


def emit_direct_call_runner(name: str, prefix: str, count: int) -> str:
    out = [
        "__attribute__((used, noinline))\n",
        f"static void {name}(void) {{\n",
    ]
    if count > 0:
        out.append('    asm volatile("mov x9, xzr\\n\\t" "mov x10, xzr\\n\\t" ::: "x9", "x10", "cc", "memory");\n')
        for func_id in range(count):
            out.append(f"    {prefix}_{func_id}();\n")
    out.append("}\n\n")
    return "".join(out)


def emit_chain_runner(name: str, entry_symbol: Optional[str]) -> str:
    out = [
        "__attribute__((used, noinline))\n",
        f"static void {name}(void) {{\n",
    ]
    if entry_symbol is not None:
        out.append('    asm volatile("mov x9, xzr\\n\\t" "mov x10, xzr\\n\\t" ::: "x9", "x10", "cc", "memory");\n')
        out.append(f"    {entry_symbol}();\n")
    out.append("}\n\n")
    return "".join(out)


def emit_module_loop(reps_macro: str, enable_macro: str, body: str) -> str:
    return (
        f"        for (uint32_t rep = 0; rep < {reps_macro} && !g_abort; ++rep) {{\n"
        f"            if ({enable_macro}) {body}\n"
        "        }\n"
    )
