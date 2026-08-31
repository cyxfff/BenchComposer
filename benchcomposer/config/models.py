from __future__ import annotations

import math
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Mapping

from benchcomposer.domain.enums import CollectorKind, TargetKind
from benchcomposer.domain.errors import ConfigError, ErrorContext
from benchcomposer.domain.metrics import CANONICAL_RAW_EVENTS
from benchcomposer.domain.module import PUBLIC_ID_PATTERN


@dataclass(frozen=True, slots=True)
class ToolchainProfile:
    profile_id: str
    compiler: str
    target: str | None
    sysroot: Path | None
    optimization_level: int
    cflags: tuple[str, ...]
    ldflags: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "cflags", tuple(self.cflags))
        object.__setattr__(self, "ldflags", tuple(self.ldflags))


@dataclass(frozen=True, slots=True)
class LocalTargetProfile:
    profile_id: str
    kind: TargetKind
    workdir: Path
    perf_command: str
    taskset_command: str
    collector_start_grace_seconds: float
    timeout_seconds: float


@dataclass(frozen=True, slots=True)
class HdcTargetProfile:
    profile_id: str
    kind: TargetKind
    remote_workdir: str
    hdc_path: Path
    hdc_target: str | None
    collector_kind: CollectorKind
    collector_command: str
    taskset_command: str
    checksum_command: str
    timeout_command: str
    collector_start_grace_seconds: float
    timeout_seconds: float


TargetProfile = LocalTargetProfile | HdcTargetProfile


@dataclass(frozen=True, slots=True)
class MetricProfile:
    profile_id: str
    canonical_events: tuple[str, ...]
    event_groups: tuple[tuple[str, ...], ...]
    event_aliases: Mapping[str, str]
    normalize_to_event: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "canonical_events", tuple(self.canonical_events))
        object.__setattr__(self, "event_groups", tuple(tuple(group) for group in self.event_groups))
        object.__setattr__(self, "event_aliases", MappingProxyType(dict(self.event_aliases)))


@dataclass(frozen=True, slots=True)
class AppSettings:
    project_root: Path
    artifact_root: Path
    matplotlib_style: str
    toolchains: Mapping[str, ToolchainProfile]
    targets: Mapping[str, TargetProfile]
    metrics: Mapping[str, MetricProfile]

    def __post_init__(self) -> None:
        object.__setattr__(self, "toolchains", MappingProxyType(dict(self.toolchains)))
        object.__setattr__(self, "targets", MappingProxyType(dict(self.targets)))
        object.__setattr__(self, "metrics", MappingProxyType(dict(self.metrics)))


_REMOTE_COMMAND = re.compile(r"^[A-Za-z0-9_./-]+$")


def _error(path: str, detail: str) -> ConfigError:
    return ConfigError(f"{path}: {detail}", context=ErrorContext(stage="config"))


def _profile_id(value: str, path: str) -> None:
    if PUBLIC_ID_PATTERN.fullmatch(value) is None:
        raise _error(path, "must match ^[a-z][a-z0-9_]{0,63}$")


def _validate_host_executable(value: str, path: str) -> None:
    if "/" in value:
        candidate = Path(value)
        if not candidate.is_absolute() or not candidate.is_file() or not os.access(candidate, os.X_OK):
            raise _error(path, "must be an executable absolute path")
    elif shutil.which(value) is None:
        raise _error(path, f"executable {value!r} was not found on PATH")


