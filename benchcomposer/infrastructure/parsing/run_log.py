from __future__ import annotations

import json
from dataclasses import dataclass
from types import MappingProxyType

from benchcomposer.config.models import MetricProfile
from benchcomposer.domain.artifacts import RawRunArtifact
from benchcomposer.domain.errors import ErrorContext, LogProtocolError
from benchcomposer.domain.results import ParsedEventGroup, ParsedRound, ParsedRun, ProtocolRecord
from benchcomposer.infrastructure.parsing.perf_stat import (
    canonicalize_events,
    normalize_event_group,
    parse_perf_stat_group,
)
from benchcomposer.infrastructure.parsing.protocol import parse_protocol_records


def _error(message: str) -> LogProtocolError:
    return LogProtocolError(message, context=ErrorContext(stage="protocol"))


@dataclass(frozen=True, slots=True)
class _FramedGroup:
    round_index: int
    group_index: int
    events: tuple[str, ...]
    text: str
    benchmark_exit: int
    collector_exit: int


def _frame(text: str) -> tuple[_FramedGroup, ...]:
    groups: list[_FramedGroup] = []
    current: tuple[int, int, tuple[str, ...], list[str]] | None = None
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.startswith("BCPERF "):
            if current is not None:
                current[3].append(line)
            continue
        try:
            payload = json.loads(line[len("BCPERF ") :])
        except json.JSONDecodeError as exc:
            raise _error(f"line {line_number}: invalid BCPERF JSON") from exc
        if not isinstance(payload, dict) or payload.get("schema_version") != 1:
            raise _error(f"line {line_number}: invalid BCPERF schema")
        kind = payload.get("type")
        if kind == "group_start":
            if set(payload) != {"schema_version", "type", "round", "group", "events"} or current is not None:
                raise _error(f"line {line_number}: malformed or nested group_start")
            events = payload["events"]
            if not isinstance(events, list) or not events or not all(isinstance(event, str) for event in events):
                raise _error(f"line {line_number}: events must be a non-empty string array")
            round_index = payload["round"]
            group_index = payload["group"]
            if isinstance(round_index, bool) or not isinstance(round_index, int) or round_index < 1:
                raise _error(f"line {line_number}: round must start at 1")
            if isinstance(group_index, bool) or not isinstance(group_index, int) or group_index < 1:
                raise _error(f"line {line_number}: group must start at 1")
            current = (round_index, group_index, tuple(events), [])
        elif kind == "group_end":
            if set(payload) != {"schema_version", "type", "round", "group", "benchmark_exit", "collector_exit"} or current is None:
                raise _error(f"line {line_number}: malformed group_end")
            round_index, group_index, events, lines = current
            if payload["round"] != round_index or payload["group"] != group_index:
                raise _error(f"line {line_number}: group_start/group_end mismatch")
            benchmark_exit = payload["benchmark_exit"]
            collector_exit = payload["collector_exit"]
            if any(isinstance(value, bool) or not isinstance(value, int) for value in (benchmark_exit, collector_exit)):
                raise _error(f"line {line_number}: exit values must be integers")
            groups.append(_FramedGroup(round_index, group_index, events, "\n".join(lines), benchmark_exit, collector_exit))
            current = None
        else:
            raise _error(f"line {line_number}: unknown BCPERF record type")
    if current is not None:
        raise _error("combined log ends inside a perf group")
    if not groups:
        raise _error("combined log contains no perf groups")
    return tuple(groups)


