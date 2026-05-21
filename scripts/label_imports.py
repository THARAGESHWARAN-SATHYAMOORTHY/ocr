#!/usr/bin/env python3
"""Label the top-level import block of every project Python file.

Splits leading imports into two groups and inserts header comments:

    # external imports
    import re
    import numpy as np

    # dataflo imports
    from config import MEDIA_DIR

An import is "dataflo" when its top-level module matches one of
``DATAFLO_ROOTS``; everything else is "external".
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

DATAFLO_ROOTS = {"config", "backend", "frontend"}
EXTERNAL_LABEL = "# External Imports"
DATAFLO_LABEL = "# Dataflo Imports"
DEFAULT_TARGETS = ("main.py", "config.py", "backend", "frontend")


def _root_module(node: ast.stmt) -> str:
    if isinstance(node, ast.ImportFrom):
        if node.level and not node.module:
            return ""
        return (node.module or "").split(".", 1)[0]
    if isinstance(node, ast.Import):
        return node.names[0].name.split(".", 1)[0]
    return ""


def _category(node: ast.stmt) -> str:
    root = _root_module(node)
    if root in DATAFLO_ROOTS:
        return "dataflo"
    if root in sys.stdlib_module_names:
        return "stdlib"
    return "thirdparty"


def _leading_imports(tree: ast.Module) -> list[ast.stmt]:
    body = tree.body
    if not body:
        return []
    idx = 0
    first = body[0]
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    ):
        idx = 1
    imports: list[ast.stmt] = []
    while idx < len(body) and isinstance(body[idx], (ast.Import, ast.ImportFrom)):
        imports.append(body[idx])
        idx += 1
    return imports


def process_file(path: Path) -> bool:
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        print(f"skip (syntax error): {path}: {exc}", file=sys.stderr)
        return False

    imports = _leading_imports(tree)
    if not imports:
        return False

    start_line = imports[0].lineno
    end_line = imports[-1].end_lineno or start_line

    lines = source.splitlines()
    prefix = lines[: start_line - 1]
    suffix = lines[end_line:]

    while prefix and prefix[-1].strip() in {EXTERNAL_LABEL, DATAFLO_LABEL}:
        prefix.pop()
    prefix_blank_count = 0
    while prefix and prefix[-1].strip() == "":
        prefix.pop()
        prefix_blank_count += 1
    if prefix and prefix_blank_count == 0:
        prefix_blank_count = 1

    suffix_blank_count = 0
    while suffix and suffix[0].strip() == "":
        suffix.pop(0)
        suffix_blank_count += 1
    if suffix and suffix_blank_count == 0:
        suffix_blank_count = 1

    stdlib: list[str] = []
    thirdparty: list[str] = []
    dataflos: list[str] = []
    for node in imports:
        segment = ast.get_source_segment(source, node)
        if segment is None:
            continue
        category = _category(node)
        if category == "dataflo":
            dataflos.append(segment)
        elif category == "stdlib":
            stdlib.append(segment)
        else:
            thirdparty.append(segment)

    has_externals = bool(stdlib or thirdparty)

    parts: list[str] = []
    if prefix:
        parts.extend(prefix)
        parts.extend([""] * prefix_blank_count)

    if has_externals:
        parts.append(EXTERNAL_LABEL)
        for segment in stdlib:
            parts.extend(segment.splitlines())
        if stdlib and thirdparty:
            parts.append("")
        for segment in thirdparty:
            parts.extend(segment.splitlines())

    if dataflos:
        if has_externals:
            parts.append("")
        parts.append(DATAFLO_LABEL)
        for segment in dataflos:
            parts.extend(segment.splitlines())

    if suffix:
        parts.extend([""] * suffix_blank_count)
        parts.extend(suffix)

    new_source = "\n".join(parts)
    if source.endswith("\n"):
        new_source += "\n"

    if new_source == source:
        return False

    path.write_text(new_source, encoding="utf-8")
    return True


def iter_python_files(targets: list[str]) -> list[Path]:
    files: list[Path] = []
    for target in targets:
        path = Path(target)
        if path.is_file() and path.suffix == ".py":
            files.append(path)
        elif path.is_dir():
            files.extend(sorted(p for p in path.rglob("*.py") if "__pycache__" not in p.parts))
    return files


def main(argv: list[str]) -> int:
    targets = argv[1:] or list(DEFAULT_TARGETS)
    files = iter_python_files(targets)
    changed = 0
    for file in files:
        if process_file(file):
            changed += 1
            print(f"labeled: {file}")
    print(f"done. {changed} file(s) updated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
