from __future__ import annotations

import csv
import uuid
from collections.abc import Mapping
from pathlib import Path

from benchcomposer.domain.errors import ErrorContext, SerializationError


class AtomicCsvStore:
    def write_rows(
        self,
        headers: tuple[str, ...],
        rows: tuple[Mapping[str, object], ...],
        path: Path,
    ) -> Path:
        target = Path(path).resolve(strict=False)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(f".{target.name}.{uuid.uuid4().hex}.tmp")
        try:
            with temporary.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(headers), extrasaction="raise")
                writer.writeheader()
                for row in rows:
                    writer.writerow(
                        {
                            header: "" if row.get(header) is None else repr(row[header]) if isinstance(row.get(header), float) else row.get(header, "")
                            for header in headers
                        }
                    )
            temporary.replace(target)
        except Exception as exc:
            temporary.unlink(missing_ok=True)
            raise SerializationError(
                f"failed to write CSV {target}",
                context=ErrorContext(stage="serialization", artifact_path=target),
                cause=exc,
            ) from exc
        return target

