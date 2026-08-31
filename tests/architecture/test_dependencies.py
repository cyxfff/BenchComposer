from __future__ import annotations

import ast
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "benchcomposer"

LAYER_DEPENDENCIES = {
    "domain": {"domain"},
    "config": {"config", "domain"},
    "codegen": {"codegen", "domain"},
    "fitting": {"fitting", "domain"},
    "application": {"application", "domain", "config", "codegen", "fitting", "suites"},
    "infrastructure": {"infrastructure", "domain", "config", "application"},
    "reporting": {"reporting", "domain", "config", "fitting", "application"},
    "suites": {"suites", "domain"},
}


def _imports(path: Path) -> tuple[str, ...]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            imported.append(node.module)
    return tuple(imported)


def test_package_dependency_direction() -> None:
    errors = []
    for path in PACKAGE.rglob("*.py"):
        relative = path.relative_to(PACKAGE)
        if len(relative.parts) == 1:
            continue
        owner = relative.parts[0]
        allowed = LAYER_DEPENDENCIES[owner]
        for imported in _imports(path):
            top = imported.split(".", 1)[0]
            if top in sys.stdlib_module_names:
                continue
            if top in {"numpy", "scipy"} and owner == "fitting":
                continue
            if top == "matplotlib" and owner == "reporting":
                continue
            if top != "benchcomposer":
                errors.append(f"{relative}: unsupported external dependency {imported}")
                continue
            parts = imported.split(".")
            dependency = parts[1] if len(parts) > 1 else ""
            if dependency not in allowed:
                errors.append(f"{relative}: {owner} must not depend on {imported}")
            if owner == "infrastructure" and dependency == "application" and imported != "benchcomposer.application.ports":
                errors.append(f"{relative}: infrastructure may import only application.ports")
            if owner == "reporting" and dependency == "application" and imported != "benchcomposer.application.ports":
                errors.append(f"{relative}: reporting may import only application.ports")
    assert not errors, "\n".join(errors)


def test_workflows_do_not_import_infrastructure() -> None:
    offenders = []
    for path in (PACKAGE / "application" / "workflows").rglob("*.py"):
        if any(name.startswith("benchcomposer.infrastructure") for name in _imports(path)):
            offenders.append(str(path.relative_to(ROOT)))
    assert not offenders


def test_every_package_directory_has_init() -> None:
    missing = []
    for path in PACKAGE.rglob("*"):
        if path.is_dir() and not path.name.startswith("__") and any(child.suffix == ".py" for child in path.iterdir()):
            if not (path / "__init__.py").is_file():
                missing.append(str(path.relative_to(ROOT)))
    assert not missing


def test_no_path_mutation_or_retired_source_references() -> None:
    banned = (
        "Gener" + "ator/",
        "Com" + "pose/",
        "sys.path" + ".insert",
        "generate_" + "combo_source",
        "flatten_" + "cfg",
        "namespace_from_" + "flat_cfg",
    )
    files = [
        *PACKAGE.rglob("*.py"),
        *Path(ROOT / "tests").rglob("*.py"),
        *Path(ROOT / "config").rglob("*.toml"),
        ROOT / "pyproject.toml",
        ROOT / "docs" / "README.md",
    ]
    offenders = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".py":
            for imported in _imports(path):
                if imported.split(".", 1)[0] in {"gen" + "erator", "f" + "it"}:
                    offenders.append(f"{path.relative_to(ROOT)}: retired import {imported}")
        for token in banned:
            if token in text:
                offenders.append(f"{path.relative_to(ROOT)}: {token}")
    assert not offenders, "\n".join(offenders)


def test_retired_source_trees_are_absent() -> None:
    retired = ("Gener" + "ator", "module_" + "runs", "Com" + "pose", "ana" + "lysis", "to" + "ols")
    assert not [name for name in retired if (ROOT / name).exists()]
