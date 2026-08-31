import pytest

from benchcomposer.domain.serialization import decode_candidate_library, encode_candidate_library
from benchcomposer.fitting.models import FitResult
from benchcomposer.fitting.serialization import decode_fit_result, encode_fit_result
from benchcomposer.fitting.solver import solve_fit
from tests.unit.test_fitting_math import fit_config, library, record
from benchcomposer.fitting.target import FitTarget


def test_candidate_library_round_trip_and_case_consistency():
    source = library(record(0, 100, 10), record(1, 100, 50))
    payload = encode_candidate_library(source)
    assert decode_candidate_library(payload) == source
    payload["candidates"][0]["candidate_id"] = payload["candidates"][1]["candidate_id"]
    with pytest.raises(Exception, match="candidate_id and module"):
        decode_candidate_library(payload)


def test_fit_result_round_trip_reconstructs_modules_only_from_case_id():
    source_library = library(record(0, 100, 10), record(1, 100, 50))
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    config = fit_config()
    result = FitResult(2, "target_20260101T000000000000Z_12345678", target, config, solve_fit(source_library, target, config))
    payload = encode_fit_result(result)
    selected = payload["computation"]["solutions"][0]["selected_candidates"][0]
    assert "module" not in selected
    assert "source_csv" not in selected
    decoded = decode_fit_result(payload)
    assert encode_fit_result(decoded) == payload
    assert decoded.computation.solutions[0].candidates[0].module.instance_id == "m0"
