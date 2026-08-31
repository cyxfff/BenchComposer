from __future__ import annotations

import hashlib
import json
import re
import uuid
from pathlib import Path, PurePosixPath

from benchcomposer.application.ports import OfflineBundleReadResult, OfflineImportedCase
from benchcomposer.config.models import MetricProfile
from benchcomposer.domain.artifacts import BinaryArtifact, RawRunArtifact, SourceArtifact
from benchcomposer.domain.case import blueprint_from_module, case_artifact_key, decode_case_id
from benchcomposer.domain.errors import ErrorContext, SerializationError
from benchcomposer.domain.requests import RunOptions
from benchcomposer.domain.results import ErrorInfo
from benchcomposer.domain.serialization import decode_benchmark_spec


_CHECKSUM = re.compile(r"^([0-9a-f]{64})  ([^/\n]+)\n$")


def _error(message: str) -> SerializationError:
    return SerializationError(message, context=ErrorContext(stage="offline_import"))


def _fields(value: dict, expected: set[str], path: str) -> None:
    if set(value) != expected:
        raise _error(f"{path}: field mismatch missing={sorted(expected-set(value))} extra={sorted(set(value)-expected)}")


def _relative(root: Path, value: object, path: str) -> Path:
    if not isinstance(value, str) or not value or PurePosixPath(value).is_absolute() or ".." in PurePosixPath(value).parts:
        raise _error(f"{path}: unsafe bundle-relative path")
    resolved = (root / Path(*PurePosixPath(value).parts)).resolve(strict=False)
    try:
        resolved.relative_to(root)
    except ValueError:
        raise _error(f"{path}: escapes bundle directory") from None
    return resolved


def _metric(payload: object) -> MetricProfile:
    if not isinstance(payload, dict):
        raise _error("metric_profile must be an object")
    _fields(payload, {"profile_id", "canonical_events", "event_groups", "event_aliases", "normalize_to_event"}, "metric_profile")
    if not isinstance(payload["event_aliases"], dict):
        raise _error("metric_profile.event_aliases must be an object")
    return MetricProfile(
        str(payload["profile_id"]),
        tuple(str(item) for item in payload["canonical_events"]),
        tuple(tuple(str(item) for item in group) for group in payload["event_groups"]),
        {str(key): str(value) for key, value in payload["event_aliases"].items()},
        str(payload["normalize_to_event"]),
    )


def _options(payload: object) -> RunOptions:
    if not isinstance(payload, dict):
        raise _error("run_options must be an object")
    _fields(payload, {"iterations", "warmup_iterations", "rounds", "cpu_core", "timeout_seconds"}, "run_options")
    return RunOptions(
        iterations=payload["iterations"],
        warmup_iterations=payload["warmup_iterations"],
        rounds=payload["rounds"],
        cpu_core=payload["cpu_core"],
        timeout_seconds=payload["timeout_seconds"],
    )


def _item_error(message: str, benchmark_id: str | None = None) -> ErrorInfo:
    return ErrorInfo("OfflineImportError", "offline_import", message, benchmark_id, None)


