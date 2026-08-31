from __future__ import annotations

from dataclasses import dataclass

from benchcomposer.domain.benchmark import BenchmarkSpec
from benchcomposer.domain.data import DataSpec
from benchcomposer.domain.module import InstructionSpec


@dataclass(frozen=True, slots=True)
class DataAttachment:
    data: DataSpec


@dataclass(frozen=True, slots=True)
class ModuleSweep:
    template_id: str
    instructions: tuple[InstructionSpec, ...]
    attachments: tuple[DataAttachment, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "instructions", tuple(self.instructions))
        object.__setattr__(self, "attachments", tuple(self.attachments))


@dataclass(frozen=True, slots=True)
class SuiteDefinition:
    suite_id: str
    sweeps: tuple[ModuleSweep, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "sweeps", tuple(self.sweeps))


@dataclass(frozen=True, slots=True)
class BenchmarkCase:
    case_id: str
    artifact_key: str
    benchmark: BenchmarkSpec
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "tags", tuple(self.tags))
