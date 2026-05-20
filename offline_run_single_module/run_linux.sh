#!/bin/sh
set -eu

WORKDIR="${WORKDIR:-$(CDPATH= cd -- "$(dirname "$0")" && pwd)}"
MANIFEST="${MANIFEST:-${WORKDIR}/manifest.tsv}"
LOGDIR="${LOGDIR:-${WORKDIR}/logs}"
TMPDIR="${TMPDIR:-${WORKDIR}/tmp}"

if [ -f "${WORKDIR}/run.env" ]; then
    . "${WORKDIR}/run.env"
fi

ITERS="${ITERS:-1}"
ROUNDS="${ROUNDS:-1}"
CPU_CORES="${CPU_CORES:-${CPU_CORE:-0}}"
SKIP_EXISTING="${SKIP_EXISTING:-1}"
AUTO_SCALE_ITERS="${AUTO_SCALE_ITERS:-1}"
TARGET_BENCH_SECONDS="${TARGET_BENCH_SECONDS:-0.8}"
MIN_CASE_ITERS="${MIN_CASE_ITERS:-100}"
MAX_CASE_ITERS="${MAX_CASE_ITERS:-100000}"

DEFAULT_EVENT_GROUPS="
cpu-cycles:u,instructions:u,br_retired:u,br_mis_pred:u,l1i_cache:u,l1i_cache_refill:u,l1i_tlb:u,l1i_tlb_refill:u,l2i_cache:u,l2i_cache_refill:u,l2i_tlb:u,l2i_tlb_refill:u
cpu-cycles:u,instructions:u,l1d_cache:u,l1d_cache_refill:u,l1d_tlb:u,l1d_tlb_refill:u,l2d_cache:u,l2d_cache_refill:u,l2d_tlb:u,l2d_tlb_refill:u,ll_cache:u,ll_cache_miss:u
"
EVENT_GROUPS="${EVENT_GROUPS:-${DEFAULT_EVENT_GROUPS}}"

mkdir -p "${WORKDIR}" "${LOGDIR}" "${TMPDIR}"

if ! command -v perf >/dev/null 2>&1; then
    echo "[ERROR] perf not found"
    exit 1
fi

if [ ! -f "${MANIFEST}" ]; then
    echo "[ERROR] manifest not found: ${MANIFEST}"
    exit 1
fi

