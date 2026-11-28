#!/usr/bin/env python3
"""把 skill 内的模板资产复制成用户当前目录下的独立论文工作区。

skill 本身只读；本脚本只写 --workspace（默认当前工作目录）。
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
    args = parser.parse_args()

    workspace = args.workspace.expanduser().resolve()
    try:
        workspace.relative_to(SKILL_ROOT)
    except ValueError:
        pass
    else:
        return fail("工作区不能放在 skill 目录内；请换一个用户项目目录。")

    if workspace.exists() and not workspace.is_dir():
        return fail(f"目标不是目录：{workspace}")

    required = [
        ASSETS / "thesis",
        ASSETS / "templates",
        WORKSPACE_ASSETS / "AGENTS.md",
        WORKSPACE_ASSETS / "README.md",
        WORKSPACE_ASSETS / ".gitignore",
        WORKSPACE_ASSETS / "requirements.txt",
        WORKSPACE_ASSETS / "NOTICE.md",
        SKILL_ROOT / "LICENSE",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        return fail("skill 资产不完整，缺少：\n  " + "\n  ".join(missing))

    workspace.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    skipped: list[str] = []

    def copy_tree(name: str) -> None:
        source = ASSETS / name
        target = workspace / name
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
            created.append(f"{name}/（新增 {added} 个文件）")
        if kept:
            skipped.append(f"{name}/（保留 {kept} 个已有文件）")

    try:
        copy_tree("thesis")
        copy_tree("templates")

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

        for name in ("AGENTS.md", "README.md", ".gitignore", "requirements.txt", "NOTICE.md"):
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
    print("  python tools/check_env.py")
    print("  python tools/render.py --doc thesis")
    print("Windows 上如果 python 不可用，把 python 换成 py -3。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
