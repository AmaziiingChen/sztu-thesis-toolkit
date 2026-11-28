#!/usr/bin/env python3
"""Validate proposal JSON for the LaTeX renderer.

This module deliberately has no Word dependency; the toolkit outputs PDF only.
"""
from __future__ import annotations

import re
import sys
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
    require_object,
    require_text,
    runs_text,
)
from common.python.process_form import load_process_document_layout  # noqa: E402


SCHEMA_VERSION = "0.2"
METADATA_LIMITS = {
    "title": 80,
    "student_name": 20,
    "student_id": 30,
    "major": 40,
    "college": 50,
    "advisor": 30,
}
SECTION_KEYS = (
    "significance_and_status",
    "research_content",
    "methods_and_means",
    "research_steps",
    "references",
)
INTRO_KEYS = (
    "research_content_intro",
    "methods_and_means_intro",
    "research_steps_intro",
)
ADVISOR_TITLE_PATTERN = re.compile(r"(?:老师|教授|副教授|讲师|博士|硕士|导师)$")
TITLE_DISPLAY_WIDTH_LIMIT = 64.0
LAYOUT = load_process_document_layout(
    Path(__file__).resolve().parents[1] / "spec" / "layout.json"
)
LIST_MAX_DEPTH = LAYOUT["paragraphs"]["list_max_depth"]


def validate_data(raw: Any) -> dict[str, Any]:
    data = require_object(raw, "root")
    expected_root = {"schema_version", "metadata", "sections"}
    unknown_root = set(data) - expected_root
    if unknown_root:
        raise DataError(f"unknown root fields: {sorted(unknown_root)}")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise DataError(f"schema_version must be {SCHEMA_VERSION!r}")

    metadata = require_object(data.get("metadata"), "metadata")
    unknown_metadata = set(metadata) - set(METADATA_LIMITS)
    if unknown_metadata:
        raise DataError(f"unknown metadata fields: {sorted(unknown_metadata)}")
    clean_metadata: dict[str, Any] = {}
    for key, limit in METADATA_LIMITS.items():
        value = metadata.get(key)
        clean_metadata[key] = (
            normalize_paragraph(value, f"metadata.{key}", limit)
            if key == "title"
            else require_text(value, f"metadata.{key}", limit)
        )
    if display_width(runs_text(clean_metadata["title"])) > TITLE_DISPLAY_WIDTH_LIMIT:
        raise DataError(
            "metadata.title is too wide for the official two-line title cell "
            f"(limit {TITLE_DISPLAY_WIDTH_LIMIT:g} display units)"
        )
    if ADVISOR_TITLE_PATTERN.search(clean_metadata["advisor"]):
        raise DataError("metadata.advisor must contain the name only, without a title")

    sections = require_object(data.get("sections"), "sections")
    unknown_sections = set(sections) - set(SECTION_KEYS) - set(INTRO_KEYS)
    if unknown_sections:
        raise DataError(f"unknown section fields: {sorted(unknown_sections)}")
    clean_sections: dict[str, Any] = {}
    for key in INTRO_KEYS:
        value = sections.get(key, "")
        if not isinstance(value, str) or len(value) > 200 or "\n" in value or "\r" in value:
            raise DataError(f"sections.{key} must be a single-line string of at most 200 characters")
        clean_sections[key] = value
    for key in SECTION_KEYS:
        value = sections.get(key)
        if not isinstance(value, list) or not value:
            raise DataError(f"sections.{key} must be a non-empty array")
        if key == "significance_and_status" and len(value) < 2:
            raise DataError("sections.significance_and_status must contain at least 2 paragraphs")
        max_length = 1000 if key == "references" else 5000
        if len(value) > 50:
            raise DataError(f"sections.{key} may contain at most 50 items")
        if key in {"research_content", "methods_and_means", "research_steps"}:
            normalized_blocks = [
                normalize_content_block(
                    item,
                    f"sections.{key}[{index}]",
                    max_length,
                    max_list_depth=LIST_MAX_DEPTH,
                )
                for index, item in enumerate(value)
            ]
            clean_sections[key] = normalized_blocks
        else:
            clean_sections[key] = [
                normalize_paragraph(item, f"sections.{key}[{index}]", max_length)
                for index, item in enumerate(value)
            ]

    prepare_figure_content(
        [
            clean_sections["research_content"],
            clean_sections["methods_and_means"],
            clean_sections["research_steps"],
        ]
    )
    prepare_equation_content(
        [
            clean_sections["research_content"],
            clean_sections["methods_and_means"],
            clean_sections["research_steps"],
        ]
    )
    return {
        "schema_version": SCHEMA_VERSION,
        "metadata": clean_metadata,
        "sections": clean_sections,
    }