abs_path() {
    path="$1"
    case "${path}" in
        /*) echo "${path}" ;;
        *) echo "${WORKDIR}/${path}" ;;
    esac
}

start_target() {
    bin="$1"
    target_log="$2"
    cpu_core="$3"
    case_iters="$4"

    : > "${target_log}"
    chmod +x "${bin}"

    if command -v taskset >/dev/null 2>&1; then
        (
            cd "${WORKDIR}"
            exec taskset -c "${cpu_core}" "${bin}" "${case_iters}" > "${target_log}" 2>&1
        ) &
    else
        echo "[WARN] taskset not found, running without CPU affinity" >> "${target_log}"
        (
            cd "${WORKDIR}"
            exec "${bin}" "${case_iters}" > "${target_log}" 2>&1
        ) &
    fi

    BPID=$!
}

wait_ready() {
    pid="$1"
    target_log="$2"
    timeout=200

    while [ "${timeout}" -gt 0 ]; do
        if ! kill -0 "${pid}" 2>/dev/null; then
            echo "[ERROR] benchmark exited before ready"
            cat "${target_log}" 2>/dev/null || true
            return 1
        fi

        if grep -q "PROXYBENCH_READY" "${target_log}" 2>/dev/null; then
            return 0
        fi

        sleep 0.05
        timeout=$((timeout - 1))
    done

    echo "[ERROR] timeout waiting for PROXYBENCH_READY"
    kill -9 "${pid}" 2>/dev/null || true
    return 1
}

extract_last_kv() {
    key="$1"
    file="$2"
    awk -F= -v target="${key}" '$1 == target { value=$2 } END { if (value != "") print value }' "${file}" 2>/dev/null
}

clamp_case_iters() {
    case_iters="$1"
    awk -v value="${case_iters}" -v min_iters="${MIN_CASE_ITERS}" '
        BEGIN {
            if (value < min_iters) value = min_iters;
            printf "%.0f\n", value;
        }
    '
}

scale_case_iters() {
    requested_iters="$1"
    completed_iters="$2"
    bench_seconds="$3"

    awk -v requested="${requested_iters}" \
        -v completed="${completed_iters}" \
        -v elapsed="${bench_seconds}" \
        -v target="${TARGET_BENCH_SECONDS}" \
        -v min_iters="${MIN_CASE_ITERS}" \
        -v max_iters="${MAX_CASE_ITERS}" '
        BEGIN {
            if (requested < 1) requested = 1;
            if (completed < 1) completed = requested;
            if (elapsed <= 0.000001) {
                scaled = max_iters;
            } else {
                scaled = int((target / elapsed) * completed + 0.5);
            }
            if (scaled < min_iters) scaled = min_iters;
            if (scaled > max_iters) scaled = max_iters;
            print scaled;
        }
    '
}

calibrate_case_iters() {
    case_id="$1"
    bin="$2"
    case_log="$3"
    cpu_core="$4"
    requested_iters="$5"

    calibration_log="${TMPDIR}/${case_id}.calibration.target.log"

    {
        echo "===== calibration ====="
        echo "requested_iters=${requested_iters}"
        echo "target_bench_seconds=${TARGET_BENCH_SECONDS}"
    } >> "${case_log}"

    start_target "${bin}" "${calibration_log}" "${cpu_core}" "${requested_iters}"

    if ! wait_ready "${BPID}" "${calibration_log}" >> "${case_log}" 2>&1; then
        cat "${calibration_log}" >> "${case_log}" 2>/dev/null || true
        echo "calibration_failed=1" >> "${case_log}"
        echo "selected_iters=$(clamp_case_iters "${requested_iters}")" >> "${case_log}"
        echo >> "${case_log}"
        SELECTED_ITERS="$(clamp_case_iters "${requested_iters}")"
        return 0
    fi

    kill -USR1 "${BPID}" 2>/dev/null || true
    wait "${BPID}" 2>/dev/null || true
    cat "${calibration_log}" >> "${case_log}" 2>/dev/null || true

    completed_iters="$(extract_last_kv completed_iters "${calibration_log}")"
    bench_seconds="$(extract_last_kv bench_seconds "${calibration_log}")"
    [ -n "${completed_iters}" ] || completed_iters="${requested_iters}"
    [ -n "${bench_seconds}" ] || bench_seconds="0"

    SELECTED_ITERS="$(scale_case_iters "${requested_iters}" "${completed_iters}" "${bench_seconds}")"

    {
        echo "calibration_requested_iters=${requested_iters}"
        echo "calibration_completed_iters=${completed_iters}"
        echo "calibration_bench_seconds=${bench_seconds}"
        echo "selected_iters=${SELECTED_ITERS}"
        echo
    } >> "${case_log}"
}

run_group() {
    case_id="$1"
    bin="$2"
    case_log="$3"
    round="$4"
    group_id="$5"
    events="$6"
    cpu_core="$7"
    case_iters="$8"

    target_log="${TMPDIR}/${case_id}.r${round}.g${group_id}.target.log"
    perf_log="${TMPDIR}/${case_id}.r${round}.g${group_id}.perf.log"

    {
        echo "===== perf group ====="
        echo "case_id=${case_id}"
        echo "round=${round}"
        echo "group_id=${group_id}"
        echo "events=${events}"
        echo "requested_iters=${case_iters}"
        echo "cpu_core=${cpu_core}"
        echo "bin=${bin}"
    } >> "${case_log}"

    : > "${perf_log}"

    start_target "${bin}" "${target_log}" "${cpu_core}" "${case_iters}"

    if ! wait_ready "${BPID}" "${target_log}" >> "${case_log}" 2>&1; then
        cat "${target_log}" >> "${case_log}" 2>/dev/null || true
        echo "===== group failed before ready =====" >> "${case_log}"
        echo >> "${case_log}"
        return 1
    fi

    pid="${BPID}"
    echo "PID is ${pid}" >> "${case_log}"

    perf stat -e "${events}" -p "${pid}" > "${perf_log}" 2>&1 &
    PERF_PID=$!

    sleep 1

    if ! kill -0 "${PERF_PID}" 2>/dev/null; then
        echo "[ERROR] perf exited before benchmark start" >> "${case_log}"
        cat "${perf_log}" >> "${case_log}" 2>/dev/null || true
        kill -TERM "${pid}" 2>/dev/null || true
        wait "${pid}" 2>/dev/null || true
        echo "===== group failed: perf exited early =====" >> "${case_log}"
        echo >> "${case_log}"
        return 1
    fi

    kill -USR1 "${pid}" 2>/dev/null || true

    wait "${PERF_PID}" || true
    cat "${perf_log}" >> "${case_log}" 2>/dev/null || true

    wait "${pid}" 2>/dev/null || true
    cat "${target_log}" >> "${case_log}" 2>/dev/null || true

    echo "===== group end =====" >> "${case_log}"
    echo >> "${case_log}"

    sleep 0.5
}

run_case() {
    case_id="$1"
    bin_path="$2"
    log_path="$3"
    cpu_core="$4"
    requested_iters="$5"

    bin="$(abs_path "${bin_path}")"
    case_log="$(abs_path "${log_path}")"
    requested_iters="$(clamp_case_iters "${requested_iters}")"

    if [ ! -f "${bin}" ]; then
        echo "[ERROR] missing binary for ${case_id}: ${bin}"
        return 1
    fi

    mkdir -p "$(dirname "${case_log}")"

    if [ "${SKIP_EXISTING}" = "1" ] && [ -s "${case_log}" ]; then
        echo "[SKIP] ${case_id} -> ${case_log}"
        return 0
    fi

    echo "[RUN] ${case_id} cpu=${cpu_core}"

    {
        echo "===== case start ====="
        echo "case_id=${case_id}"
        echo "bin=${bin}"
        echo "requested_iters=${requested_iters}"
        echo "rounds=${ROUNDS}"
        echo "cpu_core=${cpu_core}"
        echo "start_time=$(date '+%F %T')"
        echo
    } > "${case_log}"

    SELECTED_ITERS="${requested_iters}"
    if [ "${AUTO_SCALE_ITERS}" = "1" ]; then
        calibrate_case_iters "${case_id}" "${bin}" "${case_log}" "${cpu_core}" "${requested_iters}"
    else
        echo "selected_iters=${requested_iters}" >> "${case_log}"
        echo >> "${case_log}"
    fi

    round=1
    while [ "${round}" -le "${ROUNDS}" ]; do
        echo "===== round ${round}/${ROUNDS} =====" >> "${case_log}"

        group_id=0
        while IFS= read -r events; do
            [ -z "${events}" ] && continue
            group_id=$((group_id + 1))

            if ! run_group "${case_id}" "${bin}" "${case_log}" "${round}" "${group_id}" "${events}" "${cpu_core}" "${SELECTED_ITERS}"; then
                echo "[ERROR] case=${case_id} round=${round} group=${group_id}" >> "${case_log}"
                echo >> "${case_log}"
            fi
        done <<EOF
${EVENT_GROUPS}
EOF

        round=$((round + 1))
    done

    {
        echo "end_time=$(date '+%F %T')"
        echo "===== case end ====="
    } >> "${case_log}"

    echo "[DONE] ${case_id}"
}

run_manifest_worker() {
    worker_manifest="$1"
    cpu_core="$2"

    while IFS="$(printf '\t')" read -r case_id bin_path log_path case_iters; do
        case "${case_id}" in
            ""|\#*) continue ;;
            "case_id") continue ;;
        esac

        if [ -z "${log_path:-}" ]; then
            log_path="logs/${case_id}.log"
        fi
        if [ -z "${case_iters:-}" ]; then
            case_iters="${ITERS}"
        fi

        run_case "${case_id}" "${bin_path}" "${log_path}" "${cpu_core}" "${case_iters}"
    done < "${worker_manifest}"
}

CPU_CORE_LIST=$(printf '%s\n' "${CPU_CORES}" | tr ',' ' ')
set -- ${CPU_CORE_LIST}
if [ "$#" -eq 0 ]; then
    set -- 0
fi

WORKER_COUNT="$#"
SPLIT_DIR="${TMPDIR}/manifest_workers"
rm -rf "${SPLIT_DIR}"
mkdir -p "${SPLIT_DIR}"

worker_index=0
for _core in "$@"; do
    : > "${SPLIT_DIR}/worker_${worker_index}.tsv"
    worker_index=$((worker_index + 1))
done

case_index=0
while IFS="$(printf '\t')" read -r case_id bin_path log_path case_iters; do
    case "${case_id}" in
        ""|\#*) continue ;;
        "case_id") continue ;;
    esac

    if [ -z "${log_path:-}" ]; then
        log_path="logs/${case_id}.log"
    fi
    if [ -z "${case_iters:-}" ]; then
        case_iters="${ITERS}"
    fi

    worker_index=$((case_index % WORKER_COUNT))
    printf '%s\t%s\t%s\t%s\n' "${case_id}" "${bin_path}" "${log_path}" "${case_iters}" >> "${SPLIT_DIR}/worker_${worker_index}.tsv"
    case_index=$((case_index + 1))
done < "${MANIFEST}"

echo "[RUNNER] cases=${case_index} workers=${WORKER_COUNT} cpu_cores=${CPU_CORES}"

pids=""
worker_index=0
for cpu_core in "$@"; do
    worker_manifest="${SPLIT_DIR}/worker_${worker_index}.tsv"
    (
        echo "[WORKER] index=${worker_index} cpu=${cpu_core} manifest=${worker_manifest}"
        run_manifest_worker "${worker_manifest}" "${cpu_core}"
    ) &
    pids="${pids} $!"
    worker_index=$((worker_index + 1))
done

status=0
for pid in ${pids}; do
    if ! wait "${pid}"; then
        status=1
    fi
done

exit "${status}"
