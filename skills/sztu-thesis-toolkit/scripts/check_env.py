#!/usr/bin/env python3
"""检查本机能否编译本工作区的论文和过程文档。

只读检查；字体检查会调用 thesis/scripts/check_fonts.py，成功时写入
thesis/sztu-fonts.local.tex（已在 .gitignore 中忽略）。
"""
from __future__ import annotations

import argparse
import importlib.util
import os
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

PYTHON_MODULES = {
    "PIL": "Pillow",
    "jsonschema": "jsonschema（fixture/schema 校验）",
    "referencing": "referencing（schema 引用解析）",
}

TOOLS = {
    "xelatex": "XeLaTeX（TeX Live）",
    "bibtex": "BibTeX（TeX Live）",
    "kpsewhich": "kpsewhich（TeX Live，检查宏包）",
    "latexmk": "latexmk（可选，推荐）",
    "pdfinfo": "pdfinfo（Poppler，所有文档的页数检查）",
    "pdftotext": "pdftotext（Poppler，交付门禁的文本/引文检查）",
    "pdftoppm": "pdftoppm（Poppler，CJK 视觉检查）",
}

OPTIONAL_TOOLS = {"latexmk"}

PACKAGES = {
    "ctex.sty": "ctex",
    "fontspec.sty": "fontspec",
    "xeCJK.sty": "xeCJK",
    "geometry.sty": "geometry",
    "graphicx.sty": "graphicx",
    "xcolor.sty": "xcolor",
    "amsmath.sty": "amsmath",
    "amssymb.sty": "amssymb",
    "booktabs.sty": "booktabs",
    "longtable.sty": "longtable",
    "array.sty": "array",
    "multirow.sty": "multirow",
    "makecell.sty": "makecell",
    "caption.sty": "caption",
    "subcaption.sty": "subcaption",
    "float.sty": "float",
    "enumitem.sty": "enumitem",
    "fancyhdr.sty": "fancyhdr",
    "titlesec.sty": "titlesec",
    "setspace.sty": "setspace",
    "hyperref.sty": "hyperref",
    "tcolorbox.sty": "tcolorbox",
    "tabularray.sty": "tabularray",
    "tikz.sty": "tikz/pgf",
    "ntheorem.sty": "ntheorem",
    "titletoc.sty": "titletoc",
    "lastpage.sty": "lastpage",
}

PROCESS_DOCS = (
    "proposal",
    "task-book",
    "midterm",
    "advisor-review",
    "reviewer-review",
    "defense-record",
    "grade-assessment",
)


def check_python() -> bool:
    if sys.version_info < (3, 10):
        print(f"[缺少] Python 3.10+（当前 {sys.version.split()[0]}）")
        return False
    print(f"[找到] Python {sys.version.split()[0]}：{sys.executable}")
    return True


def check_modules() -> list[str]:
    required = {"PIL", "jsonschema", "referencing"}
    missing: list[str] = []
    for module, package in PYTHON_MODULES.items():
        if module not in required:
            continue
        if importlib.util.find_spec(module) is None:
            print(f"[缺少] Python 包 {package}（import {module}）")
            missing.append(package)
        else:
            print(f"[找到] Python 包 {package}")
    return missing


def check_tools() -> list[str]:
    missing: list[str] = []
    for tool, label in TOOLS.items():
        path = shutil.which(tool)
        if path:
            print(f"[找到] {tool}：{path}")
            continue
        optional = tool in OPTIONAL_TOOLS
        print(f"[{'可选' if optional else '缺少'}] {tool}：{label}")
        if not optional:
            missing.append(tool)
    return missing


def check_packages() -> list[str]:
    kpsewhich = shutil.which("kpsewhich")
    if not kpsewhich:
        print("[缺少] kpsewhich：无法检查 LaTeX 宏包；请安装完整 TeX Live")
        return ["kpsewhich"]
    missing: list[str] = []
    for package, label in PACKAGES.items():
        result = subprocess.run(
            [kpsewhich, package],
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
        )
        if result.returncode == 0 and result.stdout.strip():
            print(f"[找到] LaTeX 宏包 {label}")
        else:
            print(f"[缺少] LaTeX 宏包 {label}（{package}）")
            missing.append(label)
    return missing


