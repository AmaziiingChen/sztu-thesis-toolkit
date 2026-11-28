#!/usr/bin/env python3
"""可选的跨文档 metadata 一致性检查。

它不合并、不改写任何 JSON，只比较各文档已有的公共字段：
    title / student_name / student_id / college / major / advisor

用法（工作区根目录）：
    python tools/check_profile.py \
        --json work/proposal.json --json work/task-book.json \
        --thesis-info thesis/content/info.tex
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


FIELDS = ("title", "student_name", "student_id", "college", "major", "advisor")
THESIS_COMMANDS = {
    "titlecn": "title",
    "author": "student_name",
    "studentid": "student_id",
    "department": "college",
    "priormajor": "major",
    "supervisor": "advisor",
}


def _find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        has_tools = (candidate / "tools").is_dir()
        has_docs = (candidate / "thesis").is_dir() or (candidate / "templates").is_dir()
        if has_tools and has_docs:
            return candidate
    raise RuntimeError("无法定位工作区根目录：找不到含 tools/ 且至少有 thesis/ 或 templates/ 的目录")


REPO_ROOT = _find_repo_root(Path(__file__).resolve().parent)


def _text(value: object) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        if isinstance(value.get("text"), str):
            return value["text"]
        runs = value.get("runs")
        if isinstance(runs, list):
            parts = [run.get("text", "") for run in runs if isinstance(run, dict)]
            if parts and all(isinstance(part, str) for part in parts):
                return "".join(parts)
    return None


def _clean(value: str) -> str:
    # 只做比较用：去空白和 \\ 换行，保留中文与标点。
    return re.sub(r"[\s\\]+", "", value)


def _record_from_json(path: Path) -> dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("顶层不是对象")
    metadata = data.get("metadata")
    if not isinstance(metadata, dict):
        raise ValueError("缺少 metadata 对象")
    record: dict[str, str] = {}
    for field in FIELDS:
        value = _text(metadata.get(field))
        if value is not None and _clean(value):
            record[field] = value
    return record


def _record_from_thesis(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    record: dict[str, str] = {}
    pattern = re.compile(
        r"\\(titlecn|author|studentid|department|priormajor|supervisor)\{([^{}]*)\}"
    )
    for command, value in pattern.findall(text):
        field = THESIS_COMMANDS[command]
        if _clean(value):
            record[field] = value
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json",
        action="append",
        default=[],
        help="文档 JSON 路径；可重复。只比较 metadata 中的公共字段。",
    )
    parser.add_argument(
        "--thesis-info",
        help="可选：thesis/content/info.tex；不传则不比较论文",
    )
    args = parser.parse_args()
    if not args.json and not args.thesis_info:
        parser.error("至少提供 --json 或 --thesis-info")

    records: list[tuple[str, dict[str, str]]] = []
    errors: list[str] = []
    for raw in args.json:
        path = Path(raw).expanduser()
        if not path.is_absolute():
            path = (Path.cwd() / path).resolve()
        if not path.is_file():
            errors.append(f"找不到 JSON：{path}")
            continue
        try:
            record = _record_from_json(path)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name} 读取失败：{exc}")
            continue
        records.append((path.name, record))

    if args.thesis_info:
        path = Path(args.thesis_info).expanduser()
        if not path.is_absolute():
            path = (Path.cwd() / path).resolve()
        if not path.is_file():
            errors.append(f"找不到 thesis info：{path}")
        else:
            records.append(("thesis/info.tex", _record_from_thesis(path)))

    if errors:
        for error in errors:
            print(f"[失败] {error}", file=sys.stderr)
        return 1

    values: dict[str, list[tuple[str, str]]] = {field: [] for field in FIELDS}
    for source, record in records:
        for field in FIELDS:
            if field in record:
                values[field].append((source, record[field]))

    compared = 0
    for field in FIELDS:
        entries = values[field]
        if len(entries) < 2:
            continue
        compared += 1
        distinct = {}
        for source, value in entries:
            distinct.setdefault(_clean(value), (source, value))
        if len(distinct) > 1:
            print(f"[不一致] {field}", file=sys.stderr)
            for source, value in entries:
                print(f"  {source}: {value}", file=sys.stderr)

    if compared == 0:
        print("[提示] 没有可比较的公共 metadata 字段")
        return 0
    if any(len({_clean(v) for _, v in values[f]}) > 1 for f in FIELDS if len(values[f]) >= 2):
        print(f"\n[失败] 跨文档 metadata 存在不一致（比较了 {compared} 个字段）", file=sys.stderr)
        return 1
    print(f"[通过] 跨文档 metadata 一致（比较了 {compared} 个字段）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


