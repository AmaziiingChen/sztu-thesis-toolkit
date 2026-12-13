#!/usr/bin/env python3
"""统一渲染入口：论文和过程文档导出 PDF，任务书也可导出 Word。

论文：python tools/render.py --doc thesis
过程文档：python tools/render.py --doc proposal --data work/proposal.json --out work/proposal
"""
from __future__ import annotations

import argparse
from importlib.util import find_spec
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def _find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        has_tools = (candidate / "tools").is_dir()
        has_docs = (candidate / "thesis").is_dir() or (candidate / "templates").is_dir()
        if has_tools and has_docs:
            return candidate
    raise RuntimeError("无法定位工作区根目录：找不到含 tools/ 且至少有 thesis/ 或 templates/ 的目录")


REPO_ROOT = _find_repo_root(Path(__file__).resolve().parent)
THESIS_ROOT = REPO_ROOT / "thesis"

PROCESS_DOCS = (
    "proposal",
    "task-book",
    "midterm",
    "advisor-review",
    "reviewer-review",
    "defense-record",
    "grade-assessment",
)
ASSESSMENTS = {"advisor-review", "reviewer-review", "defense-record", "grade-assessment"}
DOCS = ("thesis",) + PROCESS_DOCS


def run(command: list[str]) -> int:
    print("$ " + " ".join(command))
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        command,
        cwd=REPO_ROOT,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    output = (result.stdout or "") + (result.stderr or "")
    lines = output.splitlines()
    if lines:
        print("\n".join(lines[-120:]))
    return result.returncode


def page_count(pdf: Path) -> str:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        return ""
    result = subprocess.run(
        [pdfinfo, str(pdf)],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    match = re.search(r"^Pages:\s+(\d+)", result.stdout, re.MULTILINE)
    return f"{match.group(1)} 页" if match else ""


def find_pdf(directory: Path) -> Path | None:
    main = directory / "main.pdf"
    if main.is_file():
        return main
    matches = sorted(directory.glob("*.pdf"))
    return matches[0] if matches else None


def render_thesis() -> int:
    stale = THESIS_ROOT / "sztuthesis_main.pdf"
    if stale.is_file():
        stale.unlink()
    code = run([sys.executable, str(THESIS_ROOT / "scripts" / "build_thesis.py")])
    if code != 0:
        return code
    pdf = THESIS_ROOT / "sztuthesis_main.pdf"
    if not pdf.is_file():
        print("编译返回成功，但没有找到 sztuthesis_main.pdf", file=sys.stderr)
        return 1
    print(f"\nPDF：{pdf}")
    pages = page_count(pdf)
    if pages:
        print(f"页数：{pages}")
    return 0


def render_process(args: argparse.Namespace) -> int:
    doc = args.doc
    word = args.format == "word"
    if word and find_spec("docx") is None:
        print("Word 导出需要 python-docx，请运行 python -m pip install python-docx", file=sys.stderr)
        return 1
    script = REPO_ROOT / "templates" / doc / ("word" if word else "latex") / "render.py"
    if not script.is_file():
        print(f"找不到渲染器：{script}", file=sys.stderr)
        return 1

    if args.data:
        data = Path(args.data).expanduser().resolve()
    else:
        data = REPO_ROOT / "templates" / doc / "fixtures" / "normal.json"
    if not data.is_file():
        print(f"找不到数据文件：{data}", file=sys.stderr)
        return 1

    if args.out:
        out = Path(args.out).expanduser().resolve()
    else:
        out = REPO_ROOT / "work" / doc
    out.mkdir(parents=True, exist_ok=True)

    command = [sys.executable, str(script), "--data", str(data)]
    if word:
        output = out / "task-book.docx"
        command += ["--output", str(output)]
        if args.overwrite:
            command.append("--overwrite")
        code = run(command)
        if code != 0:
            return code
        if not output.is_file():
            print("渲染返回成功，但输出目录没有 task-book.docx", file=sys.stderr)
            return 1
        print(f"\nWord：{output}")
        return 0

    if doc in ASSESSMENTS:
        command += ["--output", str(out)]
    else:
        command += ["--output-dir", str(out)]
    if args.overwrite:
        command.append("--overwrite")
    stale = out / "main.pdf"
    if not args.no_compile:
        if stale.is_file():
            stale.unlink()
        command.append("--compile")

    code = run(command)
    if code != 0:
        return code
    if args.no_compile:
        if stale.is_file():
            previous = stale.with_name(stale.stem + ".previous.pdf")
            if previous.is_file():
                previous.unlink()
            stale.replace(previous)
            print(f"\n旧 PDF 已改名为：{previous.name}（不得作为本次结果）")
        print(f"\n已生成 TeX，未编译；输出目录：{out}")
        return 0

    pdf = find_pdf(out)
    if pdf is None:
        print(f"渲染返回成功，但输出目录没有 PDF：{out}", file=sys.stderr)
        return 1
    print(f"\nPDF：{pdf}")
    pages = page_count(pdf)
    if pages:
        print(f"页数：{pages}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doc", choices=DOCS, required=True, help="文档类型")
    parser.add_argument("--format", choices=("pdf", "word"), default="pdf", help="默认 pdf；任务书支持 word")
    parser.add_argument("--data", help="过程文档的 JSON 数据；缺省用模板自带的 normal.json")
    parser.add_argument("--out", help="输出目录；缺省为 work/<doc>")
    parser.add_argument("--overwrite", action="store_true", help="覆盖已存在的输出")
    parser.add_argument("--no-compile", action="store_true", help="只生成 TeX，不编译 PDF")
    args = parser.parse_args()
    if args.format == "word" and (args.doc != "task-book" or args.no_compile):
        parser.error("--format word 仅用于任务书，并且不能与 --no-compile 同用")

    if args.doc == "thesis":
        if args.data or args.out:
            print("提示：论文不使用 --data/--out，直接在 thesis/ 下编辑 content/ 后编译。")
        return render_thesis()
    return render_process(args)


if __name__ == "__main__":
    raise SystemExit(main())


