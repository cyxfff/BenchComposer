#!/usr/bin/env python3

import argparse
import csv
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV = PROJECT_ROOT / "output" / "merge_module_library.csv"


def parse_args():
    parser = argparse.ArgumentParser(description="Estimate module-library case reduction from stride/data variants.")
    parser.add_argument("--csv", default=str(DEFAULT_CSV), help="Input module-library CSV.")
    return parser.parse_args()


def read_rows(csv_path):
    with Path(csv_path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def analyze_reduction(csv_path):
    rows = read_rows(csv_path)
    stride_patterns = defaultdict(int)
    hot_cases = 0
    cold_cases = 0
    itlb_cases = 0
    fetch_cases = 0

    for row in rows:
        case = row.get("case", "")
        if "_sn" in case:
            base = case.split("_sn")[0]
            stride_patterns[base] += 1
            if case.startswith("hot_"):
                hot_cases += 1
            elif case.startswith("cold_"):
                cold_cases += 1
        elif case.startswith("itlb"):
            itlb_cases += 1
        elif case.startswith("fetch"):
            fetch_cases += 1

    print("Stride parameter analysis:")
    print(f"  hot_region_loop with stride: {hot_cases} cases")
    print(f"  cold_block_sequence with stride: {cold_cases} cases")
    print(f"  fetch_amplifier: {fetch_cases} cases")
    print(f"  itlb: {itlb_cases} cases")

    print("\nStride count distribution:")
    stride_counts = defaultdict(int)
    for count in stride_patterns.values():
        stride_counts[count] += 1
    for count in sorted(stride_counts):
        print(f"  {count} stride variants: {stride_counts[count]} groups")

    total_with_strides = sum(stride_patterns.values())
    estimated_reduction = total_with_strides - len(stride_patterns)
    print(f"\nEstimated cases with stride variants: {total_with_strides}")
    print(f"Estimated cases if stride variants collapse to one representative: {len(stride_patterns)}")
    print(f"Potential reduction from stride removal: {estimated_reduction} cases")

    print("\n" + "=" * 80)
    print("Recommended case reduction strategies:")
    print("=" * 80)
    print(
        "1. Collapse stride_nodes variants first; keep a representative stride such as sn1.\n"
        "2. Reduce data-size levels next, keeping the most representative pool/page sizes.\n"
        "3. Reduce instruction variants last because direct-run and block-count changes can matter more."
    )


def main():
    args = parse_args()
    analyze_reduction(Path(args.csv))


if __name__ == "__main__":
    main()
