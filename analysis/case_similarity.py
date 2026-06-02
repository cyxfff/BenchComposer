#!/usr/bin/env python3

import argparse
import csv
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV = PROJECT_ROOT / "output" / "merge_module_library.csv"


def parse_args():
    parser = argparse.ArgumentParser(description="Find near-duplicate module-library cases by metric similarity.")
    parser.add_argument("--csv", default=str(DEFAULT_CSV), help="Input module-library CSV.")
    parser.add_argument("--tolerance", type=int, default=100, help="Bucket size for count-like metric comparison.")
    return parser.parse_args()


def read_rows(csv_path):
    with Path(csv_path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def analyze_case_similarity(csv_path, tolerance):
    rows = read_rows(csv_path)
    print(f"Total rows: {len(rows)}")

    by_module = defaultdict(list)
    for row in rows:
        modules_text = row.get("modules", "").split("+")[0]
        module_base = modules_text.split("_")[0] if modules_text else ""
        by_module[module_base].append(row)

    print("\nCases by module base:")
    for module_name in sorted(by_module):
        print(f"  {module_name}: {len(by_module[module_name])} cases")

    print("\n" + "=" * 80)
    print("Analyzing metric similarity to find redundant cases...")
    print("=" * 80)

    key_metrics = ["instructions:u", "l1d_cache_refill:u", "l2d_cache_refill:u", "br_retired:u"]
    metric_groups = defaultdict(list)
    bucket = max(1, int(tolerance))
    for row in rows:
        key = tuple(int(float(row.get(metric, 0) or 0)) // bucket for metric in key_metrics)
        metric_groups[key].append(row)

    redundant_count = sum(len(group) - 1 for group in metric_groups.values() if len(group) > 1)
    print(f"\nFound {redundant_count} potentially redundant cases")
    print(f"(within {bucket}-count buckets on key metrics)")

    print("\nLargest redundant groups:")
    sorted_groups = sorted(metric_groups.items(), key=lambda item: -len(item[1]))
    for index, (_key, cases) in enumerate(sorted_groups[:10]):
        if len(cases) <= 1:
            continue
        sample = cases[0]
        print(f"\nGroup {index + 1}: {len(cases)} similar cases")
        print(f"  Sample case: {sample.get('case', 'N/A')}")
        print(f"  Instructions: {sample.get('instructions:u', 'N/A')}")
        print(f"  L1D refill: {sample.get('l1d_cache_refill:u', 'N/A')}")
        print(f"  L2D refill: {sample.get('l2d_cache_refill:u', 'N/A')}")

    instr_bins = defaultdict(int)
    for row in rows:
        try:
            instr = int(float(row.get("instructions:u", 0) or 0))
        except ValueError:
            continue
        if instr < 1_000:
            bin_key = "< 1k"
        elif instr < 10_000:
            bin_key = "1k - 10k"
        elif instr < 100_000:
            bin_key = "10k - 100k"
        elif instr < 1_000_000:
            bin_key = "100k - 1m"
        else:
            bin_key = "> 1m"
        instr_bins[bin_key] += 1

    print("\n" + "=" * 80)
    print("Instruction count distribution:")
    print("=" * 80)
    for bin_key in ["< 1k", "1k - 10k", "10k - 100k", "100k - 1m", "> 1m"]:
        if bin_key in instr_bins:
            print(f"  {bin_key}: {instr_bins[bin_key]} cases")

    print("\n" + "=" * 80)
    print("Recommendations for case reduction:")
    print("=" * 80)
    print(
        f"Total cases: {len(rows)}\n"
        f"Potential near-duplicates: ~{redundant_count}\n"
        f"Estimated reduced case count: ~{len(rows) - redundant_count}\n"
        "For fitting, prefer keeping diverse instruction/data patterns and representative 100k-1m instruction cases."
    )


def main():
    args = parse_args()
    analyze_case_similarity(Path(args.csv), args.tolerance)


if __name__ == "__main__":
    main()