def _runtime_values(records: tuple[ProtocolRecord, ...], benchmark_id: str):
    if any(record.benchmark_id != benchmark_id for record in records):
        raise _error("BCLOG benchmark_id does not match RawRunArtifact")
    if any(record.record_type == "error" for record in records):
        raise _error("benchmark emitted an error record")
    required = {name: [index for index, record in enumerate(records) if record.record_type == name] for name in ("ready", "started", "completed")}
    if any(len(indices) != 1 for indices in required.values()):
        raise _error("each group must contain exactly one ready, started, and completed record")
    ready, started, completed = (required[name][0] for name in ("ready", "started", "completed"))
    if not ready < started < completed:
        raise _error("ready/started/completed records are out of order")
    if any(record.record_type == "memory_region" and index > ready for index, record in enumerate(records)):
        raise _error("memory_region records must precede ready")
    started_fields = records[started].fields
    completed_fields = records[completed].fields
    values = (
        started_fields.get("requested_iterations"),
        started_fields.get("warmup_iterations"),
        completed_fields.get("completed_iterations"),
        completed_fields.get("bench_seconds"),
    )
    if any(isinstance(value, bool) for value in values):
        raise _error("runtime numeric fields have invalid bool values")
    requested, warmup, completed_count, seconds = values
    if not isinstance(requested, int) or not isinstance(warmup, int) or not isinstance(completed_count, int) or not isinstance(seconds, (int, float)):
        raise _error("runtime records are missing required numeric fields")
    return requested, warmup, completed_count, float(seconds)


class CombinedRunLogParser:
    def parse(self, raw_run: RawRunArtifact, metrics: MetricProfile) -> ParsedRun:
        try:
            text = raw_run.combined_log_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise _error(f"could not read combined log: {exc}") from exc
        framed = _frame(text)
        expected_sequence: list[tuple[int, int]] = []
        for group in framed:
            expected_sequence.append((group.round_index, group.group_index))
        round_ids = sorted(set(group.round_index for group in framed))
        if round_ids != list(range(1, len(round_ids) + 1)):
            raise _error("round indexes are not contiguous from 1")
        parsed_rounds: list[ParsedRound] = []
        global_runtime = None
        for round_index in round_ids:
            raw_groups = [group for group in framed if group.round_index == round_index]
            if [group.group_index for group in raw_groups] != list(range(1, len(metrics.event_groups) + 1)):
                raise _error(f"round {round_index}: group indexes do not match metric profile")
            parsed_groups: list[ParsedEventGroup] = []
            canonical_groups = []
            runtime_values = []
            for group, expected_events in zip(raw_groups, metrics.event_groups):
                if group.events != expected_events:
                    raise _error(f"round {round_index} group {group.group_index}: event list mismatch")
                if group.benchmark_exit != 0 or group.collector_exit != 0:
                    raise _error(f"round {round_index} group {group.group_index}: nonzero process exit")
                records = parse_protocol_records(group.text)
                values = _runtime_values(records, raw_run.benchmark_id)
                runtime_values.append(values)
                raw_counts = parse_perf_stat_group(group.text, expected_events)
                canonical = canonicalize_events(raw_counts, metrics)
                canonical_groups.append(canonical)
                parsed_groups.append(
                    ParsedEventGroup(round_index, group.group_index, expected_events, raw_counts, records, group.benchmark_exit, group.collector_exit)
                )
            if any(values[:3] != runtime_values[0][:3] for values in runtime_values[1:]):
                raise _error(f"round {round_index}: groups disagree on iteration counts")
            reference = canonical_groups[0].get(metrics.normalize_to_event)
            if reference is None or reference == 0:
                raise _error(f"round {round_index}: invalid first-group reference")
            merged: dict[str, int | None] = {metrics.normalize_to_event: reference}
            for canonical in canonical_groups:
                normalized = normalize_event_group(canonical, reference_event=metrics.normalize_to_event, reference_value=reference)
                for event, value in normalized.items():
                    if event == metrics.normalize_to_event:
                        continue
                    if event in merged:
                        raise _error(f"round {round_index}: canonical event {event!r} appears in multiple groups")
                    merged[event] = value
            if set(merged) != set(metrics.canonical_events):
                raise _error(f"round {round_index}: normalized events do not match canonical profile")
            requested, warmup, completed, seconds = runtime_values[0]
            signature = (requested, warmup, completed)
            if global_runtime is None:
                global_runtime = signature
            elif signature != global_runtime:
                raise _error("rounds disagree on iteration counts")
            parsed_rounds.append(
                ParsedRound(round_index, tuple(parsed_groups), MappingProxyType({event: merged[event] for event in metrics.canonical_events}), completed, seconds)
            )
        return ParsedRun(raw_run.run_id, raw_run.benchmark_id, tuple(parsed_rounds))

