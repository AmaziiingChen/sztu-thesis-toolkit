#!/usr/bin/env python3
"""校验 7 套过程文档的 fixtures 是否符合各自 JSON Schema。

用法（工作区根目录）：
    python tools/validate_fixtures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012


def _find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "AGENTS.md").is_file() and (candidate / "thesis").is_dir():
            return candidate
    raise RuntimeError("无法定位工作区根目录：找不到同时含 AGENTS.md 和 thesis/ 的目录")


REPO_ROOT = _find_repo_root(Path(__file__).resolve().parent)
PROCESS_DOCS = (
    "proposal",
    "task-book",
    "midterm",
    "advisor-review",
    "reviewer-review",
    "defense-record",
    "grade-assessment",
)


def schema_path(doc: str) -> Path:
    return REPO_ROOT / "templates" / doc / "schema" / f"{doc}.schema.json"


def validate_doc(doc: str) -> list[str]:
    path = schema_path(doc)
    if not path.is_file():
        return [f"{doc}: 找不到 schema {path}"]
    schema = json.loads(path.read_text(encoding="utf-8"))
    resources = []
    common_dir = REPO_ROOT / "templates" / "common" / "schema"
    for common in sorted(common_dir.glob("*.schema.json")):
        contents = json.loads(common.read_text(encoding="utf-8"))
        contents["$id"] = common.resolve().as_uri()
        resources.append(
            (
                common.resolve().as_uri(),
                Resource.from_contents(contents, default_specification=DRAFT202012),
            )
        )
    schema["$id"] = path.resolve().as_uri()
    resources.append(
        (
            path.resolve().as_uri(),
            Resource.from_contents(schema, default_specification=DRAFT202012),
        )
    )
    registry = Registry().with_resources(resources)
    validator = jsonschema.Draft202012Validator(schema, registry=registry)
    errors: list[str] = []
    fixture_dir = REPO_ROOT / "templates" / doc / "fixtures"
    for fixture in sorted(fixture_dir.glob("*.json")):
        data = json.loads(fixture.read_text(encoding="utf-8"))
        for error in validator.iter_errors(data):
            location = "/".join(str(part) for part in error.absolute_path) or "<root>"
            errors.append(f"{doc}/{fixture.name}:{location}: {error.message}")
    return errors


def main() -> int:
    all_errors: list[str] = []
    for doc in PROCESS_DOCS:
        errors = validate_doc(doc)
        if errors:
            all_errors.extend(errors)
            print(f"[失败] {doc}: {len(errors)} 处")
        else:
            print(f"[通过] {doc}")
    if all_errors:
        print("\n" + "\n".join(all_errors), file=sys.stderr)
        return 1
    print("\n全部 fixtures 通过 schema 校验。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


