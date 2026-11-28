#!/usr/bin/env python3
"""Local end-to-end check: init a workspace, run env/fixtures, render all 8 docs.

This is intentionally a local/pre-release script, not GitHub-hosted CI: the
templates require commercial Chinese fonts that cannot be redistributed.
Run from any directory except inside the skill itself.
"""
from __future__ import annotations

import argparse
import locale
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
INIT = SKILL_ROOT / "scripts" / "init_workspace.py"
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


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    print(f"\n$ {' '.join(cmd)}")
    result = subprocess.run(
        cmd,
        cwd=cwd,
        text=True,
        encoding=locale.getpreferredencoding(False),
        errors="replace",
        capture_output=True,
    )
    if result.returncode != 0:
        if result.stdout:
            print(result.stdout.rstrip())
        if result.stderr:
            print(result.stderr.rstrip(), file=sys.stderr)
    else:
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        tail = lines[-8:]
        if len(lines) > len(tail):
            print(f"...（省略 {len(lines) - len(tail)} 行日志）")
        if tail:
            print("\n".join(tail))
        if result.stderr.strip():
            print(result.stderr.rstrip(), file=sys.stderr)
    return result


def pages(pdf: Path) -> int:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        return 0
    result = subprocess.run(
        [pdfinfo, str(pdf)],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    match = re.search(r"^Pages:\s+(\d+)\s*$", result.stdout, re.MULTILINE)
    return int(match.group(1)) if match else 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", action="store_true", help="保留临时工作区")
    parser.add_argument("--skip-env", action="store_true", help="跳过 check_env")
    parser.add_argument("--docs", nargs="*", choices=DOCS, default=list(DOCS))
    args = parser.parse_args()

    cwd = Path.cwd().resolve()
    if SKILL_ROOT == cwd or SKILL_ROOT in cwd.parents:
        print("[错误] 不要在 skill 目录里跑端到端测试；请换一个用户目录。", file=sys.stderr)
        return 2

    workspace = Path(tempfile.mkdtemp(prefix="sztu-e2e-", dir=str(cwd)))
    print(f"临时工作区：{workspace}")
    failures: list[str] = []

    try:
        result = run([sys.executable, str(INIT), "--workspace", str(workspace)], cwd)
        if result.returncode != 0:
            failures.append("init_workspace")

        tools = workspace / "tools"
        if not args.skip_env:
            result = run([sys.executable, str(tools / "check_env.py")], workspace)
            if result.returncode != 0:
                failures.append("check_env")

        result = run([sys.executable, str(tools / "validate_fixtures.py")], workspace)
        if result.returncode != 0:
            failures.append("validate_fixtures")

        for doc in args.docs:
            result = run(
                [sys.executable, str(tools / "render.py"), "--doc", doc],
                workspace,
            )
            if result.returncode != 0:
                failures.append(f"render:{doc}")
                continue
            pdf = (
                workspace / "thesis" / "sztuthesis_main.pdf"
                if doc == "thesis"
                else workspace / "work" / doc / "main.pdf"
            )
            count = pages(pdf)
            if not pdf.is_file() or count <= 0:
                failures.append(f"pdf:{doc}")
            else:
                print(f"[通过] {doc}: {count} 页")

        if failures:
            print(f"\n[失败] {', '.join(failures)}", file=sys.stderr)
            print(f"临时工作区保留供检查：{workspace}", file=sys.stderr)
            return 1

        print(
            f"\n{len(args.docs)} 类文档编译通过；"
            "仍需至少检查 1 页/类 150 DPI 中文密集页。"
        )
        return 0
    finally:
        if args.keep:
            print(f"已保留临时工作区：{workspace}")
        elif failures:
            print(f"失败时保留临时工作区：{workspace}", file=sys.stderr)
        else:
            shutil.rmtree(workspace, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
