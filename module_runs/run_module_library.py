import argparse
import json
import os
import re
import shutil
import sys
import traceback
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from generator.config import METRIC_KEYS, build_base_cfg, build_knobs
from generator.config.run_config import DEFAULT_RUN_CONFIG, list_text, load_run_config, optional_int, run_config_section
from module_runs.labels import join_case_labels, metric_headers, with_metric_separators
from module_runs.definitions import MODULE_LIBRARY_SUITE
from module_runs.runner import build_single_cfg
from generator.benchmark import build_offline_binary, parse_run_log_file, write_csv_row

CSV_PREFIX = [
    "suite",
    "case",
    "order_tag",
    "modules",
    "requested_iters",
    "selected_iters",
    "completed_iters",
    "bench_seconds",
    "calibration_requested_iters",
    "calibration_completed_iters",
    "calibration_bench_seconds",
    "target_bench_seconds",
]


def safe_name(text, max_len=140):
    text = re.sub(r"[^A-Za-z0-9_.+-]+", "_", str(text))
    text = text.strip("_")
    if not text:
        text = "case"
    return text[:max_len]


def parse_csv_list(text):
    if not text:
        return []
    if isinstance(text, (list, tuple)):
        return [str(item).strip() for item in text if str(item).strip()]
    return [item.strip() for item in text.split(",") if item.strip()]


def parse_core_list(text):
    if not text:
        return []
    if isinstance(text, (list, tuple)):
        return [int(item) for item in text]
    normalized = text.replace(",", " ")
    return [int(item.strip()) for item in normalized.split() if item.strip()]


def clamp_case_iters(value, minimum):
    return max(int(minimum), int(value))


def round_robin_limit_cases(cases, limit):
    if limit is None:
        return list(cases)
    limit = max(0, int(limit))
    if limit == 0:
        return []

    buckets = defaultdict(deque)
    order = []
    for case in cases:
        module = case["module"]
        if module not in buckets:
            order.append(module)
        buckets[module].append(case)

    selected = []
    while len(selected) < limit:
        progressed = False
        for module in order:
            if not buckets[module]:
                continue
            selected.append(buckets[module].popleft())
            progressed = True
            if len(selected) >= limit:
                break
        if not progressed:
            break
    return selected


def build_filtered_suite(base_suite, modules, case_contains, max_cases):
    suite = dict(base_suite)
    cases = list(suite["cases"])

    if modules:
        allowed = set(modules)
        cases = [case for case in cases if case["module"] in allowed]

    if case_contains:
        needle = case_contains.strip()
        cases = [case for case in cases if needle in case["label"]]

    cases = round_robin_limit_cases(cases, max_cases)
    suite["cases"] = cases

    suffix_parts = []
    if modules:
        suffix_parts.append("mods" + "-".join(modules))
    if case_contains:
        suffix_parts.append("filt")
    if max_cases is not None:
        suffix_parts.append(f"n{max(0, int(max_cases))}")
    if suffix_parts:
        stem = Path(suite["csv_name"]).stem + "_" + "_".join(suffix_parts)
        suite["csv_name"] = stem + ".csv"
        suite["report_name"] = stem + ".md"
        suite["name"] = suite["name"] + "_" + "_".join(suffix_parts)
    return suite


def make_case_id(index, case):
    """
    case_id 必须唯一。

    注意：
    - 不只用 module 名，因为同一个 module 下可能有多个参数 case。
    - 前面加 index，保证不会覆盖。
    """
    label = case.get("label") or case.get("module") or "case"
    return f"{index:04d}_{safe_name(label)}"


def build_headers(metric_keys):
    return [*CSV_PREFIX, *metric_headers(metric_keys)]


def tag_row(row, suite_name, case_name, order_tag, modules_tag):
    tagged = dict(row)
    tagged["suite"] = suite_name
    tagged["case"] = case_name
    tagged["order_tag"] = order_tag
    tagged["modules"] = modules_tag
    return tagged


