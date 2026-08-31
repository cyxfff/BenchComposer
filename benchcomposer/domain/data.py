from __future__ import annotations

from dataclasses import dataclass

from benchcomposer.domain.errors import ErrorContext, SpecValidationError


@dataclass(frozen=True, slots=True)
class LinearPointerChainSpec:
    """Traverse pointer nodes in page-major, node-major order."""

    page_count: int
    nodes_per_page: int


@dataclass(frozen=True, slots=True)
class NodeStridePointerChainSpec:
    """Traverse the flattened pointer-node array with a node stride."""

    page_count: int
    nodes_per_page: int
    node_stride: int = 1


@dataclass(frozen=True, slots=True)
class PageStridePointerChainSpec:
    """Traverse equal node positions across pages with a page stride."""

    page_count: int
    nodes_per_page: int
    page_stride: int = 1


@dataclass(frozen=True, slots=True)
class LineShufflePointerChainSpec:
    """Shuffle pointer nodes independently inside every page."""

    page_count: int
    nodes_per_page: int


@dataclass(frozen=True, slots=True)
class RandomPointerChainSpec:
    """Shuffle all pointer nodes across the complete data region."""

    page_count: int
    nodes_per_page: int


DataSpec = (
    LinearPointerChainSpec
    | NodeStridePointerChainSpec
    | PageStridePointerChainSpec
    | LineShufflePointerChainSpec
    | RandomPointerChainSpec
)


def _invalid(path: str, detail: str) -> SpecValidationError:
    return SpecValidationError(
        f"{path}: {detail}", context=ErrorContext(stage="spec_validation")
    )


def _require_int(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _invalid(path, "must be an integer")
    return value


def data_family(spec: DataSpec) -> str:
    if isinstance(spec, LinearPointerChainSpec):
        return "linear_pointer_chain"
    if isinstance(spec, NodeStridePointerChainSpec):
        return "node_stride_pointer_chain"
    if isinstance(spec, PageStridePointerChainSpec):
        return "page_stride_pointer_chain"
    if isinstance(spec, LineShufflePointerChainSpec):
        return "line_shuffle_pointer_chain"
    if isinstance(spec, RandomPointerChainSpec):
        return "random_pointer_chain"
    raise _invalid("data", f"unsupported data spec {type(spec).__name__}")


def validate_data(spec: DataSpec, path: str = "data") -> None:
    if not isinstance(
        spec,
        (
            LinearPointerChainSpec,
            NodeStridePointerChainSpec,
            PageStridePointerChainSpec,
            LineShufflePointerChainSpec,
            RandomPointerChainSpec,
        ),
    ):
        raise _invalid(path, f"unsupported data spec {type(spec).__name__}")
    if _require_int(spec.page_count, f"{path}.page_count") < 1:
        raise _invalid(f"{path}.page_count", "must be >= 1")
    nodes = _require_int(spec.nodes_per_page, f"{path}.nodes_per_page")
    if not 1 <= nodes <= 512:
        raise _invalid(f"{path}.nodes_per_page", "must be in [1, 512]")
    if isinstance(spec, NodeStridePointerChainSpec):
        if _require_int(spec.node_stride, f"{path}.node_stride") < 1:
            raise _invalid(f"{path}.node_stride", "must be >= 1")
    if isinstance(spec, PageStridePointerChainSpec):
        if _require_int(spec.page_stride, f"{path}.page_stride") < 1:
            raise _invalid(f"{path}.page_stride", "must be >= 1")
