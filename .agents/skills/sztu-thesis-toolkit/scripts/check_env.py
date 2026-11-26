#!/usr/bin/env python3
"""检查本机能否编译本仓库的论文和过程文档。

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
        if (candidate / "AGENTS.md").is_file() and (candidate / "thesis").is_dir():
            return candidate
    raise RuntimeError("无法定位仓库根目录：找不到同时含 AGENTS.md 和 thesis/ 的目录")


REPO_ROOT = _find_repo_root(Path(__file__).resolve().parent)
THESIS_ROOT = REPO_ROOT / "thesis"

PYTHON_MODULES = {
    "docx": "python-docx",
    "PIL": "Pillow",
    "jsonschema": "jsonschema（fixture/schema 校验）",
}

TOOLS = {
    "xelatex": "XeLaTeX（TeX Live）",
    "bibtex": "BibTeX（TeX Live）",
    "kpsewhich": "kpsewhich（TeX Live，检查宏包）",
    "latexmk": "latexmk（可选，推荐）",
    "pdfinfo": "pdfinfo（Poppler，评审表分页检查必需）",
    "pdftotext": "pdftotext（Poppler，中文文本检查可选）",
    "pdftoppm": "pdftoppm（Poppler，中文视觉检查可选）",
}

OPTIONAL_TOOLS = {"latexmk", "pdftotext", "pdftoppm"}

PACKAGES = {
    "ctex.sty": "ctex",
    "fontspec.sty": "fontspec",
    "xeCJK.sty": "xeCJK",
    "tcolorbox.sty": "tcolorbox",
    "tabularray.sty": "tabularray",
    "tikz.sty": "tikz/pgf",
    "geometry.sty": "geometry",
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
    missing: list[str] = []
    for module, package in PYTHON_MODULES.items():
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


def check_fonts() -> bool:
    script = THESIS_ROOT / "scripts" / "check_fonts.py"
    if not script.is_file():
        print(f"[缺少] 字体检查脚本：{script}")
        return False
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


def check_process_fonts() -> bool:
    ok = True
    for doc in PROCESS_DOCS:
        script = REPO_ROOT / "templates" / doc / "latex" / "render.py"
        if not script.is_file():
            print(f"[缺少] {doc} 字体检查入口：{script}")
            ok = False
            continue
        passed, output = _run_font_script(script, REPO_ROOT)
        if passed:
            print(f"[找到] {doc} 必需字体")
        else:
            print(f"[缺少] {doc} 必需字体")
            if output:
                print(output)
            ok = False
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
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
        print()
        print("字体检查（会生成 thesis/sztu-fonts.local.tex）")
        fonts_ok = check_fonts()
        print()
        print("过程文档字体检查")
        fonts_ok = check_process_fonts() and fonts_ok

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
        print("  - Python 包：py -3 -m pip install -r requirements.txt")
        print("  - TeX Live：安装后把 xelatex、bibtex、kpsewhich 所在目录加入 PATH")
        print("  - Poppler：安装 pdfinfo；四张评审表必须用它校验单页")
        print("  - 字体：安装宋体/黑体/楷体/华文中宋/华文行楷/方正小标宋简体/Times New Roman，")
        print("          或用 py -3 thesis/scripts/check_fonts.py --font-dir \"字体目录\"")
        print("  - 不要用其他字体替代官方字体；缺少字体时编译会停止。")
        return 1

    print("环境就绪：论文和 7 套过程文档的字体、宏包与工具均已检查。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
