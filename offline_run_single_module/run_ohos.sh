#!/bin/sh
set -eu

# Offline multi-binary OHOS/hiperf runner.
# Directory layout:
#   run.sh
#   manifest.tsv
#   bin/<case_id>
#   logs/<case_id>.log
#   tmp/

WORKDIR="${WORKDIR:-/data/local/tmp/offline_run_single_module}"
MANIFEST="${MANIFEST:-${WORKDIR}/manifest.tsv}"
LOGDIR="${LOGDIR:-${WORKDIR}/logs}"
TMPDIR="${TMPDIR:-${WORKDIR}/tmp}"

if [ -f "${WORKDIR}/run.env" ]; then
    . "${WORKDIR}/run.env"
fi

ITERS="${ITERS:-1000}"
ROUNDS="${ROUNDS:-1}"
CPU_MASK="${CPU_MASK:-}"
SKIP_EXISTING="${SKIP_EXISTING:-1}"

DEFAULT_EVENT_GROUPS="
raw-cpu-cycles:u,raw-instruction-retired:u,raw-br-mis-pred:u,raw-br-retired:u
raw-instruction-retired:u,raw-l1-icache:u,raw-l1-icache-refill:u,raw-l2-icache:u,raw-l2-icache-refill:u
raw-instruction-retired:u,raw-l1-itlb:u,raw-l1-itlb-refill:u,raw-l2-itlb:u,raw-l2-itlb-refill:u
"
EVENT_GROUPS="${EVENT_GROUPS:-${DEFAULT_EVENT_GROUPS}}"

mkdir -p "${WORKDIR}" "${LOGDIR}" "${TMPDIR}"

if ! command -v hiperf >/dev/null 2>&1; then
    echo "[ERROR] hiperf not found"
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

    : > "${target_log}"
    chmod +x "${bin}"

    if [ -n "${CPU_MASK}" ] && command -v taskset >/dev/null 2>&1; then
        (
            cd "${WORKDIR}"
            exec taskset "${CPU_MASK}" "${bin}" "${ITERS}" > "${target_log}" 2>&1
        ) &
    else
        if [ -n "${CPU_MASK}" ]; then
            echo "[WARN] taskset not found, running without CPU affinity" >> "${target_log}"
        fi
        (
            cd "${WORKDIR}"
            exec "${bin}" "${ITERS}" > "${target_log}" 2>&1
        ) &
    fi

    LAUNCH_PID=$!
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

start_hiperf() {
    events="$1"
    pid="$2"
    perf_log="$3"

    : > "${perf_log}"

    OLD_IFS="$IFS"
    IFS=','
    set -- stat
    for ev in ${events}; do
        set -- "$@" -e "$ev"
    done
    IFS="$OLD_IFS"

    set -- "$@" -p "${pid}"
    hiperf "$@" > "${perf_log}" 2>&1 &
    PERF_PID=$!
}

run_group() {
    case_id="$1"
    bin="$2"
    case_log="$3"
    round="$4"
    group_id="$5"
    events="$6"

    target_log="${TMPDIR}/${case_id}.r${round}.g${group_id}.target.log"
    perf_log="${TMPDIR}/${case_id}.r${round}.g${group_id}.perf.log"

    {
        echo "===== perf group ====="
        echo "case_id=${case_id}"
        echo "round=${round}"
        echo "group_id=${group_id}"
        echo "events=${events}"
        echo "iters=${ITERS}"
        echo "cpu_mask=${CPU_MASK:-<none>}"
        echo "bin=${bin}"
    } >> "${case_log}"

    start_target "${bin}" "${target_log}"

    if ! wait_ready "${LAUNCH_PID}" "${target_log}" >> "${case_log}" 2>&1; then
        cat "${target_log}" >> "${case_log}" 2>/dev/null || true
        echo "===== group failed before ready =====" >> "${case_log}"
        echo >> "${case_log}"
        return 1
    fi

    pid="${LAUNCH_PID}"
    echo "PID is ${pid}" >> "${case_log}"

    start_hiperf "${events}" "${pid}" "${perf_log}"

    sleep 0.5

    if ! kill -0 "${PERF_PID}" 2>/dev/null; then
        echo "[ERROR] hiperf exited immediately" >> "${case_log}"
        cat "${perf_log}" >> "${case_log}" 2>/dev/null || true
        kill -TERM "${pid}" 2>/dev/null || true
        wait "${pid}" 2>/dev/null || true
        echo "===== group failed: hiperf exited early =====" >> "${case_log}"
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

    sleep 1
}

run_case() {
    case_id="$1"
    bin_path="$2"
    log_path="$3"

    bin="$(abs_path "${bin_path}")"
    case_log="$(abs_path "${log_path}")"

    if [ ! -f "${bin}" ]; then
        echo "[ERROR] missing binary for ${case_id}: ${bin}"
        return 1
    fi

    mkdir -p "$(dirname "${case_log}")"

    if [ "${SKIP_EXISTING}" = "1" ] && [ -s "${case_log}" ]; then
        echo "[SKIP] ${case_id} -> ${case_log}"
        return 0
    fi

    echo "[RUN] ${case_id}"

    {
        echo "===== case start ====="
        echo "case_id=${case_id}"
        echo "bin=${bin}"
        echo "iters=${ITERS}"
        echo "rounds=${ROUNDS}"
        echo "cpu_mask=${CPU_MASK:-<none>}"
        echo "start_time=$(date '+%F %T')"
        echo
    } > "${case_log}"

    round=1
    while [ "${round}" -le "${ROUNDS}" ]; do
        echo "===== round ${round}/${ROUNDS} =====" >> "${case_log}"

        group_id=0
        while IFS= read -r events; do
            [ -z "${events}" ] && continue
            group_id=$((group_id + 1))

            if ! run_group "${case_id}" "${bin}" "${case_log}" "${round}" "${group_id}" "${events}"; then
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

# New manifest format:
#   case_id<TAB>bin<TAB>log
while read -r case_id bin_path log_path extra; do
    case "${case_id}" in
        ""|\#*) continue ;;
        "case_id") continue ;;
    esac

    if [ -z "${bin_path:-}" ]; then
        echo "[WARN] malformed manifest line, missing bin: ${case_id}"
        continue
    fi

    if [ -z "${log_path:-}" ]; then
        log_path="logs/${case_id}.log"
    fi

    run_case "${case_id}" "${bin_path}" "${log_path}"
done < "${MANIFEST}"
