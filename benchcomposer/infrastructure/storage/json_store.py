from __future__ import annotations

import dataclasses
import json
import math
import uuid
from collections.abc import Mapping
from enum import Enum
from pathlib import Path

from benchcomposer.domain.errors import ErrorContext, SerializationError


JsonScalar = str | int | float | bool | None
JsonValue = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]


def _error(message: str, cause: BaseException | None = None) -> SerializationError:
    return SerializationError(message, context=ErrorContext(stage="serialization"), cause=cause)


def to_json_value(value: object) -> JsonValue:
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise _error("NaN and Infinity are forbidden in JSON")
        return value
    if isinstance(value, Enum):
        return to_json_value(value.value)
    if isinstance(value, Path):
        if not value.is_absolute():
            raise _error(f"relative Path cannot be serialized: {value}")
        return value.as_posix()
    module = type(value).__module__
    if module.startswith("numpy"):
        if hasattr(value, "item") and not hasattr(value, "shape"):
            return to_json_value(value.item())
        if hasattr(value, "tolist"):
            return to_json_value(value.tolist())
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {field.name: to_json_value(getattr(value, field.name)) for field in dataclasses.fields(value)}
    if isinstance(value, Mapping):
        result: dict[str, JsonValue] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise _error("JSON mapping keys must be strings")
            result[key] = to_json_value(item)
        return result
    if isinstance(value, (tuple, list)):
        return [to_json_value(item) for item in value]
    raise _error(f"unsupported JSON value type: {type(value).__name__}")


class AtomicJsonStore:
    def write(self, value: object, path: Path) -> Path:
        target = Path(path).resolve(strict=False)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
        try:
            payload = json.dumps(
                to_json_value(value),
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
                allow_nan=False,
            ) + "\n"
            temporary.write_text(payload, encoding="utf-8")
            temporary.replace(target)
        except Exception as exc:
            temporary.unlink(missing_ok=True)
            if isinstance(exc, SerializationError):
                raise
            raise _error(f"failed to write JSON {target}", exc) from exc
        return target

    def read(self, path: Path) -> Mapping[str, object]:
        target = Path(path).resolve(strict=True)
        try:
            value = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise _error(f"failed to read JSON {target}", exc) from exc
        if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
            raise _error(f"JSON document {target} must contain an object")
        return value

