import json

import matplotlib.pyplot as plt

from benchcomposer.domain.results import LibraryRunResult
from benchcomposer.domain.serialization import decode_candidate_library
from benchcomposer.fitting.models import FitResult
from benchcomposer.fitting.serialization import decode_fit_result
from benchcomposer.fitting.solver import solve_fit
from benchcomposer.fitting.target import FitTarget
from benchcomposer.infrastructure.storage.csv_store import AtomicCsvStore
from benchcomposer.infrastructure.storage.json_store import AtomicJsonStore
from benchcomposer.reporting.reports import ReportService
from tests.unit.test_fitting_math import fit_config, library, record


def service():
    return ReportService("default", AtomicJsonStore(), AtomicCsvStore())


def test_library_reports_write_strict_auxiliary_json_csv_markdown_and_png(tmp_path):
    candidates = library(record(0, 100, 10), record(1, 100, 50))
    result = LibraryRunResult(1, "fixture_20260101T000000000000Z_12345678", "fixture", (), candidates, None)
    artifacts = service().render_library(result, tmp_path)
    assert artifacts.json_path.is_file()
    assert artifacts.csv_paths[0].is_file()
    assert artifacts.markdown_path.is_file()
    assert artifacts.png_paths[0].stat().st_size > 0
    auxiliary = AtomicJsonStore().read(artifacts.auxiliary_json_paths[0])
    assert decode_candidate_library(auxiliary) == candidates
    final = json.loads(artifacts.json_path.read_text())
    assert final["reports"]["json_path"] == artifacts.json_path.as_posix()
    assert plt.get_fignums() == []


def test_fit_reports_use_case_only_fit_encoder_and_round_trip(tmp_path):
    candidates = library(record(0, 100, 10), record(1, 100, 50))
    target = FitTarget("target", 200, {"instructions:u": 200.0, "br_retired:u": 60.0})
    config = fit_config()
    result = FitResult(2, "target_20260101T000000000000Z_12345678", target, config, solve_fit(candidates, target, config))
    artifacts = service().render_fit(result, tmp_path)
    decoded = decode_fit_result(AtomicJsonStore().read(artifacts.json_path))
    assert decoded.reports == artifacts
    selected = json.loads(artifacts.json_path.read_text())["computation"]["solutions"][0]["selected_candidates"][0]
    assert "module" not in selected
    assert len(artifacts.csv_paths) == 3
    assert len(artifacts.png_paths) == 2
    assert plt.get_fignums() == []
