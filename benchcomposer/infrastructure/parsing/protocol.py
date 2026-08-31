from __future__ import annotations

import json
from types import MappingProxyType

from benchcomposer.domain.errors import ErrorContext, LogProtocolError
from benchcomposer.domain.results import ProtocolRecord


def _error(message: str) -> LogProtocolError:
    return LogProtocolError(message, context=ErrorContext(stage="protocol"))


def parse_protocol_records(text: str) -> tuple[ProtocolRecord, ...]:
    records: list[ProtocolRecord] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.startswith("BCLOG "):
            continue
        try:
            payload = json.loads(line[len("BCLOG ") :])
        except json.JSONDecodeError as exc:
            raise _error(f"line {line_number}: invalid BCLOG JSON ({exc})") from exc
        if not isinstance(payload, dict) or not all(isinstance(key, str) for key in payload):
            raise _error(f"line {line_number}: BCLOG payload must be an object")
        if payload.get("schema_version") != 1:
            raise _error(f"line {line_number}: schema_version must be 1")
        record_type = payload.get("type")
        benchmark_id = payload.get("benchmark_id")
        if not isinstance(record_type, str) or not isinstance(benchmark_id, str):
            raise _error(f"line {line_number}: type and benchmark_id must be strings")
        fields = {
            key: value
            for key, value in payload.items()
            if key not in ("schema_version", "type", "benchmark_id")
        }
        if any(isinstance(value, (dict, list)) for value in fields.values()):
            raise _error(f"line {line_number}: protocol fields must be JSON scalars")
        records.append(
            ProtocolRecord(
                schema_version=1,
                record_type=record_type,
                benchmark_id=benchmark_id,
                line_number=line_number,
                fields=MappingProxyType(fields),
            )
        )
    return tuple(records)

