from dataclasses import replace

import numpy as np
import pytest

from benchcomposer.domain.case import ModuleBlueprint, encode_case_id, instantiate_blueprint
from benchcomposer.domain.module import HotLoopSpec
from benchcomposer.domain.errors import FitError
from benchcomposer.domain.results import CandidateLibrary, CandidateRecord, MetricVector
from benchcomposer.fitting.candidate import prepare_fit_candidates
from benchcomposer.fitting.cleaning import clean_candidates
from benchcomposer.fitting.config import CandidateCleaningConfig, FitConfig, SearchConfig
from benchcomposer.fitting.milp.evaluation import jaccard_distance
from benchcomposer.fitting.milp.matrices import build_metric_matrices, predict
from benchcomposer.fitting.milp.model import build_milp_model
from benchcomposer.fitting.milp.pool import assemble_candidate_pool
from benchcomposer.fitting.solver import solve_fit
from benchcomposer.fitting.target import FitTarget, build_target_raw_counts, resolve_metric_partition


def fit_config(*, pareto=False, cluster=False, min_keep=1, top_k=2, objective_mode="f15"):
    return FitConfig(
        raw_vector_metrics=("instructions:u", "br_retired:u"),
        primary_metrics=("instructions:u", "br_retired:u"),
        secondary_metrics=(),
        primary_count_mpki_threshold=1.0,
        count_scale_mpki_threshold=0.5,
        metric_weights={},
        cleaning=CandidateCleaningConfig(True, pareto, 100, cluster, 0.995, min_keep),
        search=SearchConfig(
            objective_mode=objective_mode,
            max_templates=2,
            top_k=top_k,
            candidate_pool_size=16,
            candidate_pool_seed=7,
            pricing_time_limit_seconds=1.0,
            solve_time_limit_seconds=5.0,
            total_time_limit_seconds=10.0,
            mip_relative_gap=0.0,
            gate_tolerance=0.15,
            denominator_floor_fraction=0.5,
            instructions_tolerance=0.05,
            sparsity_lambda=0.01,
            diversity_jaccard_distance=0.34,
            maximum_repeat=100,
            repeat_upper_scale=2.5,
            counter_weight=1.0,
            rate_nontlb_weight=6.0,
            rate_tlb_weight=1.5,
            pki_weight=1.0,
            pki_itlb_weight=0.3,
            pki_dtlb_weight=0.1,
            rate_centering_weight=1.0,
            instruction_anchor_lower=0.8,
            instruction_anchor_upper=3.0,
            minimum_repeat=1,
        ),
    )


def record(index, instructions, branches, *, template="hot"):
    blueprint = ModuleBlueprint(template, HotLoopSpec(64 * (index + 1), 0))
    candidate_id = encode_case_id(blueprint)
    module = instantiate_blueprint(blueprint, instance_id=f"m{index}", repeat_count=1)
    return CandidateRecord(
        candidate_id,
        module,
        f"bench_{index}",
        MetricVector({"instructions:u": instructions, "br_retired:u": branches}),
        1,
    )


def library(*records):
    return CandidateLibrary(1, "fixture", ("instructions:u", "br_retired:u"), records)


def rate_record(index, instructions, accesses, refills):
    blueprint = ModuleBlueprint("fetch", HotLoopSpec(64 * (index + 1), 0))
    return CandidateRecord(
        encode_case_id(blueprint),
        instantiate_blueprint(blueprint, instance_id=f"m{index}", repeat_count=1),
        f"rate_bench_{index}",
        MetricVector(
            {
                "instructions:u": instructions,
                "l1i_cache:u": accesses,
                "l1i_cache_refill:u": refills,
            }
        ),
        1,
    )


def rate_library(*records):
    return CandidateLibrary(
        1,
        "rate_fixture",
        ("instructions:u", "l1i_cache:u", "l1i_cache_refill:u"),
        records,
    )


def rate_fit_config():
    config = fit_config(top_k=1)
    return replace(
        config,
        raw_vector_metrics=("instructions:u", "l1i_cache:u", "l1i_cache_refill:u"),
        primary_metrics=("instructions:u", "l1i_cache:u", "l1i_cache_refill:u"),
    )


def test_metric_matrices_preserve_repeat_and_prediction_semantics():
    config = fit_config(top_k=1)
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    target_raw = build_target_raw_counts(target, config)
    candidates = prepare_fit_candidates(
        library(record(0, 100, 10), record(1, 100, 50)), target_raw, config
    )
    matrices = build_metric_matrices(candidates, target_raw)
    np.testing.assert_allclose(
        predict(matrices, np.asarray([1.0, 1.0]), np.asarray([1.0, 1.0])),
        np.asarray([200.0, 60.0]),
    )