def _run_font_script(script: Path, cwd: Path) -> tuple[bool, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [sys.executable, str(script), "--check-fonts"],
        cwd=cwd,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    output = ((result.stdout or "") + (result.stderr or "")).strip()
    return result.returncode == 0, output


def check_fonts(doc: str | None) -> bool:
    if doc not in (None, "thesis"):
        return True
    script = THESIS_ROOT / "scripts" / "check_fonts.py"
    if not script.is_file():
        if doc == "thesis":
            print(f"[缺少] 字体检查脚本：{script}")
            return False
        print("[跳过] 未安装 thesis/")
        return True
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=THESIS_ROOT,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if result.stdout:
        print(result.stdout.rstrip())
    if result.stderr:
        print(result.stderr.rstrip())
    return result.returncode == 0


def check_process_fonts(doc: str | None) -> bool:
    if doc is None:
        docs = tuple(
            name
            for name in PROCESS_DOCS
            if (REPO_ROOT / "templates" / name / "latex" / "render.py").is_file()
        )
        if not docs:
            print("[跳过] 未安装过程文档模板")
            return True
    else:
        docs = (doc,)
    ok = True
    for name in docs:
        script = REPO_ROOT / "templates" / name / "latex" / "render.py"
        if not script.is_file():
            print(f"[缺少] {name} 字体检查入口：{script}")
            ok = False
            continue
        passed, output = _run_font_script(script, REPO_ROOT)
        if passed:
            print(f"[找到] {name} 必需字体")
        else:
            print(f"[缺少] {name} 必需字体")
            if output:
                print(output)
            ok = False
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--doc",
        choices=("thesis",) + PROCESS_DOCS,
        help="只检查某一类文档需要的包/字体；缺省检查全部",
    )
    parser.add_argument("--no-fonts", action="store_true", help="跳过字体检查")
    args = parser.parse_args()

    print("SZTU 论文/过程文档工具链检查")
    print("=" * 44)
    if os.name != "nt":
        print("[注意] 本工具主要面向中文 Windows，当前系统未验证。")

    python_ok = check_python()
    print()
    missing_modules = check_modules()
    print()
    missing_tools = check_tools()
    print()
    missing_packages = check_packages()
    fonts_ok = True
    if not args.no_fonts:
        if args.doc in (None, "thesis"):
            print()
            print("论文字体检查（会生成 thesis/sztu-fonts.local.tex）")
            fonts_ok = check_fonts(args.doc)
        if args.doc is None or args.doc in PROCESS_DOCS:
            print()
            print("过程文档字体检查")
            fonts_ok = check_process_fonts(args.doc) and fonts_ok

    problems = []
    if not python_ok:
        problems.append("Python 3.10+")
    problems.extend(missing_modules)
    problems.extend(missing_tools)
    problems.extend("LaTeX 宏包 " + item for item in missing_packages)
    if not fonts_ok:
        problems.append("必需字体")

    print()
    if problems:
        print("环境未就绪：" + "、".join(problems))
        print("安装提示：")
        print("  - Python 包：python -m pip install -r requirements.txt")
        print("  - TeX Live：安装后把 xelatex、bibtex、kpsewhich 所在目录加入 PATH")
        print("  - Poppler：安装 pdfinfo、pdftotext、pdftoppm；交付门禁和 CJK 检查都要用")
        print("  - 字体：安装宋体/黑体/楷体/华文中宋/华文行楷/方正小标宋简体/Times New Roman，")
        print("          或用 python thesis/scripts/check_fonts.py --font-dir \"字体目录\"")
        print("  - 只做某一类文档时可用 --doc <doc> 缩小检查范围；--no-fonts 跳过字体。")
        print("  - 不要用其他字体替代官方字体；缺少字体时编译会停止。")
        return 1

    scope = "指定文档" if args.doc else "论文和 7 套过程文档"
    if args.no_fonts:
        print(f"环境就绪（已跳过字体检查）：{scope}的宏包与工具均已检查；字体未验证。")
    else:
        print(f"环境就绪：{scope}的字体、宏包与工具均已检查。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

