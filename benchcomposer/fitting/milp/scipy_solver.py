from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp  # type: ignore[import-untyped]
from scipy.optimize import Bounds, LinearConstraint, linprog, milp  # type: ignore[import-untyped]

from benchcomposer.fitting.milp.model import MilpModel


@dataclass(frozen=True, slots=True)
class SolverResult:
    status: str
    feasibility: str
    objective: float | None
    mip_gap: float | None
    dual_bound: float | None
    values: np.ndarray | None


@dataclass(frozen=True, slots=True)
class LinearProgramResult:
    status: str
    objective: float | None
    values: np.ndarray | None
    reduced_costs: np.ndarray | None


def solve_milp(
    model: MilpModel,
    *,
    time_limit_seconds: float,
    mip_relative_gap: float,
) -> SolverResult:
    result = milp(
        c=model.objective,
        integrality=model.integrality,
        bounds=Bounds(model.lower_bounds, model.upper_bounds),
        constraints=LinearConstraint(
            model.constraints,
            model.constraint_lower,
            model.constraint_upper,
        ),
        options={
            "disp": False,
            "presolve": True,
            "time_limit": float(time_limit_seconds),
            "mip_rel_gap": float(mip_relative_gap),
        },
    )
    values = None if result.x is None else np.asarray(result.x, dtype=float)
    if values is not None:
        feasibility = "mip_feasible"
    elif int(result.status) == 2:
        feasibility = "mip_proven_infeasible"
    else:
        feasibility = "time_limit_no_incumbent"
    return SolverResult(
        status=str(result.message),
        feasibility=feasibility,
        objective=None if result.fun is None else float(result.fun),
        mip_gap=None
        if getattr(result, "mip_gap", None) is None
        else float(result.mip_gap),
        dual_bound=None
        if getattr(result, "mip_dual_bound", None) is None
        else float(result.mip_dual_bound),
        values=values,
    )


def _linprog_constraints(
    model: MilpModel,
) -> tuple[sp.csr_matrix | None, np.ndarray | None, sp.csr_matrix | None, np.ndarray | None]:
    upper_rows: list[sp.csr_matrix] = []
    upper_values: list[float] = []
    equality_rows: list[sp.csr_matrix] = []
    equality_values: list[float] = []
    matrix = model.constraints.tocsr()
    for index, (lower, upper) in enumerate(
        zip(model.constraint_lower, model.constraint_upper)
    ):
        row = matrix[index]
        if np.isfinite(lower) and np.isfinite(upper) and np.isclose(lower, upper):
            equality_rows.append(row)
            equality_values.append(float(lower))
            continue
        if np.isfinite(upper):
            upper_rows.append(row)
            upper_values.append(float(upper))
        if np.isfinite(lower):
            upper_rows.append(-row)
            upper_values.append(float(-lower))
    a_ub = sp.vstack(upper_rows, format="csr") if upper_rows else None
    b_ub = np.asarray(upper_values, dtype=float) if upper_values else None
    a_eq = sp.vstack(equality_rows, format="csr") if equality_rows else None
    b_eq = np.asarray(equality_values, dtype=float) if equality_values else None
    return a_ub, b_ub, a_eq, b_eq


def solve_linear_relaxation(
    model: MilpModel,
    *,
    time_limit_seconds: float,
) -> LinearProgramResult:
    a_ub, b_ub, a_eq, b_eq = _linprog_constraints(model)
    bounds = tuple(
        (
            None if np.isneginf(lower) else float(lower),
            None if np.isposinf(upper) else float(upper),
        )
        for lower, upper in zip(model.lower_bounds, model.upper_bounds)
    )
    result = linprog(
        model.objective,
        A_ub=a_ub,
        b_ub=b_ub,
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs",
        options={"time_limit": float(time_limit_seconds), "presolve": True},
    )
    values = None if result.x is None else np.asarray(result.x, dtype=float)
    reduced_costs = None
    if values is not None and getattr(result, "lower", None) is not None:
        marginals = getattr(result.lower, "marginals", None)
        if marginals is not None:
            reduced_costs = np.asarray(marginals, dtype=float)
    return LinearProgramResult(
        status=str(result.message),
        objective=None if result.fun is None else float(result.fun),
        values=values,
        reduced_costs=reduced_costs,
    )