def test_dominated_pruning_keeps_stable_first_duplicate():
    config = fit_config(pareto=True, cluster=False)
    target = FitTarget("target", 100, {"instructions:u": 100.0, "br_retired:u": 20.0})
    target_raw = build_target_raw_counts(target, config)
    partition = resolve_metric_partition(tuple(target_raw), target_raw, config)
    candidates = prepare_fit_candidates(
        library(record(0, 100, 20), record(1, 100, 20)), target_raw, config
    )
    result = clean_candidates(
        candidates, target_raw, partition, config.cleaning, fit_config=config
    )
    assert result.original_indices == (0,)
    assert result.stats.dominated_removed == 1


def test_cleaning_public_signature_does_not_require_full_fit_config():
    config = fit_config(pareto=True, cluster=False)
    target = FitTarget("target", 100, {"instructions:u": 100.0, "br_retired:u": 20.0})
    target_raw = build_target_raw_counts(target, config)
    partition = resolve_metric_partition(tuple(target_raw), target_raw, config)
    candidates = prepare_fit_candidates(
        library(record(0, 100, 20), record(1, 100, 20)), target_raw, config
    )
    result = clean_candidates(candidates, target_raw, partition, config.cleaning)
    assert result.original_indices == (0,)


def test_cosine_clustering_regression_fixture():
    config = fit_config(pareto=False, cluster=True, min_keep=1)
    target = FitTarget("target", 100, {"instructions:u": 100.0, "br_retired:u": 20.0})
    target_raw = build_target_raw_counts(target, config)
    partition = resolve_metric_partition(tuple(target_raw), target_raw, config)
    candidates = prepare_fit_candidates(
        library(record(0, 100, 20), record(1, 101, 20)), target_raw, config
    )
    result = clean_candidates(
        candidates, target_raw, partition, config.cleaning, fit_config=config
    )
    assert len(result.candidates) == 1
    assert result.stats.clustered_removed == 1


def test_milp_finds_exact_integer_solution():
    config = fit_config(top_k=1)
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    result = solve_fit(
        library(record(0, 100, 10), record(1, 100, 50)), target, config
    )
    best = result.solutions[0]
    assert best.candidate_indices == (0, 1)
    assert best.repeats == (1, 1)
    assert best.raw_prediction == {"instructions:u": 200.0, "br_retired:u": 60.0}
    assert best.feasible
    assert best.objective == pytest.approx(best.solver_objective, abs=1e-8)
    assert result.search.algorithm == "milp_v2"


def test_milp_enumerates_structurally_diverse_solutions():
    config = fit_config(top_k=2)
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    result = solve_fit(
        library(
            record(0, 100, 10),
            record(1, 100, 50),
            record(2, 200, 60),
        ),
        target,
        config,
    )
    assert len(result.solutions) == 2
    distance = jaccard_distance(
        result.solutions[0].candidate_indices,
        result.solutions[1].candidate_indices,
    )
    assert distance >= config.search.diversity_jaccard_distance
    assert result.search.minimum_pairwise_jaccard_distance == distance


def test_pki_objective_mode_uses_same_public_fit_entry():
    config = fit_config(top_k=1, objective_mode="pki")
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    result = solve_fit(library(record(0, 200, 60)), target, config)
    assert result.search.objective_mode == "pki"
    assert result.solutions[0].repeats == (1,)
    assert result.solutions[0].feasible


def test_milp_model_contains_rate_band_denominator_floor_and_instruction_gate():
    config = rate_fit_config()
    target = FitTarget(
        "target",
        200,
        {
            "instructions:u": 200.0,
            "l1i_cache:u": 100.0,
            "l1i_cache_refill:u": 20.0,
        },
    )
    target_raw = build_target_raw_counts(target, config)
    candidates = prepare_fit_candidates(
        rate_library(rate_record(0, 100, 50, 10)), target_raw, config
    )
    matrices = build_metric_matrices(candidates, target_raw)
    model = build_milp_model(candidates, matrices, config)
    keys = {key[0] for key in model.row_keys}
    assert {"rate_upper", "rate_lower", "denominator_floor", "instructions_band"} <= keys


def test_lp_pricing_builds_bounded_candidate_pool():
    base = fit_config(top_k=1)
    config = replace(
        base,
        search=replace(base.search, candidate_pool_size=4),
    )
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    target_raw = build_target_raw_counts(target, config)
    candidates = prepare_fit_candidates(
        library(*(record(index, 100 + index, 10 + index * 5) for index in range(10))),
        target_raw,
        config,
    )
    matrices = build_metric_matrices(candidates, target_raw)
    pool = assemble_candidate_pool(candidates, matrices, config)
    assert len(pool.positions) == 4
    assert len(set(pool.positions)) == 4
    assert pool.pricing_status != "not_required"


def test_milp_rejects_candidate_that_cannot_satisfy_hard_miss_rate_gate():
    config = rate_fit_config()
    target = FitTarget(
        "target",
        200,
        {
            "instructions:u": 200.0,
            "l1i_cache:u": 100.0,
            "l1i_cache_refill:u": 20.0,
        },
    )
    with pytest.raises(FitError, match="MILP solver produced no feasible solution"):
        solve_fit(
            rate_library(rate_record(0, 100, 50, 25)),
            target,
            config,
        )
