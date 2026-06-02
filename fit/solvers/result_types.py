#!/usr/bin/env python3

from dataclasses import dataclass

import numpy as np


@dataclass
class SparseResult:
    indices: tuple
    candidates: list
    coefficients: np.ndarray
    totals: dict
    raw_prediction: dict
    raw_rel_errors: dict
    raw_box_violations: dict
    target_metrics_prediction: dict
    feasible: bool
    max_box_violation: float
    mean_rel_error: float
    objective: float
    integer_repeats: np.ndarray
    integer_prediction: dict
    integer_rel_errors: dict
    integer_box_violations: dict
    integer_target_metrics_prediction: dict
    integer_feasible: bool
    integer_max_box_violation: float
