#!/usr/bin/env python3
"""交付前门禁：检查 PDF 页数、占位文字、citation、过程文档 JSON schema。

用法（仓库根目录）：
    py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py \
        --doc advisor-review --pdf work/advisor-review/main.pdf --json work/advisor-review.json

论文：
    py -3 .agents/skills/sztu-thesis-toolkit/scripts/check_delivery.py \
        --doc thesis --pdf thesis/sztuthesis_main.pdf

它不是“内容正确”的证明；通过后仍需按 SKILL 目检至少 1 页 150 DPI 中文密集页。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import jsonschema
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012


def _find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "AGENTS.md").is_file() and (candidate / "thesis").is_dir():
            return candidate
    raise RuntimeError("无法定位仓库根目录：找不到同时含 AGENTS.md 和 thesis/ 的目录")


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

# 模板自带占位、示例数据与常见未完成标记。宁可误报，也不要放过封面占位。
PLACEHOLDERS = (
    "填写姓名",
    "填写学院全称",
    "填写专业全称",
    "填写学号",
    "填写导师姓名",
    "本科毕业论文题目",
    "此处填写",
    "在此填写",
    "请填写",
    "待填写",
    "待补充",
    "待确认",
    "TODO",
    "FIXME",
    "占位",
    "Replace this paragraph",
    "Replace this figure",
    "lorem ipsum",
    "XXX",
    "陈示例",
    "李示例",
    "王示例",
    "周示例",
    "赵示例",
    "测试学院",
    "测试专业",
    "测试教室",
    "202600000001",
)


def _schema_path(doc: str) -> Path:
    return REPO_ROOT / "templates" / doc / "schema" / f"{doc}.schema.json"


def _schema_errors(doc: str, data: object) -> list[str]:
    path = _schema_path(doc)
    if not path.is_file():
        return [f"找不到 schema：{path}"]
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
    for error in validator.iter_errors(data):
        location = "/".join(str(part) for part in error.absolute_path) or "<root>"
        errors.append(f"{location}: {error.message}")
    return errors


def _iter_strings(value: object):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _iter_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _iter_strings(item)


def _normal(text: str) -> str:
    return re.sub(r"\s+", "", text).lower()


def _scan(text: str, tokens: tuple[str, ...]) -> list[str]:
    raw = text.lower()
    compact = _normal(text)
    hits: list[str] = []
    for token in tokens:
        needle = token.lower()
        haystack = raw if " " in token else compact
        if (" " in token and needle in haystack) or (
            " " not in token and needle.replace(" ", "") in haystack
        ):
            hits.append(token)
    return sorted(set(hits))


def _pdfinfo_pages(pdf: Path) -> int:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        raise RuntimeError("缺少 pdfinfo：无法验证页数，不能把 PDF 当交付结果")
    result = subprocess.run(
        [pdfinfo, str(pdf)],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"pdfinfo 读取失败：{(result.stderr or result.stdout).strip()}")
    match = re.search(r"^Pages:\s+(\d+)\s*$", result.stdout, re.MULTILINE)
    if not match:
        raise RuntimeError("pdfinfo 输出里没有 Pages 字段")
    return int(match.group(1))


def _pdftotext(pdf: Path) -> str:
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise RuntimeError("缺少 pdftotext：无法检查占位文字")
    result = subprocess.run(
        [pdftotext, "-layout", str(pdf), "-"],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"pdftotext 提取失败：{(result.stderr or result.stdout).strip()}")
    return result.stdout


def _check_source(doc: str, json_path: Path | None, allow_blank_form: bool) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if doc == "thesis":
        content_dir = THESIS_ROOT / "content"
        files = sorted(content_dir.glob("*.tex")) if content_dir.is_dir() else []
        if not files:
            errors.append(f"找不到论文内容文件：{content_dir}/*.tex")
        for file in files:
            hits = _scan(file.read_text(encoding="utf-8", errors="replace"), PLACEHOLDERS)
            if hits:
                errors.append(f"{file.relative_to(REPO_ROOT)} 含占位词：{', '.join(hits)}")
        return errors, warnings

    if json_path is None:
        errors.append("过程文档必须提供 --json，才能校验 schema 和源数据占位")
        return errors, warnings
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"读取 JSON 失败：{exc}")
        return errors, warnings

    schema_errors = _schema_errors(doc, data)
    if schema_errors:
        errors.extend(f"schema {err}" for err in schema_errors)

    source_hits = _scan("\n".join(_iter_strings(data)), PLACEHOLDERS)
    if source_hits:
        errors.append(f"{json_path.name} 含占位/示例数据：{', '.join(source_hits)}")

    if doc in ASSESSMENTS and not allow_blank_form:
        sections = data.get("sections") or {}
        if not sections.get("comments"):
            warnings.append(
                "comments 为空：按空白表处理；如果这是有意留白供手写，加 --allow-blank-form。"
            )
    return errors, warnings


def _check_citations(pdf: Path, log_path: Path | None) -> tuple[list[str], list[str]]:
    """只拦坏引用：未定义 citation 或 BibTeX 找不到条目；其余只提示。"""
    log = log_path if log_path is not None else pdf.with_suffix(".log")
    blg = log.with_suffix(".blg")
    if not log.is_file():
        return [], [f"未找到 LaTeX 日志（{log}），跳过 citation 检查"]
    text = log.read_text(encoding="utf-8", errors="replace")
    missing: set[str] = set()
    warnings: list[str] = []
    for match in re.finditer(r"Citation [`']([^`']+)[`'] on page .*? undefined", text):
        missing.add(match.group(1))
    if "There were undefined citations" in text and not missing:
        missing.add("<未给出 key>")
    if blg.is_file():
        bibtex = blg.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r'I didn\'t find a database entry for "([^"]+)"', bibtex):
            missing.add(match.group(1))
        for match in re.finditer(r"I couldn't open database file ([^\s]+)", bibtex):
            missing.add(f"数据库文件 {match.group(1)}")
        for match in re.finditer(r"Warning--empty\s+(\S+)\s+in\s+([^\n]+)", bibtex):
            warnings.append(
                f"BibTeX 提示字段为空：{match.group(1)} in {match.group(2).strip()}"
            )

    aux = log.with_suffix(".aux")
    if aux.is_file():
        aux_text = aux.read_text(encoding="utf-8", errors="replace")
        cited: set[str] = set()
        for match in re.finditer(r"\\citation\{([^}]*)\}", aux_text):
            cited.update(key.strip() for key in match.group(1).split(",") if key.strip())
        if "*" not in cited:
            bib_files: list[Path] = []
            for match in re.finditer(r"\\bibdata\{([^}]*)\}", aux_text):
                for name in match.group(1).split(","):
                    name = name.strip()
                    if name:
                        bib_files.append(aux.parent / f"{name}.bib")
            bib_keys: set[str] = set()
            for bib_file in bib_files:
                if not bib_file.is_file():
                    continue
                bib_text = bib_file.read_text(encoding="utf-8", errors="replace")
                for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", bib_text):
                    if match.group(1).lower() not in {"string", "preamble", "comment"}:
                        bib_keys.add(match.group(2))
            unused = sorted(bib_keys - cited)
            if unused:
                warnings.append(f"bib 中未被引用的条目：{', '.join(unused)}")

    errors = [f"未定义 citation：{key}" for key in sorted(missing)]
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--doc", choices=DOCS, required=True, help="文档类型")
    parser.add_argument("--pdf", required=True, help="待检查的 PDF")
    parser.add_argument("--json", help="过程文档的输入 JSON；论文不需要")
    parser.add_argument(
        "--log",
        help="LaTeX 日志；默认取 PDF 同目录同名 .log，.blg 自动取同目录同名文件",
    )
    parser.add_argument(
        "--allow-blank-form",
        action="store_true",
        help="四张单页表允许 comments 留空（空白表手写）",
    )
    args = parser.parse_args()

    pdf = Path(args.pdf).expanduser()
    if not pdf.is_absolute():
        pdf = (Path.cwd() / pdf).resolve()
    json_path = None
    if args.json:
        json_path = Path(args.json).expanduser()
        if not json_path.is_absolute():
            json_path = (Path.cwd() / json_path).resolve()
    log_path = None
    if args.log:
        log_path = Path(args.log).expanduser()
        if not log_path.is_absolute():
            log_path = (Path.cwd() / log_path).resolve()

    errors: list[str] = []
    warnings: list[str] = []

    print(f"[门禁] {args.doc}：{pdf}", flush=True)
    if not pdf.is_file():
        print(f"[失败] PDF 不存在：{pdf}", file=sys.stderr)
        return 1
    if pdf.suffix.lower() != ".pdf":
        errors.append(f"文件不是 .pdf：{pdf.name}")

    if args.doc == "thesis" and args.json:
        warnings.append("论文不使用 --json；已忽略。")

    source_errors, source_warnings = _check_source(
        args.doc, json_path, args.allow_blank_form
    )
    errors.extend(source_errors)
    warnings.extend(source_warnings)

    if not errors:
        print("[通过] 源数据/schema")
    for error in source_errors:
        print(f"[失败] {error}", file=sys.stderr)

    try:
        pages = _pdfinfo_pages(pdf)
    except RuntimeError as exc:
        errors.append(str(exc))
        print(f"[失败] {exc}", file=sys.stderr)
        pages = 0
    if pages:
        print(f"[信息] 页数：{pages}")
        if args.doc in ASSESSMENTS and pages != 1:
            errors.append(f"单页表必须 1 页，实际 {pages} 页")
            print(f"[失败] 单页表必须 1 页，实际 {pages} 页", file=sys.stderr)

    try:
        text = _pdftotext(pdf)
    except RuntimeError as exc:
        errors.append(str(exc))
        print(f"[失败] {exc}", file=sys.stderr)
        text = ""
    if text.strip():
        chars = len(_normal(text))
        if chars < 20:
            errors.append(f"PDF 文本层过短（{chars} 字符），可能是空白页或字体未嵌入")
            print(f"[失败] PDF 文本层过短：{chars} 字符", file=sys.stderr)
        else:
            print(f"[信息] 文本层：{chars} 字符")
        hits = _scan(text, PLACEHOLDERS)
        if hits:
            errors.append(f"PDF 含占位/示例文字：{', '.join(hits)}")
            print(f"[失败] PDF 含占位/示例文字：{', '.join(hits)}", file=sys.stderr)
        else:
            print("[通过] PDF 未发现占位/示例文字")
    else:
        errors.append("PDF 没有可提取文本（可能是空白页或纯图片）")
        print("[失败] PDF 没有可提取文本", file=sys.stderr)

    citation_errors, citation_warnings = _check_citations(pdf, log_path)
    errors.extend(citation_errors)
    warnings.extend(citation_warnings)
    if citation_errors:
        for error in citation_errors:
            print(f"[失败] {error}", file=sys.stderr)
    elif not citation_warnings:
        print("[通过] citation")

    for warning in warnings:
        print(f"[提示] {warning}")

    if errors:
        print(f"\n交付门禁失败：{len(errors)} 项。先修正，不要交付。", file=sys.stderr)
        return 1

    print("\n交付门禁通过；仍需目检至少 1 页 150 DPI 中文密集页，并写清未检查项。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
