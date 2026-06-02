#!/usr/bin/env python3

import argparse
import sys
from copy import deepcopy
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from generator.config import METRIC_KEYS, build_base_cfg, build_knobs
from generator.config.run_config import DEFAULT_RUN_CONFIG, list_text, load_run_config, optional_int, run_config_section
from module_runs.definitions import RANDOM_COMBO_SUITE, SAFE_RANDOM_COMBO_SUITE
from module_runs.runner import run_random_combo_suite
from tools.render_combo_linearity_md import render_combo_linearity_csv


def parse_csv_list(text):
    if not text:
        return []
    if isinstance(text, (list, tuple)):
        return [str(item).strip() for item in text if str(item).strip()]
    return [item.strip() for item in text.split(",") if item.strip()]


def parse_int_list(text):
    if text is None or text == "":
        return []
    if isinstance(text, (list, tuple)):
        return [int(item) for item in text]
    normalized = text.replace(",", " ")
    return [int(item.strip()) for item in normalized.split() if item.strip()]


def normalize_group_filters(groups, available):
    if not groups:
        return sorted(available)

    selected = set()
    available_set = set(available)
    for group in groups:
        if group in available_set:
            selected.add(group)
    return sorted(selected)


def parse_combo_sizes(text, defaults):
    if not text:
        return list(defaults)
    if isinstance(text, (list, tuple)):
        return [max(1, int(item)) for item in text]
    values = []
    for part in text.split(","):
        token = part.strip()
        if not token:
            continue
        values.append(max(1, int(token)))
    return values


def build_suite_cfg(base_suite, args):
    suite = deepcopy(base_suite)
    available_groups = sorted(suite["module_case_groups"].keys())

    selected_groups = normalize_group_filters(parse_csv_list(args.groups), available_groups)
    suite["module_case_groups"] = {
        name: suite["module_case_groups"][name]
        for name in selected_groups
    }

    if args.max_cases_per_group is not None:
        limit = max(1, int(args.max_cases_per_group))
        suite["module_case_groups"] = {
            name: cases[:limit]
            for name, cases in suite["module_case_groups"].items()
        }

    suite["combo_sizes"] = parse_combo_sizes(args.combo_sizes, suite.get("combo_sizes", []))
    if args.total_groups is not None:
        suite["total_groups"] = max(0, int(args.total_groups))
        suite.pop("samples_per_size", None)
    if args.samples_per_size is not None:
        suite["samples_per_size"] = max(0, int(args.samples_per_size))
        suite.pop("total_groups", None)
    if args.shuffle_rounds is not None:
        suite["shuffle_rounds"] = max(0, int(args.shuffle_rounds))

    suffix = []
    if args.groups:
        suffix.append("grp")
    if args.max_cases_per_group is not None:
        suffix.append(f"g{max(1, int(args.max_cases_per_group))}")
    if args.total_groups is not None:
        suffix.append(f"tg{max(0, int(args.total_groups))}")
    if args.samples_per_size is not None:
        suffix.append(f"sp{max(0, int(args.samples_per_size))}")
    if args.combo_sizes:
        suffix.append("sz")
    if suffix:
        stem = Path(suite["csv_name"]).stem + "_" + "_".join(suffix)
        suite["csv_name"] = stem + ".csv"
        suite["report_name"] = stem + ".md"
        suite["name"] = suite["name"] + "_" + "_".join(suffix)

    run_defaults = dict(suite.get("run_defaults", {}))
    if args.iters is not None:
        run_defaults["iters"] = max(1, int(args.iters))
    if args.rounds is not None:
        run_defaults["rounds"] = max(1, int(args.rounds))
    if run_defaults:
        suite["run_defaults"] = run_defaults

    return suite


