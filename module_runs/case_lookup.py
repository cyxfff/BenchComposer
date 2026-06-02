#!/usr/bin/env python3

from copy import deepcopy

from module_runs.definitions import MODULE_LIBRARY_SUITE
from module_runs.labels import case_label


def flatten_cases():
    return list(MODULE_LIBRARY_SUITE["cases"])


def build_case_index():
    index = {}
    for case in flatten_cases():
        for label in {case["label"], case_label(case)}:
            index.setdefault(label, []).append(case)
    return index


def choose_case(label, matches):
    if len(matches) == 1:
        return deepcopy(matches[0])

    itlb_zero_run = [
        case
        for case in matches
        if case["module"] == "itlb" and int(case["params"].get("direct_run_len", 0) or 0) == 0
    ]
    if len(itlb_zero_run) == 1:
        return deepcopy(itlb_zero_run[0])

    raw_labels = ", ".join(sorted(case["label"] for case in matches))
    raise ValueError(f"ambiguous label {label!r}; candidates: {raw_labels}")


def resolve_case_label(label, case_index=None):
    case_index = case_index or build_case_index()
    matches = case_index.get(label)
    if not matches:
        raise KeyError(f"unknown case label: {label}")
    return choose_case(label, matches)


def resolve_cases(expression, case_index=None):
    case_index = case_index or build_case_index()
    labels = [item for item in expression.split("+") if item]
    if not labels:
        raise ValueError("no labels found in expression")

    missing = [label for label in labels if label not in case_index]
    if missing:
        raise KeyError("unknown case label(s): " + ", ".join(missing))
    return [choose_case(label, case_index[label]) for label in labels]
