from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from types import MappingProxyType

from benchcomposer.config.models import MetricProfile
from benchcomposer.domain.errors import ErrorContext, MetricError


def _error(message: str) -> MetricError:
    return MetricError(message, context=ErrorContext(stage="metric"))


def _parse_value(text: str) -> int | None:
    normalized = " ".join(text.strip().lower().split())
    if normalized in ("<not counted>", "<not supported>", "not counted", "not supported"):
        return None
    compact = normalized.replace(",", "").replace(" ", "")
    try:
        value = int(compact, 10)
    except ValueError as exc:
        raise _error(f"invalid counter value {text!r}") from exc
    if value < 0:
        raise _error(f"counter value must not be negative: {text!r}")
    return value


def _match_line(line: str, event: str) -> str | None:
    stripped = line.strip()
    if ";;" in stripped:
        parts = stripped.split(";;")
        if len(parts) >= 2 and parts[1].strip() == event:
            return parts[0].strip()
    if stripped.endswith(event):
        prefix = stripped[: -len(event)].strip()
        if prefix:
            return prefix
    if stripped.startswith(event):
        suffix = stripped[len(event) :].strip()
        if suffix:
            return suffix
    return None


def parse_perf_stat_group(
    text: str,
    expected_events: tuple[str, ...],
):
    found: dict[str, int | None] = {}
    for line in text.splitlines():
        for event in expected_events:
            value_text = _match_line(line, event)
            if value_text is None:
                continue
            if event in found:
                raise _error(f"event {event!r} appears more than once")
            found[event] = _parse_value(value_text)
    missing = [event for event in expected_events if event not in found]
    if missing:
        raise _error(f"perf group is missing events: {missing}")
    return MappingProxyType({event: found[event] for event in expected_events})


def canonicalize_events(raw, profile: MetricProfile):
    result: dict[str, int | None] = {}
    for event, value in raw.items():
        if event not in profile.event_aliases:
            raise _error(f"event {event!r} has no configured alias")
        canonical = profile.event_aliases[event]
        if canonical in result:
            raise _error(f"canonical event {canonical!r} appears twice in a group")
        result[canonical] = value
    return MappingProxyType(result)


def normalize_event_group(
    group,
    *,
    reference_event: str,
    reference_value: int,
):
    current = group.get(reference_event)
    if current is None or current == 0 or reference_value <= 0:
        raise _error(f"reference event {reference_event!r} is missing, not counted, or zero")
    result: dict[str, int | None] = {}
    for event, value in group.items():
        if event == reference_event:
            result[event] = reference_value
        elif value is None:
            result[event] = None
        else:
            result[event] = int(
                (Decimal(value) * Decimal(reference_value) / Decimal(current)).quantize(
                    Decimal("1"), rounding=ROUND_HALF_UP
                )
            )
    return MappingProxyType(result)


