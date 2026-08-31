from __future__ import annotations

from benchcomposer.codegen.fragments import CFragment
from benchcomposer.codegen.memory import MemoryLayoutPlan
from benchcomposer.domain.benchmark import BenchmarkSpec


def _c_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def emit_runtime_fragment(
    spec: BenchmarkSpec,
    memory_layout: MemoryLayoutPlan,
    *,
    init_statements: tuple[str, ...],
    cleanup_statements: tuple[str, ...],
) -> CFragment:
    benchmark_id = _c_string(spec.benchmark_id)
    memory_lines = [
        f'    fprintf(stderr, "BCLOG {{\\\"schema_version\\\":1,\\\"type\\\":\\\"memory_region\\\",\\\"benchmark_id\\\":\\\"{benchmark_id}\\\",\\\"instance_id\\\":\\\"{_c_string(region.instance_id)}\\\",\\\"address\\\":%" PRIuPTR ",\\\"size_bytes\\\":{region.size_bytes}}}\\n", (uintptr_t){region.symbol});\n    fflush(stderr);'
        for region in memory_layout.regions
    ]
    init_lines = [f"    {statement}" for statement in init_statements]
    cleanup_lines = [f"    {statement}" for statement in reversed(cleanup_statements)]
    definition = f"""static volatile sig_atomic_t start_requested = 0;
static volatile sig_atomic_t abort_requested = 0;

static void bc_signal_handler(int signal_number) {{
    if (signal_number == SIGUSR1) start_requested = 1;
    if (signal_number == SIGTERM || signal_number == SIGINT) abort_requested = 1;
}}

static void bc_log_error(const char *stage, const char *message) {{
    fprintf(stderr, "BCLOG {{\\\"schema_version\\\":1,\\\"type\\\":\\\"error\\\",\\\"benchmark_id\\\":\\\"{benchmark_id}\\\",\\\"stage\\\":\\\"%s\\\",\\\"message\\\":\\\"%s\\\"}}\\n", stage, message);
    fflush(stderr);
}}

static uint64_t bc_parse_u64(const char *text, uint64_t fallback, int allow_zero) {{
    if (text == NULL || *text == '\\0') return fallback;
    errno = 0;
    char *end = NULL;
    unsigned long long value = strtoull(text, &end, 10);
    if (errno != 0 || end == text || *end != '\\0' || (!allow_zero && value == 0)) return fallback;
    return (uint64_t)value;
}}

int main(int argc, char **argv) {{
    int status = 0;
    uint64_t completed_iterations = 0;
    struct sigaction action;
    memset(&action, 0, sizeof(action));
    action.sa_handler = bc_signal_handler;
    sigemptyset(&action.sa_mask);
    if (sigaction(SIGUSR1, &action, NULL) != 0 || sigaction(SIGTERM, &action, NULL) != 0 || sigaction(SIGINT, &action, NULL) != 0) {{
        bc_log_error("signal", "sigaction failed");
        return 2;
    }}
    sigset_t blocked, previous;
    sigemptyset(&blocked);
    sigaddset(&blocked, SIGUSR1);
    sigaddset(&blocked, SIGTERM);
    sigaddset(&blocked, SIGINT);
    if (sigprocmask(SIG_BLOCK, &blocked, &previous) != 0) {{
        bc_log_error("signal", "sigprocmask failed");
        return 2;
    }}
    const uint64_t iterations = bc_parse_u64(argc > 1 ? argv[1] : NULL, {spec.execution.default_iterations}ULL, 0);
    const uint64_t warmup_iterations = bc_parse_u64(argc > 2 ? argv[2] : NULL, {spec.execution.warmup_iterations}ULL, 1);
{chr(10).join(init_lines)}
{chr(10).join(memory_lines)}
    for (uint64_t i = 0; i < warmup_iterations && !abort_requested; ++i) run_all_modules_once();
    fprintf(stderr, "BCLOG {{\\\"schema_version\\\":1,\\\"type\\\":\\\"ready\\\",\\\"benchmark_id\\\":\\\"{benchmark_id}\\\",\\\"pid\\\":%ld}}\\n", (long)getpid());
    fflush(stderr);
    while (!start_requested && !abort_requested) sigsuspend(&previous);
    if (abort_requested) {{ status = 3; goto cleanup; }}
    fprintf(stderr, "BCLOG {{\\\"schema_version\\\":1,\\\"type\\\":\\\"started\\\",\\\"benchmark_id\\\":\\\"{benchmark_id}\\\",\\\"requested_iterations\\\":%" PRIu64 ",\\\"warmup_iterations\\\":%" PRIu64 "}}\\n", iterations, warmup_iterations);
    fflush(stderr);
    struct timespec begin, end;
    clock_gettime(CLOCK_MONOTONIC, &begin);
    for (; completed_iterations < iterations && !abort_requested; ++completed_iterations) run_all_modules_once();
    clock_gettime(CLOCK_MONOTONIC, &end);
    const double seconds = (double)(end.tv_sec - begin.tv_sec) + (double)(end.tv_nsec - begin.tv_nsec) / 1000000000.0;
    fprintf(stderr, "BCLOG {{\\\"schema_version\\\":1,\\\"type\\\":\\\"completed\\\",\\\"benchmark_id\\\":\\\"{benchmark_id}\\\",\\\"completed_iterations\\\":%" PRIu64 ",\\\"bench_seconds\\\":%.9f}}\\n", completed_iterations, seconds);
    fflush(stderr);
    if (abort_requested) status = 3;
cleanup:
{chr(10).join(cleanup_lines)}
    sigprocmask(SIG_SETMASK, &previous, NULL);
    return status;
}}"""
    return CFragment(
        includes=frozenset({"errno.h", "inttypes.h", "signal.h", "stdint.h", "stdio.h", "stdlib.h", "string.h", "time.h", "unistd.h"}),
        definitions=(definition,),
    )