def parse_args():
    parser = argparse.ArgumentParser(description="Run multi-module combo linearity tests for instruction+attached-data groups.")
    parser.add_argument("--config", default=str(DEFAULT_RUN_CONFIG), help="Workflow config TOML. Defaults to generator/config/run_config.toml.")
    parser.add_argument("--output-dir", default=None, help="Directory for CSV and Markdown report output.")
    parser.add_argument(
        "--artifact-stem",
        default=None,
        help="Generated C/binary artifact stem under build/ and remote workdir.",
    )
    parser.add_argument(
        "--safe-linearity",
        action="store_true",
        default=None,
        help="Use low-risk combo filter and safer memory defaults.",
    )
    parser.add_argument(
        "--groups",
        default=None,
        help="Comma-separated group filter, e.g. hot_region_loop,fetch_amplifier,itlb,cold_block_sequence",
    )
    parser.add_argument("--max-cases-per-group", type=int, default=None, help="Cap sampled case pool per group before random selection.")
    parser.add_argument("--combo-sizes", default=None, help="Override combo sizes, e.g. 2,3,4")
    parser.add_argument("--total-groups", type=int, default=None, help="Override total random combo groups across all combo sizes.")
    parser.add_argument("--samples-per-size", type=int, default=None, help="Override random groups sampled per combo size.")
    parser.add_argument("--shuffle-rounds", type=int, default=None, help="Override number of shuffled-order runs per selected combo.")
    parser.add_argument("--iters", type=int, default=None, help="Override run.iters for this suite.")
    parser.add_argument("--rounds", type=int, default=None, help="Override run.rounds for this suite.")
    parser.add_argument("--jobs", type=int, default=None, help="Number of benchmark processes to run concurrently within each combo.")
    parser.add_argument("--cpu-cores", default=None, help="Comma-separated CPU cores assigned round-robin, e.g. 0,1,2,3.")
    return parser.parse_args()


def apply_config_defaults(args):
    section = run_config_section(load_run_config(args.config), "combo")
    args.output_dir = args.output_dir if args.output_dir is not None else str(section.get("output_dir", "output"))
    args.artifact_stem = args.artifact_stem if args.artifact_stem is not None else str(section.get("artifact_stem", "combo_linearity_probe"))
    args.safe_linearity = args.safe_linearity if args.safe_linearity is not None else bool(section.get("safe_linearity", False))
    args.groups = args.groups if args.groups is not None else list_text(section.get("groups"))
    args.max_cases_per_group = args.max_cases_per_group if args.max_cases_per_group is not None else optional_int(section.get("max_cases_per_group"))
    args.combo_sizes = args.combo_sizes if args.combo_sizes is not None else section.get("combo_sizes", [])
    args.total_groups = args.total_groups if args.total_groups is not None else optional_int(section.get("total_groups"))
    args.samples_per_size = args.samples_per_size if args.samples_per_size is not None else optional_int(section.get("samples_per_size"))
    args.shuffle_rounds = args.shuffle_rounds if args.shuffle_rounds is not None else optional_int(section.get("shuffle_rounds"))
    args.iters = args.iters if args.iters is not None else optional_int(section.get("iters"))
    args.rounds = args.rounds if args.rounds is not None else optional_int(section.get("rounds"))
    args.jobs = args.jobs if args.jobs is not None else int(section.get("jobs", 1))
    args.cpu_cores = args.cpu_cores if args.cpu_cores is not None else list_text(section.get("cpu_cores"))
    return args


def main():
    args = apply_config_defaults(parse_args())
    root = PROJECT_ROOT
    output_dir = (root / args.output_dir).resolve() if not Path(args.output_dir).is_absolute() else Path(args.output_dir)
    base_cfg = build_base_cfg()
    knobs = build_knobs(root, artifact_stem=args.artifact_stem)

    base_suite = SAFE_RANDOM_COMBO_SUITE if args.safe_linearity else RANDOM_COMBO_SUITE
    suite_cfg = build_suite_cfg(base_suite, args)
    suite_cfg["jobs"] = max(1, int(args.jobs))
    suite_cfg["cpu_cores"] = parse_int_list(args.cpu_cores) or [0]

    if not suite_cfg["module_case_groups"]:
        raise ValueError("no combo groups matched filters")

    csv_path = output_dir / suite_cfg["csv_name"]
    if csv_path.exists():
        csv_path.unlink()

    group_count = len(suite_cfg["module_case_groups"])
    print(
        f"[combo] groups={group_count} sizes={suite_cfg.get('combo_sizes', [])} "
        f"jobs={suite_cfg['jobs']} cpu_cores={suite_cfg['cpu_cores']} csv={suite_cfg['csv_name']}"
    )
    run_random_combo_suite(base_cfg, knobs, METRIC_KEYS, suite_cfg, output_dir)

    render_combo_linearity_csv(
        csv_path,
        output_dir / f"{Path(suite_cfg['csv_name']).stem}_counts.md",
    )


if __name__ == "__main__":
    main()
