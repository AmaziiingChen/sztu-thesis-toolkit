#!/usr/bin/env python3
"""Validate midterm JSON for the LaTeX renderer.

This module deliberately has no Word dependency; the toolkit outputs PDF only.
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

TEMPLATES_DIR = Path(__file__).resolve().parents[2]
if str(TEMPLATES_DIR) not in sys.path:
    sys.path.insert(0, str(TEMPLATES_DIR))

from common.python.content import (  # noqa: E402
    ContentDataError as DataError,
    display_width,
    normalize_content_block,
    normalize_paragraph,
    prepare_equation_content,
    prepare_figure_content,
    plain_runs,
    require_object,
    require_text,
    runs_text,
)
from common.python.outline_numbering import (  # noqa: E402
    number_outline_levels,
    require_numbering_style,
    style_max_depth,
)
from common.python.process_form import load_process_document_layout  # noqa: E402


SCHEMA_VERSION = "0.1"
LAYOUT = load_process_document_layout(
    Path(__file__).resolve().parents[1] / "spec" / "layout.json"
)
LIST_MAX_DEPTH = LAYOUT["paragraphs"]["list_max_depth"]
ADVISOR_TITLE_PATTERN = re.compile(r"(?:老师|教授|副教授|讲师|博士|硕士|导师)$")
METADATA_LIMITS = {
    "student_name": 20,
    "college": 50,
    "major": 50,
    "class_name": 30,
    "advisor": 30,
}
FIXED_DIRECTORY_PREFIX = ("摘要", "Abstract")
FIXED_DIRECTORY_SUFFIX = ("参考文献", "致谢")
FIXED_DIRECTORY_TITLES = frozenset((*FIXED_DIRECTORY_PREFIX, *FIXED_DIRECTORY_SUFFIX))


def validate_data(raw: Any) -> dict[str, Any]:
    data = require_object(raw, "root")
    expected_root = {"schema_version", "metadata", "sections"}
    unknown_root = set(data) - expected_root
    if unknown_root:
        raise DataError(f"unknown root fields: {sorted(unknown_root)}")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise DataError(f"schema_version must be {SCHEMA_VERSION!r}")

    metadata = require_object(data.get("metadata"), "metadata")
    expected_metadata = set(METADATA_LIMITS) | {"check_date", "title"}
    unknown_metadata = set(metadata) - expected_metadata
    if unknown_metadata:
        raise DataError(f"unknown metadata fields: {sorted(unknown_metadata)}")
    clean_metadata = {
        key: require_text(metadata.get(key), f"metadata.{key}", limit)
        for key, limit in METADATA_LIMITS.items()
    }
    if ADVISOR_TITLE_PATTERN.search(clean_metadata["advisor"]):
        raise DataError("metadata.advisor must contain the name only, without a title")
    check_date = require_text(metadata.get("check_date"), "metadata.check_date", 10)
    try:
        parsed_date = date.fromisoformat(check_date)
    except ValueError as exc:
        raise DataError("metadata.check_date must be a valid ISO date") from exc
    title = normalize_paragraph(metadata.get("title"), "metadata.title", 90)
    if display_width(runs_text(title)) > 80:
        raise DataError("metadata.title exceeds the official two-line capacity")
    clean_metadata.update({"check_date": parsed_date.isoformat(), "title": title})

    sections = require_object(data.get("sections"), "sections")
    expected_sections = {
        "editable_headings",
        "numbering_style",
        "directory",
        "main_research_content",
        "progress",
    }
    unknown_sections = set(sections) - expected_sections
    if unknown_sections:
        raise DataError(f"unknown section fields: {sorted(unknown_sections)}")

    editable_headings = sections.get("editable_headings", False)
    if not isinstance(editable_headings, bool):
        raise DataError("sections.editable_headings must be boolean")

    numbering_style = sections.get("numbering_style")
    if numbering_style is not None:
        numbering_style = require_numbering_style(
            numbering_style, "sections.numbering_style"
        )
    maximum_outline_depth = (
        style_max_depth(numbering_style) if numbering_style is not None else 6
    )

    raw_directory = sections.get("directory")
    if not isinstance(raw_directory, list) or not 1 <= len(raw_directory) <= 150:
        raise DataError("sections.directory must contain 1 to 150 items")
    clean_directory = []
    previous_level = 1
    for index, raw_item in enumerate(raw_directory):
        path = f"sections.directory[{index}]"
        item = require_object(raw_item, path)
        unknown = set(item) - {"level", "number", "title"}
        if unknown:
            raise DataError(f"unknown fields in {path}: {sorted(unknown)}")
        level = item.get("level")
        if (
            isinstance(level, bool)
            or not isinstance(level, int)
            or not 1 <= level <= maximum_outline_depth
        ):
            raise DataError(
                f"{path}.level must be an integer from 1 to {maximum_outline_depth}"
            )
        title = normalize_paragraph(item.get("title"), f"{path}.title", 200)
        if runs_text(title).strip() in FIXED_DIRECTORY_TITLES:
            continue
        if not clean_directory and level != 1:
            raise DataError("the first directory item must be level 1")
        if clean_directory and level > previous_level + 1:
            raise DataError(f"{path}.level skips an outline level")
        previous_level = level
        number = item.get("number")
        if number is not None:
            number = require_text(number, f"{path}.number", 20)
        clean_directory.append(
            {
                "level": level,
                "number": number,
                "title": title,
            }
        )

    if not clean_directory:
        raise DataError("sections.directory must contain at least one numbered body item")

    if numbering_style is not None:
        canonical_numbers = number_outline_levels(
            [item["level"] for item in clean_directory], numbering_style
        )
        for item, number in zip(clean_directory, canonical_numbers, strict=True):
            item["number"] = number

    clean_directory = [
        *(
            {"level": 1, "number": None, "title": plain_runs(title)}
            for title in FIXED_DIRECTORY_PREFIX
        ),
        *clean_directory,
        *(
            {"level": 1, "number": None, "title": plain_runs(title)}
            for title in FIXED_DIRECTORY_SUFFIX
        ),
    ]

    clean_sections: dict[str, Any] = {
        "directory": clean_directory,
        "editable_headings": editable_headings,
    }
    if numbering_style is not None:
        clean_sections["numbering_style"] = numbering_style
    for key in ("main_research_content", "progress"):
        raw_blocks = sections.get(key)
        if not isinstance(raw_blocks, list) or not 1 <= len(raw_blocks) <= 80:
            raise DataError(f"sections.{key} must contain 1 to 80 blocks")
        clean_sections[key] = [
            normalize_content_block(
                block,
                f"sections.{key}[{index}]",
                5000,
                max_list_depth=LIST_MAX_DEPTH,
            )
            for index, block in enumerate(raw_blocks)
        ]
    prepare_figure_content(
        [
            clean_sections["main_research_content"],
            clean_sections["progress"],
        ]
    )
    prepare_equation_content(
        [
            clean_sections["main_research_content"],
            clean_sections["progress"],
        ]
    )
    return {
        "schema_version": SCHEMA_VERSION,
        "metadata": clean_metadata,
        "sections": clean_sections,
    }
