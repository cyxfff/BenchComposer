from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Mapping

from benchcomposer.domain.enums import InstructionFamily


class SlotKind(str, Enum):
    FIXED = "fixed"
    INJECTABLE = "injectable"
    CONTROL = "control"


@dataclass(frozen=True, slots=True)
class AsmSlot:
    kind: SlotKind
    asm: str | None


@dataclass(frozen=True, slots=True)
class InstructionUnitPlan:
    unit_id: str
    slots: tuple[AsmSlot, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "slots", tuple(self.slots))


@dataclass(frozen=True, slots=True)
class KernelPlan:
    symbol: str
    alignment: int
    units: tuple[InstructionUnitPlan, ...]
    labels_before_slot: Mapping[int, tuple[str, ...]]

    def __post_init__(self) -> None:
        object.__setattr__(self, "units", tuple(self.units))
        object.__setattr__(
            self,
            "labels_before_slot",
            MappingProxyType({key: tuple(value) for key, value in self.labels_before_slot.items()}),
        )


@dataclass(frozen=True, slots=True)
class InstructionPlan:
    instance_id: str
    family: InstructionFamily
    entry_symbol: str
    epilogue_symbol: str
    kernels: tuple[KernelPlan, ...]
    table_symbols: tuple[str, ...]
    init_statements: tuple[str, ...]
    entry_instructions: tuple[str, ...] = ()
    table_entries: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "kernels", tuple(self.kernels))
        object.__setattr__(self, "table_symbols", tuple(self.table_symbols))
        object.__setattr__(self, "init_statements", tuple(self.init_statements))
        object.__setattr__(self, "entry_instructions", tuple(self.entry_instructions))
        object.__setattr__(self, "table_entries", MappingProxyType({key: tuple(value) for key, value in self.table_entries.items()}))


@dataclass(frozen=True, slots=True)
class DataPlan:
    instance_id: str
    family: str
    pool_symbol: str
    cursor_symbol: str
    offsets_symbol: str
    pool_bytes: int
    offsets: tuple[int, ...]
    declarations: tuple[str, ...]
    init_function: str
    access_instruction: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "offsets", tuple(self.offsets))
        object.__setattr__(self, "declarations", tuple(self.declarations))


@dataclass(frozen=True, slots=True)
class CFragment:
    includes: frozenset[str] = frozenset()
    macros: tuple[str, ...] = ()
    declarations: tuple[str, ...] = ()
    definitions: tuple[str, ...] = ()
    init_statements: tuple[str, ...] = ()
    cleanup_statements: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "includes", frozenset(self.includes))
        for field_name in ("macros", "declarations", "definitions", "init_statements", "cleanup_statements"):
            object.__setattr__(self, field_name, tuple(getattr(self, field_name)))


@dataclass(frozen=True, slots=True)
class GeneratedProgram:
    benchmark_id: str
    source: str
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
