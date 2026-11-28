#!/usr/bin/env python3
"""Build or verify skills/sztu-thesis-toolkit/assets from the repo sources.

The skill assets are a distribution snapshot of thesis/ and templates/.
A few files intentionally differ from the repo source (workspace paths,
delivery-scope banners, extra READMEs). Those live in tools/skill-overlays/.
Do not edit assets/thesis or assets/templates by hand.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skills" / "sztu-thesis-toolkit" / "assets"
OVERLAYS = ROOT / "tools" / "skill-overlays"
SOURCE_ROOTS = ("thesis", "templates")
EXCLUDED = {
    "thesis/docs/STRUCTURED_CONTENT_PROTOCOL.md",
    "thesis/sztu-fonts.local.json",
    "thesis/sztu-fonts.local.tex",
}


def _is_generated(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts & {"__pycache__", ".pytest_cache"}) or path.suffix == ".pyc"


def expected_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for name in SOURCE_ROOTS:
        for path in sorted((ROOT / name).rglob("*")):
            if not path.is_file() or _is_generated(path):
                continue
            rel = path.relative_to(ROOT).as_posix()
            if rel in EXCLUDED:
                continue
            files[rel] = path.read_bytes()
    for path in sorted(OVERLAYS.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(OVERLAYS).as_posix()
        if not rel.startswith(("thesis/", "templates/")):
            raise SystemExit(f"overlay 必须位于 thesis/ 或 templates/ 下：{rel}")
        files[rel] = path.read_bytes()
    return files


def current_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for name in SOURCE_ROOTS:
        for path in sorted((ASSETS / name).rglob("*")):
            if not path.is_file() or _is_generated(path):
                continue
            files[path.relative_to(ASSETS).as_posix()] = path.read_bytes()
    return files


def _hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check() -> int:
    want = expected_files()
    have = current_files()
    problems: list[str] = []
    for rel in sorted(set(want) - set(have)):
        problems.append(f"缺少：{rel}")
    for rel in sorted(set(have) - set(want)):
        problems.append(f"多出：{rel}")
    for rel in sorted(set(want) & set(have)):
        if want[rel] != have[rel]:
            problems.append(f"内容不同：{rel}")
    if not problems:
        print(f"skill assets 一致：{len(want)} 个文件")
        return 0
    print(f"skill assets 有 {len(problems)} 处差异：", file=sys.stderr)
    for item in problems:
        print(f"  - {item}", file=sys.stderr)
    print("\n运行 python tools/sync_skill_assets.py --write 重新生成。", file=sys.stderr)
    return 1


def write() -> int:
    want = expected_files()
    for name in SOURCE_ROOTS:
        target = ASSETS / name
        if target.exists():
            shutil.rmtree(target)
    for rel, data in want.items():
        target = ASSETS / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"已生成 skill assets：{len(want)} 个文件")
    print("现在运行 python tools/sync_skill_assets.py --check 验证。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="只检查，不写文件")
    group.add_argument("--write", action="store_true", help="重新生成 assets")
    args = parser.parse_args()
    return check() if args.check else write()


if __name__ == "__main__":
    raise SystemExit(main())
