from __future__ import annotations

import tomllib
from collections.abc import Mapping, Sequence
from pathlib import Path

from benchcomposer.config.models import (
    AppSettings,
    HdcTargetProfile,
    LocalTargetProfile,
    MetricProfile,
    ToolchainProfile,
    validate_settings,
)
from benchcomposer.domain.enums import CollectorKind, TargetKind
from benchcomposer.domain.errors import ConfigError, ErrorContext


def _error(path: str, detail: str, cause: BaseException | None = None) -> ConfigError:
    return ConfigError(
        f"{path}: {detail}", context=ErrorContext(stage="config"), cause=cause
    )


def _table(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise _error(path, "must be a TOML table")
    return value


def _exact(value: Mapping[str, object], expected: set[str], optional: set[str], path: str) -> None:
    missing = expected - set(value)
    extra = set(value) - expected - optional
    if missing or extra:
        raise _error(path, f"field mismatch missing={sorted(missing)} extra={sorted(extra)}")


def _text(value: object, path: str) -> str:
    if not isinstance(value, str) or not value:
        raise _error(path, "must be a non-empty string")
    return value


def _integer(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _error(path, "must be an integer")
    return value


def _float(value: object, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _error(path, "must be a number")
    return float(value)


def _strings(value: object, path: str) -> tuple[str, ...]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise _error(path, "must be an array")
    return tuple(_text(item, f"{path}[{index}]") for index, item in enumerate(value))


def _read(path: Path) -> Mapping[str, object]:
    try:
        with path.open("rb") as handle:
            value = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise _error(str(path), "could not read TOML", exc) from exc
    if value.get("schema_version") != 1:
        raise _error(str(path), "schema_version must be integer 1")
    return value


def _resolve_path(value: str, root: Path) -> Path:
    path = Path(value)
    return (path if path.is_absolute() else root / path).resolve(strict=False)


def _resolve_command(value: str, root: Path) -> str:
    if "/" not in value:
        return value
    return str(_resolve_path(value, root))


def load_settings(config_dir: Path) -> AppSettings:
    try:
        root = Path(config_dir).resolve(strict=True)
    except OSError as exc:
        raise _error("config_dir", "must be an existing directory", exc) from exc
    if not root.is_dir():
        raise _error("config_dir", "must be a directory")

    project_doc = _read(root / "project.toml")
    toolchain_doc = _read(root / "toolchains.toml")
    target_doc = _read(root / "targets.toml")
    metric_doc = _read(root / "metrics.toml")

    _exact(project_doc, {"schema_version", "project_root", "paths", "reports"}, set(), "project.toml")
    paths = _table(project_doc["paths"], "project.toml.paths")
    reports = _table(project_doc["reports"], "project.toml.reports")
    _exact(paths, {"artifact_root"}, set(), "project.toml.paths")
    _exact(reports, {"matplotlib_style"}, set(), "project.toml.reports")
    project_root = _resolve_path(_text(project_doc["project_root"], "project.toml.project_root"), root)
    artifact_root = _resolve_path(_text(paths["artifact_root"], "project.toml.paths.artifact_root"), project_root)

    _exact(toolchain_doc, {"schema_version", "toolchains"}, set(), "toolchains.toml")
    raw_toolchains = _table(toolchain_doc["toolchains"], "toolchains.toml.toolchains")
    toolchains: dict[str, ToolchainProfile] = {}
    for profile_id, raw_value in raw_toolchains.items():
        path = f"toolchains.toml.toolchains.{profile_id}"
        value = _table(raw_value, path)
        _exact(value, {"compiler", "optimization_level", "cflags", "ldflags"}, {"target", "sysroot"}, path)
        target = value.get("target")
        sysroot = value.get("sysroot")
        toolchains[profile_id] = ToolchainProfile(
            profile_id=profile_id,
            compiler=_resolve_command(_text(value["compiler"], f"{path}.compiler"), project_root),
            target=None if target is None else _text(target, f"{path}.target"),
            sysroot=None if sysroot is None else _resolve_path(_text(sysroot, f"{path}.sysroot"), project_root),
            optimization_level=_integer(value["optimization_level"], f"{path}.optimization_level"),
            cflags=_strings(value["cflags"], f"{path}.cflags"),
            ldflags=_strings(value["ldflags"], f"{path}.ldflags"),
        )

    _exact(target_doc, {"schema_version", "targets"}, set(), "targets.toml")
    raw_targets = _table(target_doc["targets"], "targets.toml.targets")
    targets: dict[str, LocalTargetProfile | HdcTargetProfile] = {}
    local_fields = {"kind", "workdir", "perf_command", "taskset_command", "collector_start_grace_seconds", "timeout_seconds"}
    hdc_required = {
        "kind", "remote_workdir", "hdc_path", "collector_kind", "collector_command", "taskset_command",
        "checksum_command", "timeout_command", "collector_start_grace_seconds", "timeout_seconds",
    }
    for profile_id, raw_value in raw_targets.items():
        path = f"targets.toml.targets.{profile_id}"
        value = _table(raw_value, path)
        kind_text = _text(value.get("kind"), f"{path}.kind")
        if kind_text == "local":
            _exact(value, local_fields, set(), path)
            targets[profile_id] = LocalTargetProfile(
                profile_id=profile_id,
                kind=TargetKind.LOCAL,
                workdir=_resolve_path(_text(value["workdir"], f"{path}.workdir"), project_root),
                perf_command=_resolve_command(_text(value["perf_command"], f"{path}.perf_command"), project_root),
                taskset_command=_resolve_command(_text(value["taskset_command"], f"{path}.taskset_command"), project_root),
                collector_start_grace_seconds=_float(value["collector_start_grace_seconds"], f"{path}.collector_start_grace_seconds"),
                timeout_seconds=_float(value["timeout_seconds"], f"{path}.timeout_seconds"),
            )
        elif kind_text == "hdc":
            _exact(value, hdc_required, {"hdc_target"}, path)
            selector = value.get("hdc_target")
            try:
                collector_kind = CollectorKind(_text(value["collector_kind"], f"{path}.collector_kind"))
            except ValueError as exc:
                raise _error(f"{path}.collector_kind", "must be perf or hiperf", exc) from exc
            targets[profile_id] = HdcTargetProfile(
                profile_id=profile_id,
                kind=TargetKind.HDC,
                remote_workdir=_text(value["remote_workdir"], f"{path}.remote_workdir"),
                hdc_path=_resolve_path(_text(value["hdc_path"], f"{path}.hdc_path"), project_root),
                hdc_target=None if selector is None else _text(selector, f"{path}.hdc_target"),
                collector_kind=collector_kind,
                collector_command=_text(value["collector_command"], f"{path}.collector_command"),
                taskset_command=_text(value["taskset_command"], f"{path}.taskset_command"),
                checksum_command=_text(value["checksum_command"], f"{path}.checksum_command"),
                timeout_command=_text(value["timeout_command"], f"{path}.timeout_command"),
                collector_start_grace_seconds=_float(value["collector_start_grace_seconds"], f"{path}.collector_start_grace_seconds"),
                timeout_seconds=_float(value["timeout_seconds"], f"{path}.timeout_seconds"),
            )
        else:
            raise _error(f"{path}.kind", "must be local or hdc")

    _exact(metric_doc, {"schema_version", "metrics"}, set(), "metrics.toml")
    raw_metrics = _table(metric_doc["metrics"], "metrics.toml.metrics")
    metrics: dict[str, MetricProfile] = {}
    for profile_id, raw_value in raw_metrics.items():
        path = f"metrics.toml.metrics.{profile_id}"
        value = _table(raw_value, path)
        _exact(value, {"canonical_events", "event_groups", "normalize_to_event", "event_aliases"}, set(), path)
        raw_groups = value["event_groups"]
        if isinstance(raw_groups, (str, bytes)) or not isinstance(raw_groups, Sequence):
            raise _error(f"{path}.event_groups", "must be an array of arrays")
        aliases = _table(value["event_aliases"], f"{path}.event_aliases")
        metrics[profile_id] = MetricProfile(
            profile_id=profile_id,
            canonical_events=_strings(value["canonical_events"], f"{path}.canonical_events"),
            event_groups=tuple(_strings(group, f"{path}.event_groups[{index}]") for index, group in enumerate(raw_groups)),
            event_aliases={key: _text(item, f"{path}.event_aliases.{key}") for key, item in aliases.items()},
            normalize_to_event=_text(value["normalize_to_event"], f"{path}.normalize_to_event"),
        )

    settings = AppSettings(
        project_root=project_root,
        artifact_root=artifact_root,
        matplotlib_style=_text(reports["matplotlib_style"], "project.toml.reports.matplotlib_style"),
        toolchains=toolchains,
        targets=targets,
        metrics=metrics,
    )
    validate_settings(settings)
    return settings
