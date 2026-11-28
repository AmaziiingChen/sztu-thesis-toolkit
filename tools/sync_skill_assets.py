#!/usr/bin/env python3
"""Build or verify skills/sztu-thesis-toolkit/assets from the repo sources.

The skill assets are a distribution snapshot of thesis/ and templates/.
A few files intentionally differ from the repo source (workspace paths,
delivery-scope banners, extra READMEs). Those live in tools/skill-overlays/.

Each overlay is a full-file replacement. tools/skill-overlays.bases.json
records the source-file hash each replacement was based on, so a source
change cannot be silently swallowed by --check. After updating an overlay,
run --refresh-bases, then --write.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skills" / "sztu-thesis-toolkit" / "assets"
OVERLAYS = ROOT / "tools" / "skill-overlays"
BASES = ROOT / "tools" / "skill-overlays.bases.json"
SOURCE_ROOTS = ("thesis", "templates")
EXCLUDED = {
    "thesis/docs/STRUCTURED_CONTENT_PROTOCOL.md",
    "thesis/sztu-fonts.local.json",
    "thesis/sztu-fonts.local.tex",
}


def _is_generated(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts & {"__pycache__", ".pytest_cache"}) or path.suffix == ".pyc"


def _overlay_files() -> list[tuple[str, Path]]:
    files: list[tuple[str, Path]] = []
    for path in sorted(OVERLAYS.rglob("*")):
        if not path.is_file() or _is_generated(path):
            continue
        rel = path.relative_to(OVERLAYS).as_posix()
        if not rel.startswith(("thesis/", "templates/")):
            raise SystemExit(f"overlay 必须位于 thesis/ 或 templates/ 下：{rel}")
        files.append((rel, path))
    return files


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
    for rel, path in _overlay_files():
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
    # Git may check text files out as CRLF on Windows. Base hashes must be
    # stable across a clean LF checkout and a CRLF worktree.
    normalized = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(normalized).hexdigest()


def load_bases() -> dict[str, str]:
    if not BASES.is_file():
        raise SystemExit(
            f"缺少 overlay 基线文件：{BASES}\n运行 python tools/sync_skill_assets.py --refresh-bases 生成。"
        )
    try:
        data = json.loads(BASES.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"overlay 基线文件不是合法 JSON：{BASES}：{exc}") from exc
    if not isinstance(data, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in data.items()
    ):
        raise SystemExit(f"overlay 基线文件格式错误：{BASES} 应为 {{path: sha256}}")
    return data


def check_bases() -> list[str]:
    bases = load_bases()
    overlays = {rel for rel, _ in _overlay_files()}
    problems: list[str] = []
    for rel, expected in sorted(bases.items()):
        source = ROOT / rel
        if rel not in overlays:
            problems.append(f"基线没有对应 overlay：{rel}")
        if not source.is_file():
            problems.append(f"基线源文件不存在：{rel}")
        elif _hash(source.read_bytes()) != expected:
            problems.append(
                f"源文件已改，overlay 基线过期：{rel}"
                "（更新 overlay 后运行 --refresh-bases）"
            )
    for rel in sorted(overlays):
        source = ROOT / rel
        if source.is_file() and rel not in bases:
            problems.append(f"overlay 缺少基线：{rel}（运行 --refresh-bases）")
    return problems


def check() -> int:
    problems = check_bases()
    want = expected_files()
    have = current_files()
    for rel in sorted(set(want) - set(have)):
        problems.append(f"缺少：{rel}")
    for rel in sorted(set(have) - set(want)):
        problems.append(f"多出：{rel}")
    for rel in sorted(set(want) & set(have)):
        if want[rel] != have[rel]:
            problems.append(f"内容不同：{rel}")
    if not problems:
        print(f"skill assets 一致：{len(want)} 个文件；overlay 基线 {len(load_bases())} 个")
        return 0
    print(f"skill assets 有 {len(problems)} 处问题：", file=sys.stderr)
    for item in problems:
        print(f"  - {item}", file=sys.stderr)
    print(
        "\n若源文件改动落在 overlay 覆盖范围，先更新 overlay 并运行 --refresh-bases；\n"
        "否则直接运行 --write。最后用 --check 复验。",
        file=sys.stderr,
    )
    return 1


def write() -> int:
    problems = check_bases()
    if problems:
        print("拒绝生成：overlay 基线过期或缺失。", file=sys.stderr)
        for item in problems:
            print(f"  - {item}", file=sys.stderr)
        print(
            "\n确认 overlay 已同步更新后，运行 python tools/sync_skill_assets.py --refresh-bases。",
            file=sys.stderr,
        )
        return 1
    want = expected_files()
    if ASSETS.exists():
        print(f"重建 {ASSETS}/thesis 与 assets/templates（删除不在生成结果中的文件）")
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


def refresh_bases() -> int:
    bases: dict[str, str] = {}
    for rel, _ in _overlay_files():
        source = ROOT / rel
        if source.is_file():
            bases[rel] = _hash(source.read_bytes())
    BASES.write_text(
        json.dumps(bases, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"已更新 overlay 基线：{BASES}（{len(bases)} 个文件）")
    extra = [rel for rel, _ in _overlay_files() if not (ROOT / rel).is_file()]
    if extra:
        print("提示：以下 overlay 没有根目录源文件，按分发版额外文件处理：")
        for rel in extra:
            print(f"  - {rel}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="只检查，不写文件")
    group.add_argument("--write", action="store_true", help="重新生成 assets")
    group.add_argument(
        "--refresh-bases",
        action="store_true",
        help="更新 overlay 基线；仅在确认 overlay 已同步源文件后使用",
    )
    args = parser.parse_args()
    if args.check:
        return check()
    if args.write:
        return write()
    return refresh_bases()


if __name__ == "__main__":
    raise SystemExit(main())