class FilesystemOfflineBundleReader:
    def read(self, bundle_dir: Path) -> OfflineBundleReadResult:
        root = Path(bundle_dir).resolve(strict=True)
        manifest_path = root / "manifest.json"
        try:
            manifest_bytes = manifest_path.read_bytes()
            payload = json.loads(manifest_bytes.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise _error(f"cannot read manifest: {exc}") from exc
        if not isinstance(payload, dict):
            raise _error("manifest must be an object")
        _fields(payload, {"schema_version", "bundle_id", "suite_id", "metric_profile", "run_options", "target_script_profile", "cases"}, "manifest")
        if payload["schema_version"] != 1:
            raise _error("manifest.schema_version must be 1")
        sidecar = root / "manifest.sha256"
        match = _CHECKSUM.fullmatch(sidecar.read_text(encoding="utf-8")) if sidecar.is_file() else None
        actual_manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
        if match is None or match.group(1) != actual_manifest_sha or match.group(2) != "manifest.json":
            raise _error("manifest checksum is missing or invalid")
        metrics = _metric(payload["metric_profile"])
        options = _options(payload["run_options"])
        raw_cases = payload["cases"]
        if not isinstance(raw_cases, list):
            raise _error("manifest.cases must be an array")
        case_fields = {"artifact_key", "case_id", "benchmark", "toolchain_profile_id", "compile_command", "binary_relpath", "binary_sha256", "source_relpath", "source_sha256", "metadata_relpath", "log_relpath", "checksum_relpath", "cpu_core"}
        imported = []
        seen_case: set[str] = set()
        seen_artifact: set[str] = set()
        for index, item in enumerate(raw_cases):
            if not isinstance(item, dict):
                raise _error(f"manifest.cases[{index}] must be an object")
            _fields(item, case_fields, f"manifest.cases[{index}]")
            case_id = item["case_id"]
            artifact_key = item["artifact_key"]
            if not isinstance(case_id, str) or not isinstance(artifact_key, str):
                raise _error(f"manifest.cases[{index}] ids must be strings")
            blueprint = decode_case_id(case_id)
            if artifact_key != case_artifact_key(case_id) or case_id in seen_case or artifact_key in seen_artifact:
                raise _error(f"manifest.cases[{index}] duplicate/hash mismatch")
            seen_case.add(case_id)
            seen_artifact.add(artifact_key)
            benchmark = decode_benchmark_spec(item["benchmark"])
            if len(benchmark.modules) != 1 or blueprint_from_module(benchmark.modules[0]) != blueprint:
                raise _error(f"manifest.cases[{index}] case_id and benchmark differ")
            binary_path = _relative(root, item["binary_relpath"], f"cases[{index}].binary_relpath")
            source_path = _relative(root, item["source_relpath"], f"cases[{index}].source_relpath")
            metadata_path = _relative(root, item["metadata_relpath"], f"cases[{index}].metadata_relpath")
            for path, expected, label in ((binary_path, item["binary_sha256"], "binary"), (source_path, item["source_sha256"], "source")):
                if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                    raise _error(f"manifest.cases[{index}] {label} checksum mismatch")
            if not metadata_path.is_file():
                raise _error(f"manifest.cases[{index}] metadata is missing")
            source = SourceArtifact(benchmark.benchmark_id, source_path, metadata_path, item["source_sha256"])
            binary = BinaryArtifact(benchmark.benchmark_id, binary_path, item["binary_sha256"], source, item["toolchain_profile_id"], tuple(item["compile_command"]))
            log_path = _relative(root, item["log_relpath"], f"cases[{index}].log_relpath")
            checksum_path = _relative(root, item["checksum_relpath"], f"cases[{index}].checksum_relpath")
            error = None
            raw_run = None
            if not log_path.is_file():
                error = _item_error("expected combined log is missing", benchmark.benchmark_id)
            elif not checksum_path.is_file():
                error = _item_error("log checksum file is missing", benchmark.benchmark_id)
            else:
                checksum_match = _CHECKSUM.fullmatch(checksum_path.read_text(encoding="utf-8"))
                actual = hashlib.sha256(log_path.read_bytes()).hexdigest()
                if checksum_match is None or checksum_match.group(1) != actual or checksum_match.group(2) != log_path.name:
                    error = _item_error("log checksum is malformed or does not match", benchmark.benchmark_id)
                else:
                    raw_run = RawRunArtifact(str(uuid.uuid4()), benchmark.benchmark_id, log_path.parent, log_path, 0, None)
            imported.append(OfflineImportedCase(case_id, artifact_key, benchmark, binary, raw_run, error))
        return OfflineBundleReadResult(str(payload["suite_id"]), metrics, options, tuple(imported))