def to_jsonable(value):
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(to_jsonable(obj), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def write_manifest_tsv(records, path):
    """
    给远程 run.sh 用的最小清单。

    格式：
        case_id<TAB>bin<TAB>log<TAB>iters

    run.sh 读取这四个字段：
        bin 是相对远程 WORKDIR 的路径
        log 是相对远程 WORKDIR 的路径
        iters 是该 case 的基准 requested_iters
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as handle:
        handle.write("case_id\tbin\tlog\titers\n")
        for record in records:
            handle.write(
                f"{record['case_id']}\t"
                f"{record['bin']}\t"
                f"{record['log']}\t"
                f"{record['requested_iters']}\n"
            )


def copy_runner_script(runner_sh, offline_dir):
    """
    把同目录下的 run.sh 复制到离线输出目录。
    如果你远程有固定 run.sh，也可以不用这个文件。
    """
    runner_sh = Path(runner_sh)
    if not runner_sh.is_absolute():
        runner_sh = PROJECT_ROOT / runner_sh

    if not runner_sh.exists():
        raise FileNotFoundError(f"runner script not found: {runner_sh}")

    dst = Path(offline_dir) / "run.sh"
    shutil.copy2(runner_sh, dst)
    dst.chmod(dst.stat().st_mode | 0o111)
    return dst


def shell_quote(value):
    return "'" + str(value).replace("'", "'\"'\"'") + "'"


def write_runner_env(offline_dir, base_cfg, suite_cfg, args):
    run_defaults = dict(suite_cfg.get("run_defaults", {}))
    base_run = base_cfg.get("run", {})
    iters = run_defaults.get("iters", base_run.get("iters", 1000))
    rounds = run_defaults.get("rounds", base_run.get("rounds", 1))
    cpu_cores = parse_core_list(args.cpu_cores)

    lines = [
        "# Generated by module_runs/run_module_library.py prepare.",
        f"ITERS={shell_quote(clamp_case_iters(iters, args.min_case_iters))}",
        f"ROUNDS={shell_quote(rounds)}",
        f"AUTO_SCALE_ITERS={shell_quote(1 if args.auto_scale_iters else 0)}",
        f"TARGET_BENCH_SECONDS={shell_quote(args.target_bench_seconds)}",
        f"MIN_CASE_ITERS={shell_quote(args.min_case_iters)}",
        f"MAX_CASE_ITERS={shell_quote(args.max_case_iters)}",
    ]
    if cpu_cores:
        lines.append(f"CPU_CORES={shell_quote(' '.join(str(core) for core in cpu_cores))}")

    env_path = Path(offline_dir) / "run.env"
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return env_path


def apply_knob_overrides(knobs, args):
    """
    prepare 阶段允许临时覆盖交叉编译相关配置。
    不涉及远程运行。
    """
    if args.cc:
        knobs["cc"] = args.cc

    if args.target:
        knobs["target"] = args.target

    if args.sysroot:
        knobs["sysroot"] = args.sysroot

    extra_cflags = parse_csv_list(args.extra_cflags)
    if extra_cflags:
        knobs["extra_cflags"] = list(knobs.get("extra_cflags") or []) + extra_cflags

    extra_ldflags = parse_csv_list(args.extra_ldflags)
    if extra_ldflags:
        knobs["extra_ldflags"] = list(knobs.get("extra_ldflags") or []) + extra_ldflags

    return knobs


def build_suite_cfg(args):
    """
    根据配置文件或少量 CLI override 过滤单模块 case 集合。
    """
    suite_cfg = build_filtered_suite(
        MODULE_LIBRARY_SUITE,
        parse_csv_list(args.modules),
        args.case_contains,
        args.max_cases,
    )

    if args.iters is not None or args.rounds is not None:
        run_defaults = dict(suite_cfg.get("run_defaults", {}))
        if args.iters is not None:
            run_defaults["iters"] = max(1, int(args.iters))
        if args.rounds is not None:
            run_defaults["rounds"] = max(1, int(args.rounds))
        suite_cfg["run_defaults"] = run_defaults

    cpu_cores = parse_core_list(getattr(args, "cpu_cores", ""))
    if cpu_cores:
        run_defaults = dict(suite_cfg.get("run_defaults", {}))
        run_defaults["cpu_cores"] = cpu_cores
        run_defaults["jobs"] = len(cpu_cores)
        suite_cfg["run_defaults"] = run_defaults

    if not suite_cfg["cases"]:
        raise ValueError("no single-module cases matched filters")

    return suite_cfg


def default_results_root(root):
    return (root / "module_runs" / "results").resolve()


def default_offline_dir(root, suite_cfg, output_dir=None):
    if output_dir:
        base_path = Path(output_dir)
        base = base_path.resolve() if base_path.is_absolute() else (root / base_path).resolve()
    else:
        base = default_results_root(root)
    suite_stem = Path(suite_cfg["csv_name"]).stem
    return (base / suite_stem).resolve()


def load_existing_record_map(offline_dir):
    case_index_path = Path(offline_dir) / "case_index.json"
    if not case_index_path.exists():
        return {}
    records = json.loads(case_index_path.read_text(encoding="utf-8"))
    return {record["case_id"]: record for record in records}


def prepare_one_case(index, case, base_cfg, suite_cfg, root, offline_dir, args):
    """
    单个 case 的 prepare：
        1. build_single_cfg
        2. 生成唯一 case_id
        3. 生成独立 .c
        4. 交叉编译独立 binary
        5. 返回 record
    """
    case_id = make_case_id(index, case)
    case_label = join_case_labels([case])

    src_dir = Path(offline_dir) / "src"
    bin_dir = Path(offline_dir) / "bin"

    src_path = src_dir / f"{case_id}.c"
    bin_path = bin_dir / case_id

    cfg = build_single_cfg(base_cfg, case, suite_cfg)

    knobs = build_knobs(root, artifact_stem=case_id)
    knobs["out_c"] = str(src_path)
    knobs["out_bin"] = str(bin_path)
    knobs = apply_knob_overrides(knobs, args)

    flat_cfg = build_offline_binary(cfg, knobs)

    return {
        "case_id": case_id,
        "suite": suite_cfg["name"],
        "case": case_label,
        "module": case["module"],
        "order_tag": "single",
        "modules": case_label,
        "params": case.get("params", {}),
        "src": f"src/{case_id}.c",
        "bin": f"bin/{case_id}",
        "log": f"logs/{case_id}.log",
        "requested_iters": clamp_case_iters(flat_cfg.get("iters", 1) or 1, args.min_case_iters),
        "flat_cfg": flat_cfg,
    }


def prepare(args):
    """
    阶段 1：本地执行。

    做：
        python 生成所有 .c
        多线程调交叉编译器编译 binary
        写 manifest.tsv
        写 case_index.json
        复制 run.sh

    不做：
        不上传
        不远程执行
        不下载
        不解析日志
    """
    root = PROJECT_ROOT
    suite_cfg = build_suite_cfg(args)
    base_cfg = build_base_cfg()

    offline_dir = (
        Path(args.offline_dir).resolve()
        if args.offline_dir
        else default_offline_dir(root, suite_cfg, args.output_dir)
    )

    (offline_dir / "src").mkdir(parents=True, exist_ok=True)
    (offline_dir / "bin").mkdir(parents=True, exist_ok=True)
    (offline_dir / "logs").mkdir(parents=True, exist_ok=True)
    existing_record_map = load_existing_record_map(offline_dir)

    print(f"[prepare] suite={suite_cfg['name']}")
    print(f"[prepare] cases={len(suite_cfg['cases'])}")
    print(f"[prepare] offline_dir={offline_dir}")
    print(f"[prepare] jobs={args.jobs}")
    cpu_cores = parse_core_list(args.cpu_cores)
    if cpu_cores:
        print(f"[prepare] runtime_cpu_cores={cpu_cores}")

    records = []
    jobs = max(1, int(args.jobs))
    futures = []

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for index, case in enumerate(suite_cfg["cases"]):
            case_id = make_case_id(index, case)
            existing = existing_record_map.get(case_id)
            src_ok = (offline_dir / "src" / f"{case_id}.c").exists()
            bin_ok = (offline_dir / "bin" / case_id).exists()
            if existing and src_ok and bin_ok and not args.force_rebuild:
                records.append(existing)
                print(f"[skip] {case_id} already prepared")
                continue
            futures.append(
                pool.submit(
                    prepare_one_case,
                    index,
                    case,
                    base_cfg,
                    suite_cfg,
                    root,
                    offline_dir,
                    args,
                )
            )

        for future in as_completed(futures):
            try:
                record = future.result()
            except Exception:
                traceback.print_exc()
                raise

            records.append(record)
            print(f"[OK] {record['case_id']}")

    records.sort(key=lambda item: item["case_id"])

    manifest_path = offline_dir / "manifest.tsv"
    case_index_path = offline_dir / "case_index.json"

    write_manifest_tsv(records, manifest_path)
    write_json(case_index_path, records)

    copied_runner = copy_runner_script(args.runner_sh, offline_dir)
    print(f"[prepare] copied run.sh -> {copied_runner}")
    runner_env = write_runner_env(offline_dir, base_cfg, suite_cfg, args)
    print(f"[prepare] wrote run.env -> {runner_env}")

    print()
    print("[prepare] done")
    print(f"[prepare] upload this folder manually:")
    print(f"  {offline_dir}")
    print()
    print("[remote example]")
    print("  cd <uploaded_folder>")
    print("  sh run.sh")
    print()
    print("[after remote run]")
    print("  download the folder back, then run:")
    print(f"  python3 module_runs/run_module_library.py analyze --offline-dir {offline_dir}")


def analyze_one_record(record, offline_dir, root):
    """
    单个 case 的 analyze：
        读取 logs/${case_id}.log
        解析 hiperf 输出
        生成 row
    """
    case_id = record["case_id"]
    log_path = Path(offline_dir) / record["log"]
    bin_path = Path(offline_dir) / record["bin"]

    if not log_path.exists():
        return {
            "case_id": case_id,
            "ok": False,
            "error": f"missing log: {log_path}",
            "row": {},
        }

    knobs = build_knobs(root, artifact_stem=case_id)
    knobs["out_bin"] = str(bin_path)

    try:
        row, raw_output = parse_run_log_file(
            log_path,
            knobs,
            cfg=record.get("flat_cfg"),
            binary_path=bin_path,
            enrich_binary=False,
        )
    except Exception as exc:
        return {
            "case_id": case_id,
            "ok": False,
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "row": {},
        }

    return {
        "case_id": case_id,
        "ok": True,
        "error": "",
        "row": row,
    }


def analyze(args):
    """
    阶段 3：本地执行。

    做：
        读取下载回来的 case_index.json
        读取 logs/*.log
        解析指标
        写 result.csv
        写 result.json

    不做：
        不生成 C
        不编译
        不远程运行
    """
    root = PROJECT_ROOT
    offline_dir = Path(args.offline_dir).resolve()

    case_index_path = offline_dir / "case_index.json"
    if not case_index_path.exists():
        raise FileNotFoundError(f"missing case_index.json: {case_index_path}")

    records = json.loads(case_index_path.read_text(encoding="utf-8"))

    csv_out = offline_dir / args.csv_name
    json_out = offline_dir / args.json_name

    if csv_out.exists() and not args.append:
        csv_out.unlink()

    headers = build_headers(METRIC_KEYS)
    json_rows = []

    print(f"[analyze] offline_dir={offline_dir}")
    print(f"[analyze] records={len(records)}")

    for record in records:
        result = analyze_one_record(record, offline_dir, root)

        base_info = {
            "case_id": record["case_id"],
            "suite": record["suite"],
            "case": record["case"],
            "module": record["module"],
            "params": record.get("params", {}),
            "src": record.get("src"),
            "bin": record.get("bin"),
            "log": record.get("log"),
            "ok": result["ok"],
            "error": result.get("error", ""),
        }

        row = result.get("row") or {}

        tagged_row = with_metric_separators(
            tag_row(
                row,
                record["suite"],
                record["case"],
                record["order_tag"],
                record["modules"],
            )
        )

        write_csv_row(csv_out, headers, tagged_row)

        json_rows.append(
            {
                **base_info,
                "row": tagged_row,
            }
        )

        if result["ok"]:
            print(f"[OK] {record['case_id']}")
        else:
            print(f"[FAIL] {record['case_id']}: {result.get('error', '')}")

    write_json(json_out, json_rows)

    print()
    print(f"[analyze] csv={csv_out}")
    print(f"[analyze] json={json_out}")


def parse_args(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        argv = ["prepare"]

    parser = argparse.ArgumentParser(
        description=(
            "Offline single-module pipeline: "
            "prepare locally, run manually on target, analyze locally."
        ),
        epilog=(
            "Normal runs should edit generator/config/run_config.toml. "
            "For example, set [single].cpu_cores = [0, 31, 63, 127] "
            "instead of passing cores as positional arguments."
        ),
    )
    parser.add_argument(
        "--config",
        default=str(DEFAULT_RUN_CONFIG),
        help="Workflow config TOML. Defaults to generator/config/run_config.toml.",
    )

    subparsers = parser.add_subparsers(dest="mode", required=True)

    prepare_parser = subparsers.add_parser(
        "prepare",
        help="Generate C files and cross-compile binaries locally.",
    )
    prepare_parser.add_argument(
        "--config",
        default=argparse.SUPPRESS,
        help="Workflow config TOML. Defaults to generator/config/run_config.toml.",
    )
    add_common_case_filter_args(prepare_parser)
    prepare_parser.add_argument("--output-dir", default=None)
    prepare_parser.add_argument(
        "--offline-dir",
        default=None,
        help="Explicit offline output directory. If omitted, use module_runs/results/<suite_stem>.",
    )
    prepare_parser.add_argument(
        "--force-rebuild",
        action="store_true",
        help="Rebuild cases even if source/binary already exist in offline-dir.",
    )
    prepare_parser.add_argument(
        "--jobs",
        type=int,
        default=None,
        help="Parallel local generate/compile jobs.",
    )
    prepare_parser.add_argument(
        "--cpu-cores",
        default=None,
        help=(
            "Runtime CPU cores for generated run.sh, e.g. '0 31 63 127' or '0,31,63,127'. "
            "The remote runner starts one worker per core."
        ),
    )
    prepare_parser.add_argument(
        "--cc",
        default=None,
        help="Override compiler, e.g. aarch64-linux-gnu-gcc. Empty means build_knobs default.",
    )
    prepare_parser.add_argument(
        "--target",
        default=None,
        help="Optional clang -target override.",
    )
    prepare_parser.add_argument(
        "--sysroot",
        default=None,
        help="Optional compiler sysroot override.",
    )
    prepare_parser.add_argument(
        "--extra-cflags",
        default=None,
        help="Comma-separated extra C flags appended to build_knobs extra_cflags.",
    )
    prepare_parser.add_argument(
        "--extra-ldflags",
        default=None,
        help="Comma-separated extra LD flags appended to build_knobs extra_ldflags.",
    )
    prepare_parser.add_argument(
        "--runner-sh",
        default=None,
        help=(
            "Runner script copied into offline-dir as run.sh. "
            "Relative paths are resolved from the project root."
        ),
    )
    prepare_parser.add_argument(
        "--auto-scale-iters",
        type=int,
        choices=(0, 1),
        default=None,
        help="Whether run.sh should calibrate each case and choose a per-case iters count.",
    )
    prepare_parser.add_argument(
        "--target-bench-seconds",
        type=float,
        default=None,
        help="Calibration target runtime per case, in seconds.",
    )
    prepare_parser.add_argument(
        "--min-case-iters",
        type=int,
        default=None,
        help="Lower clamp for per-case selected iters.",
    )
    prepare_parser.add_argument(
        "--max-case-iters",
        type=int,
        default=None,
        help="Upper clamp for per-case selected iters.",
    )

    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Parse downloaded logs locally and write result CSV/JSON.",
    )
    analyze_parser.add_argument(
        "--config",
        default=argparse.SUPPRESS,
        help="Workflow config TOML. Defaults to generator/config/run_config.toml.",
    )
    analyze_parser.add_argument(
        "--offline-dir",
        required=False,
        help="Downloaded offline folder containing case_index.json and logs/.",
    )
    analyze_parser.add_argument(
        "--csv-name",
        default=None,
    )
    analyze_parser.add_argument(
        "--json-name",
        default=None,
    )
    analyze_parser.add_argument(
        "--append",
        action="store_true",
        default=None,
        help="Append to existing CSV instead of replacing it.",
    )

    return parser.parse_args(argv)


def apply_config_defaults(args):
    section = run_config_section(load_run_config(args.config), "single")

    if args.mode == "prepare":
        args.modules = args.modules if args.modules is not None else list_text(section.get("modules"))
        args.case_contains = args.case_contains if args.case_contains is not None else str(section.get("case_contains", ""))
        args.max_cases = args.max_cases if args.max_cases is not None else optional_int(section.get("max_cases"))
        args.iters = args.iters if args.iters is not None else optional_int(section.get("iters"))
        args.rounds = args.rounds if args.rounds is not None else optional_int(section.get("rounds"))
        args.output_dir = args.output_dir if args.output_dir is not None else str(section.get("output_dir", "module_runs/results"))
        args.offline_dir = args.offline_dir if args.offline_dir is not None else str(section.get("offline_dir", ""))
        args.jobs = args.jobs if args.jobs is not None else int(section.get("prepare_jobs", section.get("jobs", 8)))
        args.cpu_cores = args.cpu_cores if args.cpu_cores is not None else list_text(section.get("cpu_cores"), sep=" ")
        args.cc = args.cc if args.cc is not None else str(section.get("cc", ""))
        args.target = args.target if args.target is not None else str(section.get("target", ""))
        args.sysroot = args.sysroot if args.sysroot is not None else str(section.get("sysroot", ""))
        args.extra_cflags = args.extra_cflags if args.extra_cflags is not None else list_text(section.get("extra_cflags"))
        args.extra_ldflags = args.extra_ldflags if args.extra_ldflags is not None else list_text(section.get("extra_ldflags"))
        args.runner_sh = args.runner_sh if args.runner_sh is not None else str(section.get("runner_sh", "module_runs/runners/run_linux.sh"))
        args.auto_scale_iters = args.auto_scale_iters if args.auto_scale_iters is not None else int(section.get("auto_scale_iters", 1))
        args.target_bench_seconds = args.target_bench_seconds if args.target_bench_seconds is not None else float(section.get("target_bench_seconds", 0.8))
        args.min_case_iters = args.min_case_iters if args.min_case_iters is not None else int(section.get("min_case_iters", 100))
        args.max_case_iters = args.max_case_iters if args.max_case_iters is not None else int(section.get("max_case_iters", 100000))
        args.force_rebuild = bool(getattr(args, "force_rebuild", False))

    if args.mode == "analyze":
        args.offline_dir = args.offline_dir if args.offline_dir is not None else str(section.get("offline_dir", ""))
        args.csv_name = args.csv_name if args.csv_name is not None else str(section.get("csv_name", "result.csv"))
        args.json_name = args.json_name if args.json_name is not None else str(section.get("json_name", "result.json"))
        args.append = args.append if args.append is not None else bool(section.get("append", False))

    return args


def add_common_case_filter_args(parser):
    """
    CLI flags are one-off overrides. Normal runs should edit generator/config/run_config.toml.
    """
    parser.add_argument(
        "--modules",
        default=None,
        help=(
            "Comma-separated module filter, e.g. "
            "hot_region_loop,fetch_amplifier,itlb,cold_block_sequence. "
            "Empty means keep all cases."
        ),
    )
    parser.add_argument(
        "--case-contains",
        default=None,
        help="Only keep cases whose label contains this text.",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=None,
        help="Cap number of cases after filtering, round-robin by module.",
    )
    parser.add_argument(
        "--iters",
        type=int,
        default=None,
        help="Override run.iters for generated configs.",
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=None,
        help="Override run.rounds for generated configs.",
    )


def main():
    args = apply_config_defaults(parse_args())

    if args.mode == "prepare":
        prepare(args)
        return

    if args.mode == "analyze":
        analyze(args)
        return

    raise ValueError(f"unknown mode: {args.mode}")


if __name__ == "__main__":
    main()
