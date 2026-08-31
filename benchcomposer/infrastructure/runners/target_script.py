from __future__ import annotations

from benchcomposer.config.models import HdcTargetProfile


def render_target_run_script(profile: HdcTargetProfile) -> str:
    return f"""#!/bin/sh
set -u

COLLECTOR_COMMAND='{profile.collector_command}'
TASKSET_COMMAND='{profile.taskset_command}'
CHECKSUM_COMMAND='{profile.checksum_command}'
TIMEOUT_COMMAND='{profile.timeout_command}'
GRACE_SECONDS='{profile.collector_start_grace_seconds}'

manifest=${{1:-manifest.tsv}}
groups=${{2:-event_groups.tsv}}
overall=0
tab=$(printf '\t')

append_file() {{
    input=$1
    output=$2
    if [ -f "$input" ]; then
        while IFS= read -r line || [ -n "$line" ]; do printf '%s\n' "$line" >> "$output"; done < "$input"
    fi
}}

run_case() {{
    artifact_key=$1; case_id=$2; binary=$3; log=$4; checksum_file=$5
    iterations=$6; warmup=$7; rounds=$8; core=$9; timeout_seconds=${{10}}
    tmp="${{log}}.tmp"
    : > "$tmp"
    printf 'BenchComposer artifact_key=%s case_id=%s\n' "$artifact_key" "$case_id" >> "$tmp"
    case_status=0
    round=1
    while [ "$round" -le "$rounds" ]; do
        while IFS="$tab" read -r group_index comma_events json_events; do
            [ "$group_index" = "group" ] && continue
            work="${{log}}.work.${{round}}.${{group_index}}"
            mkdir -p "$work"
            "$TASKSET_COMMAND" -c "$core" "$binary" "$iterations" "$warmup" > "$work/benchmark.stdout" 2> "$work/benchmark.stderr" &
            benchmark_pid=$!
            (
                sleep "$timeout_seconds"
                kill -TERM "$benchmark_pid" 2>/dev/null || true
                sleep 2
                kill -KILL "$benchmark_pid" 2>/dev/null || true
            ) &
            watchdog_pid=$!
            ready=0
            while kill -0 "$benchmark_pid" 2>/dev/null; do
                if grep -q '\"type\":\"ready\"' "$work/benchmark.stderr" 2>/dev/null; then ready=1; break; fi
                sleep 0.01
            done
            if [ "$ready" -ne 1 ]; then
                case_status=1
                collector_exit=127
            else
                "$TIMEOUT_COMMAND" "$timeout_seconds" "$COLLECTOR_COMMAND" stat -e "$comma_events" -p "$benchmark_pid" > "$work/collector.stdout" 2> "$work/collector.stderr" &
                collector_pid=$!
                sleep "$GRACE_SECONDS"
                if ! kill -0 "$collector_pid" 2>/dev/null; then
                    case_status=1
                else
                    kill -USR1 "$benchmark_pid"
                fi
                wait "$collector_pid"; collector_exit=$?
            fi
            wait "$benchmark_pid"; benchmark_exit=$?
            kill "$watchdog_pid" 2>/dev/null || true
            wait "$watchdog_pid" 2>/dev/null || true
            printf 'BCPERF {{"schema_version":1,"type":"group_start","round":%s,"group":%s,"events":%s}}\n' "$round" "$group_index" "$json_events" >> "$tmp"
            append_file "$work/benchmark.stdout" "$tmp"
            append_file "$work/benchmark.stderr" "$tmp"
            append_file "$work/collector.stdout" "$tmp"
            append_file "$work/collector.stderr" "$tmp"
            printf 'BCPERF {{"schema_version":1,"type":"group_end","round":%s,"group":%s,"benchmark_exit":%s,"collector_exit":%s}}\n' "$round" "$group_index" "$benchmark_exit" "$collector_exit" >> "$tmp"
            if [ "$benchmark_exit" -ne 0 ] || [ "$collector_exit" -ne 0 ]; then case_status=1; fi
        done < "$groups"
        round=$((round + 1))
    done
    mv "$tmp" "$log"
    log_name=${{log##*/}}
    log_directory=${{log%/*}}
    if [ "$log_directory" = "$log" ]; then log_directory=.; fi
    (cd "$log_directory" && "$CHECKSUM_COMMAND" "$log_name") > "${{checksum_file}}.tmp"
    mv "${{checksum_file}}.tmp" "$checksum_file"
    return "$case_status"
}}

worker_status_dir=.benchcomposer_worker_status.$$
mkdir -p "$worker_status_dir"

run_worker() {{
    assigned_core=$1
    worker_status=0
    while IFS="$tab" read -r artifact_key case_id binary log checksum_file iterations warmup rounds cpu_core timeout_seconds; do
        [ "$artifact_key" = "artifact_key" ] && continue
        [ "$cpu_core" = "$assigned_core" ] || continue
        mkdir -p "$(dirname "$log")" "$(dirname "$checksum_file")"
        if ! run_case "$artifact_key" "$case_id" "$binary" "$log" "$checksum_file" "$iterations" "$warmup" "$rounds" "$cpu_core" "$timeout_seconds"; then worker_status=1; fi
    done < "$manifest"
    printf '%s\n' "$worker_status" > "$worker_status_dir/core_${{assigned_core}}.status"
}}

while IFS="$tab" read -r artifact_key case_id binary log checksum_file iterations warmup rounds cpu_core timeout_seconds; do
    [ "$artifact_key" = "artifact_key" ] && continue
    marker="$worker_status_dir/core_${{cpu_core}}.started"
    if [ ! -f "$marker" ]; then
        : > "$marker"
        run_worker "$cpu_core" &
    fi
done < "$manifest"
wait
for worker_status in "$worker_status_dir"/*.status; do
    [ -f "$worker_status" ] || continue
    IFS= read -r status < "$worker_status"
    if [ "$status" -ne 0 ]; then overall=1; fi
done
rm -f "$worker_status_dir"/*.started "$worker_status_dir"/*.status
rmdir "$worker_status_dir"
exit "$overall"
"""
