#!/usr/bin/env python3
"""把 skill 内的模板资产复制成用户当前目录下的独立论文工作区。

skill 本身只读；本脚本只写 --workspace（默认当前工作目录）。
只做一类文档时加 --doc，避免把整套模板都铺进工作区。
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
ASSETS = SKILL_ROOT / "assets"
WORKSPACE_ASSETS = ASSETS / "workspace"
SKILL_SCRIPTS = SKILL_ROOT / "scripts"
DEV_ONLY = {"init_workspace.py", "test_all.py"}
WORKSPACE_TOOLS = tuple(
    sorted(path.name for path in SKILL_SCRIPTS.glob("*.py") if path.name not in DEV_ONLY)
)
DOCS = (
    "thesis",
    "proposal",
    "task-book",
    "midterm",
    "advisor-review",
    "reviewer-review",
    "defense-record",
    "grade-assessment",
)
PROCESS_DOCS = DOCS[1:]
WORKSPACE_FILES = (".gitignore", "README.md", "requirements.txt", "NOTICE.md")


def fail(message: str) -> int:
    print(f"[错误] {message}", file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(
        description="在当前工作目录创建 SZTU 论文工作区；skill 目录保持只读。"
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path.cwd(),
        help="工作区目录，默认当前工作目录",
    )
    parser.add_argument(
        "--doc",
        action="append",
        choices=DOCS,
        help="只复制指定文档；可重复。缺省复制论文和 7 套过程文档。",
    )
    args = parser.parse_args()

    workspace = args.workspace.expanduser().resolve()
    selected = tuple(dict.fromkeys(args.doc)) if args.doc else DOCS
    copy_thesis = "thesis" in selected
    process_docs = tuple(name for name in selected if name in PROCESS_DOCS)

    try:
        workspace.relative_to(SKILL_ROOT)
    except ValueError:
        pass
    else:
        return fail("工作区不能放在 skill 目录内；请换一个用户项目目录。")

    if workspace.exists() and not workspace.is_dir():
        return fail(f"目标不是目录：{workspace}")

    required = [
        ASSETS / "templates" / "common",
        *(ASSETS / "templates" / name for name in process_docs),
        *(WORKSPACE_ASSETS / name for name in WORKSPACE_FILES),
        SKILL_ROOT / "LICENSE",
    ]
    if copy_thesis:
        required.append(ASSETS / "thesis")
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        return fail("skill 资产不完整，缺少：\n  " + "\n  ".join(missing))

    workspace.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    skipped: list[str] = []

    def copy_tree(source: Path, target: Path, label: str) -> None:
        if target.exists() and not target.is_dir():
            raise IsADirectoryError(f"目标已有同名文件而不是目录：{target}")
        added = 0
        kept = 0
        for src in sorted(source.rglob("*")):
            rel = src.relative_to(source)
            if any(part in {"__pycache__", ".pytest_cache"} for part in rel.parts):
                continue
            if src.suffix == ".pyc":
                continue
            dest = target / rel
            if src.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
                continue
            if dest.exists():
                kept += 1
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            added += 1
        if added:
            created.append(f"{label}（新增 {added} 个文件）")
        if kept:
            skipped.append(f"{label}（保留 {kept} 个已有文件）")

    try:
        copy_tree(ASSETS / "templates" / "common", workspace / "templates" / "common", "templates/common/")
        if copy_thesis:
            copy_tree(ASSETS / "thesis", workspace / "thesis", "thesis/")
        for name in process_docs:
            copy_tree(ASSETS / "templates" / name, workspace / "templates" / name, f"templates/{name}/")

        tools_dir = workspace / "tools"
        if tools_dir.exists() and not tools_dir.is_dir():
            raise IsADirectoryError(f"目标已有同名文件而不是目录：{tools_dir}")
        tools_dir.mkdir(parents=True, exist_ok=True)
        for name in WORKSPACE_TOOLS:
            script = SKILL_ROOT / "scripts" / name
            if not script.is_file():
                raise FileNotFoundError(f"skill 缺少脚本：{script}")
            target = tools_dir / name
            if target.exists():
                skipped.append(f"tools/{name}")
                continue
            shutil.copy2(script, target)
            created.append(f"tools/{name}")

        for name in WORKSPACE_FILES:
            target = workspace / name
            if target.exists():
                skipped.append(name)
                continue
            shutil.copy2(WORKSPACE_ASSETS / name, target)
            created.append(name)
        license_target = workspace / "LICENSE"
        if license_target.exists():
            skipped.append("LICENSE")
        else:
            shutil.copy2(SKILL_ROOT / "LICENSE", license_target)
            created.append("LICENSE")
    except OSError as exc:
        return fail(str(exc))

    print(f"工作区已就绪：{workspace}")
    print("文档：" + "、".join(selected))
    if created:
        print("已补齐：")
        for name in created:
            print(f"  + {name}")
    if skipped:
        print("已保留现有文件（未覆盖）：")
        for name in skipped:
            print(f"  = {name}")
    print("下一步：")
    print(f'  cd "{workspace}"')
    if len(selected) == 1:
        print(f"  python tools/check_env.py --doc {selected[0]}")
    else:
        print("  python tools/check_env.py")
    if copy_thesis:
        print("  python tools/render.py --doc thesis")
    if process_docs:
        print(f"  python tools/render.py --doc {process_docs[0]} --data work\\{process_docs[0]}.json --out work\\{process_docs[0]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
