#!/usr/bin/env python3

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from generator.config.fit import FIT_CONFIG
from fit.solvers.pipeline import run_solver


DEFAULT_SEARCH_CONFIG = {
    "max_templates": 16,
    "omp_steps": 16,
    "max_nnls_iter": 80000,
    "tolerance": 0.01,
    "top_k": 50,
    "sparsity_lambda": 0.0,
    "integer_solver": "auto",
    "integer_time_limit": 30.0,
    "integer_refine_steps": 64,
    "integer_compress_steps": 64,
    "integer_compress_box_slack": 1e-4,
    "integer_compress_mean_slack": 1e-4,
    "secondary_metric_weight": 0.05,
    "log_path": "output/raw_count_sparse_solver.log",
    "result_json": "output/raw_count_sparse_solver_results.json",
    "best_result_json": "output/raw_count_sparse_solver_best.json",
}


def parse_args(search_config):
    parser = argparse.ArgumentParser(
        description="Clean candidate library, run OMP sparse NNLS, then solve integer repeats."
    )
    parser.add_argument("--max-templates", type=int, default=search_config["max_templates"])
    parser.add_argument("--omp-steps", type=int, default=search_config.get("omp_steps", search_config["max_templates"]))
    parser.add_argument("--max-nnls-iter", type=int, default=search_config["max_nnls_iter"])
    parser.add_argument("--tolerance", type=float, default=search_config["tolerance"])
    parser.add_argument("--top-k", type=int, default=search_config["top_k"])
    parser.add_argument("--sparsity-lambda", type=float, default=search_config.get("sparsity_lambda", 0.0))
    parser.add_argument("--integer-time-limit", type=float, default=search_config.get("integer_time_limit", 30.0))
    parser.add_argument("--integer-solver", choices=("auto", "milp", "local"), default=search_config.get("integer_solver", "auto"))
    parser.add_argument("--integer-refine-steps", type=int, default=search_config.get("integer_refine_steps", 64))
    parser.add_argument("--integer-compress-steps", type=int, default=search_config.get("integer_compress_steps", 64))
    parser.add_argument("--cluster-threshold", type=float, default=None)
    parser.add_argument("--disable-cleaning", action="store_true")
    parser.add_argument("--no-validation", action="store_true")

    # Backward-compatible no-op/search aliases. They keep old run commands from
    # failing while the solver is now OMP-based instead of beam-based.
    parser.add_argument("--seed-beam", type=int, default=None)
    parser.add_argument("--beam-size", type=int, default=None)
    parser.add_argument("--expand-per-state", type=int, default=None)
    parser.add_argument("--parallel-workers", type=int, default=None)
    parser.add_argument("--parallel-batch-size", type=int, default=None)
    parser.add_argument("--stable-low-mpki-threshold", type=float, default=None)
    return parser.parse_args()


def apply_overrides(config, search_config, args):
    search_config = dict(search_config)
    search_config["max_templates"] = int(args.max_templates)
    search_config["omp_steps"] = int(args.omp_steps)
    search_config["max_nnls_iter"] = int(args.max_nnls_iter)
    search_config["tolerance"] = float(args.tolerance)
    search_config["top_k"] = int(args.top_k)
    search_config["sparsity_lambda"] = float(args.sparsity_lambda)
    search_config["integer_time_limit"] = float(args.integer_time_limit)
    search_config["integer_solver"] = args.integer_solver
    search_config["integer_refine_steps"] = int(args.integer_refine_steps)
    search_config["integer_compress_steps"] = int(args.integer_compress_steps)

    config = dict(config)
    cleaning = dict(config.get("candidate_cleaning", {}) or {})
    if args.cluster_threshold is not None:
        cleaning["cosine_similarity_threshold"] = float(args.cluster_threshold)
    if args.disable_cleaning:
        cleaning["enabled"] = False
    if cleaning:
        config["candidate_cleaning"] = cleaning

    if args.no_validation:
        validation_config = dict(config.get("validation_config", {}) or {})
        validation_config["run_on_best"] = False
        config["validation_config"] = validation_config
    return config, search_config


def main():
    search_config = dict(DEFAULT_SEARCH_CONFIG)
    search_config.update(FIT_CONFIG.get("search_config", {}) or {})
    args = parse_args(search_config)
    config, search_config = apply_overrides(FIT_CONFIG, search_config, args)

    result = run_solver(config, search_config)
    print(f"raw count sparse solver log written to {result['log_path']}")
    print(f"raw count sparse solver results written to {result['result_json_path']}")
    print(f"raw count sparse solver best result written to {result['best_json_path']}")


if __name__ == "__main__":
    main()
