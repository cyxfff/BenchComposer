from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path

from benchcomposer.codegen.fragments import GeneratedProgram
from benchcomposer.domain.artifacts import SourceArtifact
from benchcomposer.domain.errors import ErrorContext, SourceWriteError


def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary.open("xb") as handle:
            handle.write(payload)
            handle.flush()
        temporary.replace(path)
    except OSError as exc:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise SourceWriteError(
            f"failed to write {path}",
            context=ErrorContext(stage="source_write", artifact_path=path),
            cause=exc,
        ) from exc


def write_source_artifact(
    program: GeneratedProgram,
    output_dir: Path,
) -> SourceArtifact:
    root = Path(output_dir).resolve(strict=False)
    source_path = root / "program.c"
    metadata_path = root / "program.metadata.json"
    source_bytes = program.source.encode("ascii", errors="strict")
    source_sha = hashlib.sha256(source_bytes).hexdigest()
    metadata = dict(program.metadata)
    metadata["source_sha256"] = source_sha
    metadata_bytes = (
        json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        + "\n"
    ).encode("utf-8")
    _atomic_write(source_path, source_bytes)
    _atomic_write(metadata_path, metadata_bytes)
    return SourceArtifact(
        benchmark_id=program.benchmark_id,
        source_path=source_path,
        metadata_path=metadata_path,
        sha256=source_sha,
    )