def validate_settings(settings: AppSettings) -> None:
    if not settings.project_root.is_absolute() or not settings.project_root.is_dir():
        raise _error("project_root", "must be an existing absolute directory")
    if not settings.artifact_root.is_absolute():
        raise _error("artifact_root", "must be absolute")
    try:
        settings.artifact_root.relative_to(settings.project_root)
    except ValueError:
        raise _error("artifact_root", "must be inside project_root") from None
    if not settings.matplotlib_style:
        raise _error("matplotlib_style", "must not be empty")
    if not settings.toolchains:
        raise _error("toolchains", "must not be empty")
    if not settings.targets:
        raise _error("targets", "must not be empty")
    if not settings.metrics:
        raise _error("metrics", "must not be empty")

    for key, toolchain_profile in settings.toolchains.items():
        _profile_id(key, f"toolchains.{key}")
        if toolchain_profile.profile_id != key:
            raise _error(f"toolchains.{key}.profile_id", "must equal mapping key")
        _validate_host_executable(toolchain_profile.compiler, f"toolchains.{key}.compiler")
        if toolchain_profile.sysroot is not None and (not toolchain_profile.sysroot.is_absolute() or not toolchain_profile.sysroot.is_dir()):
            raise _error(f"toolchains.{key}.sysroot", "must be an existing absolute directory")
        if isinstance(toolchain_profile.optimization_level, bool) or not 0 <= toolchain_profile.optimization_level <= 3:
            raise _error(f"toolchains.{key}.optimization_level", "must be in [0, 3]")
        if not all(isinstance(flag, str) and flag for flag in toolchain_profile.cflags + toolchain_profile.ldflags):
            raise _error(f"toolchains.{key}", "flags must be non-empty strings")

    for key, target_profile in settings.targets.items():
        _profile_id(key, f"targets.{key}")
        if target_profile.profile_id != key:
            raise _error(f"targets.{key}.profile_id", "must equal mapping key")
        if not math.isfinite(target_profile.collector_start_grace_seconds) or not 0.01 <= target_profile.collector_start_grace_seconds <= 5.0:
            raise _error(f"targets.{key}.collector_start_grace_seconds", "must be in [0.01, 5.0]")
        if not math.isfinite(target_profile.timeout_seconds) or target_profile.timeout_seconds <= 0:
            raise _error(f"targets.{key}.timeout_seconds", "must be > 0")
        if isinstance(target_profile, LocalTargetProfile):
            if target_profile.kind is not TargetKind.LOCAL:
                raise _error(f"targets.{key}.kind", "must be local")
            if not target_profile.workdir.is_absolute():
                raise _error(f"targets.{key}.workdir", "must be absolute")
            _validate_host_executable(target_profile.perf_command, f"targets.{key}.perf_command")
            _validate_host_executable(target_profile.taskset_command, f"targets.{key}.taskset_command")
        else:
            if target_profile.kind is not TargetKind.HDC:
                raise _error(f"targets.{key}.kind", "must be hdc")
            if not target_profile.hdc_path.is_absolute() or not target_profile.hdc_path.is_file() or not os.access(target_profile.hdc_path, os.X_OK):
                raise _error(f"targets.{key}.hdc_path", "must be an executable absolute path")
            if not target_profile.remote_workdir.startswith("/") or "\x00" in target_profile.remote_workdir or "\n" in target_profile.remote_workdir:
                raise _error(f"targets.{key}.remote_workdir", "must be a safe POSIX absolute path")
            parts = PurePosixPath(target_profile.remote_workdir).parts
            if ".." in parts:
                raise _error(f"targets.{key}.remote_workdir", "must not contain '..'")
            if target_profile.hdc_target is not None and (
                not target_profile.hdc_target or any(character.isspace() or ord(character) < 32 for character in target_profile.hdc_target)
            ):
                raise _error(f"targets.{key}.hdc_target", "must be a non-empty single-line selector")
            for field in ("collector_command", "taskset_command", "checksum_command", "timeout_command"):
                command = getattr(target_profile, field)
                if _REMOTE_COMMAND.fullmatch(command) is None:
                    raise _error(f"targets.{key}.{field}", "contains forbidden shell characters")

    canonical_positions = {event: index for index, event in enumerate(CANONICAL_RAW_EVENTS)}
    for key, metric_profile in settings.metrics.items():
        _profile_id(key, f"metrics.{key}")
        if metric_profile.profile_id != key:
            raise _error(f"metrics.{key}.profile_id", "must equal mapping key")
        if not metric_profile.canonical_events or len(set(metric_profile.canonical_events)) != len(metric_profile.canonical_events):
            raise _error(f"metrics.{key}.canonical_events", "must be non-empty and unique")
        if any(event not in canonical_positions for event in metric_profile.canonical_events):
            raise _error(f"metrics.{key}.canonical_events", "contains an unregistered event")
        positions = [canonical_positions[event] for event in metric_profile.canonical_events]
        if positions != sorted(positions):
            raise _error(f"metrics.{key}.canonical_events", "must preserve canonical event order")
        if not metric_profile.event_groups or any(not group for group in metric_profile.event_groups):
            raise _error(f"metrics.{key}.event_groups", "must contain non-empty groups")
        flat = [event for group in metric_profile.event_groups for event in group]
        if len(set(metric_profile.event_aliases)) != len(metric_profile.event_aliases) or set(metric_profile.event_aliases) != set(flat):
            raise _error(f"metrics.{key}.event_aliases", "keys must exactly equal the event group event set")
        if metric_profile.normalize_to_event not in metric_profile.canonical_events:
            raise _error(f"metrics.{key}.normalize_to_event", "must be canonical")
        non_reference_counts = {event: 0 for event in metric_profile.canonical_events if event != metric_profile.normalize_to_event}
        for group_index, group in enumerate(metric_profile.event_groups):
            if len(set(group)) != len(group):
                raise _error(f"metrics.{key}.event_groups[{group_index}]", "contains duplicates")
            aliases = [metric_profile.event_aliases[event] for event in group]
            if aliases.count(metric_profile.normalize_to_event) != 1:
                raise _error(f"metrics.{key}.event_groups[{group_index}]", "must contain the reference exactly once")
            for event in aliases:
                if event not in metric_profile.canonical_events:
                    raise _error(f"metrics.{key}.event_aliases", "maps to an unused canonical event")
                if event != metric_profile.normalize_to_event:
                    non_reference_counts[event] += 1
        if any(count != 1 for count in non_reference_counts.values()):
            raise _error(f"metrics.{key}.event_groups", "must cover every non-reference canonical event exactly once")
