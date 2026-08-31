from __future__ import annotations

import hashlib
import json
import os
import shutil
import uuid
from pathlib import Path

from benchcomposer.application.ports import OfflinePackCase
from benchcomposer.config.models import HdcTargetProfile, MetricProfile
from benchcomposer.domain.artifacts import OfflineBundleArtifact
from benchcomposer.domain.case import blueprint_from_module, case_artifact_key, encode_case_id
from benchcomposer.domain.errors import ErrorContext, SerializationError
from benchcomposer.domain.requests import RunOptions
from benchcomposer.domain.serialization import encode_benchmark_spec
from benchcomposer.infrastructure.runners.target_script import render_target_run_script


def _atomic_text(path: Path, text: str, *, encoding: str = "utf-8") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    temporary.write_text(text, encoding=encoding)
    temporary.replace(path)


def _atomic_copy(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
    shutil.copy2(source, temporary)
    temporary.replace(target)


def _metric_payload(profile: MetricProfile) -> dict[str, object]:
    return {
        "profile_id": profile.profile_id,
        "canonical_events": list(profile.canonical_events),
        "event_groups": [list(group) for group in profile.event_groups],
        "event_aliases": dict(profile.event_aliases),
        "normalize_to_event": profile.normalize_to_event,
    }


def _options_payload(options: RunOptions) -> dict[str, object]:
    return {
        "iterations": options.iterations,
        "warmup_iterations": options.warmup_iterations,
        "rounds": options.rounds,
        "cpu_core": options.cpu_core,
        "timeout_seconds": options.timeout_seconds,
    }


class FilesystemOfflineBundlePackager:
    def package(
        self,
        *,
        bundle_id: str,
        suite_id: str,
        cases: tuple[OfflinePackCase, ...],
        metrics: MetricProfile,
        target: HdcTargetProfile,
        options: RunOptions,
        output_dir: Path,
    ) -> OfflineBundleArtifact:
        root = Path(output_dir).resolve(strict=False)
        if root.exists() and any(root.iterdir()):
            raise SerializationError(
                f"offline bundle directory is not empty: {root}",
                context=ErrorContext(stage="offline_package", artifact_path=root),
            )
        root.mkdir(parents=True, exist_ok=True)
        (root / "logs").mkdir(exist_ok=True)
        manifest_cases = []
        tsv = ["artifact_key\tcase_id\tbinary\tlog\tchecksum_file\titerations\twarmup\trounds\tcpu_core\ttimeout_seconds"]
        resolved_iterations = options.iterations
        resolved_warmup = options.warmup_iterations
        if resolved_iterations is None or resolved_warmup is None:
            raise SerializationError("offline packager requires resolved iterations/warmup", context=ErrorContext(stage="offline_package"))
        timeout = options.timeout_seconds if options.timeout_seconds is not None else target.timeout_seconds
        seen: set[str] = set()
        for case in cases:
            if case.artifact_key in seen:
                raise SerializationError("duplicate offline artifact_key", context=ErrorContext(stage="offline_package"))
            seen.add(case.artifact_key)
            if case.artifact_key != case_artifact_key(case.case_id):
                raise SerializationError("offline case artifact_key hash mismatch", context=ErrorContext(stage="offline_package"))
            if len(case.benchmark.modules) != 1 or encode_case_id(blueprint_from_module(case.benchmark.modules[0])) != case.case_id:
                raise SerializationError("offline case_id and benchmark mismatch", context=ErrorContext(stage="offline_package"))
            binary_rel = f"bin/{case.artifact_key}/program"
            source_rel = f"src/{case.artifact_key}/program.c"
            metadata_rel = f"src/{case.artifact_key}/program.metadata.json"
            log_rel = f"logs/{case.artifact_key}.log"
            checksum_rel = f"logs/{case.artifact_key}.sha256"
            _atomic_copy(case.binary.binary_path, root / binary_rel)
            _atomic_copy(case.binary.source.source_path, root / source_rel)
            _atomic_copy(case.binary.source.metadata_path, root / metadata_rel)
            os.chmod(root / binary_rel, 0o755)
            manifest_cases.append(
                {
                    "artifact_key": case.artifact_key,
                    "case_id": case.case_id,
                    "benchmark": encode_benchmark_spec(case.benchmark),
                    "toolchain_profile_id": case.binary.toolchain_profile_id,
                    "compile_command": list(case.binary.compile_command),
                    "binary_relpath": binary_rel,
                    "binary_sha256": case.binary.sha256,
                    "source_relpath": source_rel,
                    "source_sha256": case.binary.source.sha256,
                    "metadata_relpath": metadata_rel,
                    "log_relpath": log_rel,
                    "checksum_relpath": checksum_rel,
                    "cpu_core": case.cpu_core,
                }
            )
            tsv.append(
                f"{case.artifact_key}\t{case.case_id}\t{binary_rel}\t{log_rel}\t{checksum_rel}\t{resolved_iterations}\t{resolved_warmup}\t{options.rounds}\t{case.cpu_core}\t{timeout}"
            )
        manifest = {
            "schema_version": 1,
            "bundle_id": bundle_id,
            "suite_id": suite_id,
            "metric_profile": _metric_payload(metrics),
            "run_options": _options_payload(options),
            "target_script_profile": {
                "collector_kind": target.collector_kind.value,
                "collector_command": target.collector_command,
                "taskset_command": target.taskset_command,
                "checksum_command": target.checksum_command,
                "timeout_command": target.timeout_command,
                "collector_start_grace_seconds": target.collector_start_grace_seconds,
                "timeout_seconds": target.timeout_seconds,
            },
            "cases": manifest_cases,
        }
        manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"
        _atomic_text(root / "manifest.json", manifest_text)
        manifest_sha = hashlib.sha256(manifest_text.encode("utf-8")).hexdigest()
        _atomic_text(root / "manifest.sha256", f"{manifest_sha}  manifest.json\n")
        _atomic_text(root / "manifest.tsv", "\n".join(tsv) + "\n")
        _atomic_text(
            root / "event_groups.tsv",
            "group\tcomma_events\tjson_events\n"
            + "\n".join(
                f"{index}\t{','.join(group)}\t{json.dumps(list(group), separators=(',', ':'))}"
                for index, group in enumerate(metrics.event_groups, start=1)
            )
            + "\n",
        )
        _atomic_text(root / "run.sh", render_target_run_script(target))
        os.chmod(root / "run.sh", 0o755)
        _atomic_text(
            root / "settings.snapshot.json",
            json.dumps(
                {
                    "schema_version": 1,
                    "metric_profile": _metric_payload(metrics),
                    "target_script_profile": manifest["target_script_profile"],
                    "run_options": _options_payload(options),
                },
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
                allow_nan=False,
            )
            + "\n",
        )
        return OfflineBundleArtifact(bundle_id, root, root / "manifest.json", manifest_sha)

