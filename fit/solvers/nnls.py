#!/usr/bin/env python3

import numpy as np


EPS = 1e-12


def weighted_nnls(A, y, max_iter, warm_start=None):
    if A.size == 0:
        return np.zeros(0, dtype=float)

    n = A.shape[1]
    if warm_start is None or len(warm_start) != n:
        x = np.zeros(n, dtype=float)
    else:
        x = np.maximum(np.asarray(warm_start, dtype=float), 0.0)

    gram = A.T @ A
    rhs = A.T @ y
    step_denom = np.linalg.norm(gram, ord=2)
    if not np.isfinite(step_denom) or step_denom <= EPS:
        step_denom = 1.0
    step = 1.0 / step_denom

    for _ in range(max_iter):
        grad = gram @ x - rhs
        next_x = np.maximum(x - step * grad, 0.0)
        if np.linalg.norm(next_x - x) <= 1e-9 * max(1.0, np.linalg.norm(x)):
            x = next_x
            break
        x = next_x

    x[x < 1e-10] = 0.0
    active = np.flatnonzero(x > 0.0)
    if 0 < len(active) < n:
        reduced = weighted_nnls(A[:, active], y, max_iter=max(1, max_iter // 2), warm_start=x[active])
        full = np.zeros(n, dtype=float)
        full[active] = reduced
        full[full < 1e-10] = 0.0
        return full
    return x
