"""Validate and normalize the shared Word/LaTeX task-book input."""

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
from common.python.typography import load_document_layout  # noqa: E402


SCHEMA_VERSION = "0.1"
LAYOUT = load_document_layout(Path(__file__).resolve().parents[1] / "spec" / "layout.json")
LIST_MAX_DEPTH = LAYOUT["paragraphs"]["list_max_depth"]
TITLE_DISPLAY_WIDTH_LIMIT = 80.0
GRADUATION_YEAR_MIN = 2000
GRADUATION_YEAR_MAX = 2100

METADATA_LIMITS = {
    "student_name": 20,
    "student_id": 30,
    "college": 50,
    "major": 50,
    "class_name": 30,
    "advisor": 30,
}

ADVISOR_TITLE_PATTERN = re.compile(
    r"(?:老师|导师|教授|副教授|讲师|研究员|副研究员|工程师|高级工程师|博士|硕士)"
    r"(?:\s*[）)])?\s*$"
)
TOPIC_NATURES = {"graduation_design", "graduation_thesis"}
SOURCE_TYPES = {"research_project", "practice_project", "self_proposed"}
CURRENT_TOPIC_SOURCE_TYPES = {
    "vertical_research", "horizontal_research", "industry_project", "student_practice", "other",
}
PROJECT_LEVELS = {"national", "provincial_ministerial", "other"}
SELF_PROPOSED_BY = {"teacher", "student", "teacher_student_joint"}
TOPIC_DETAIL_LIMITS = {
    "vertical_research": 5,
    "horizontal_research": 18,
    "industry_project": 8,
    "other": 13,
}
TOPIC_LINE_BREAK = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")


def cover_title_line_candidates(runs: list[dict[str, Any]]) -> list[list[list[dict[str, Any]]]]:
    """Return one- and two-line candidates without changing rich text styles."""
    text = "".join(run["text"] for run in runs)
    styled_ranges = []
    offset = 0
    for run in runs:
        end = offset + len(run["text"])
        styled_ranges.append((offset, end, run))
        offset = end

    def segment(start: int, end: int) -> list[dict[str, Any]]:
        while start < end and text[start].isspace():
            start += 1
        while start < end and text[end - 1].isspace():
            end -= 1
        parts = [
            {**run, "text": text[max(start, left):min(end, right)]}
            for left, right, run in styled_ranges
            if left < end and right > start and start < end
        ]
        return parts

    if "\n" in text:
        bounds = [(match.start(), match.end()) for match in re.finditer(r"[^\n]+", text) if match.group().strip()]
        if not 1 <= len(bounds) <= 2:
            raise DataError("metadata.title must occupy one or two cover lines")
        return [[segment(*bound) for bound in bounds]]

    preferred = []
    fallback = []
    for split in range(len(text) - 1, 0, -1):
        left, right = text[split - 1], text[split]
        if not text[:split].strip() or not text[split:].strip() or right.isspace():
            continue
        inside_latin_word = left.isascii() and right.isascii() and left.isalnum() and right.isalnum()
        if inside_latin_word or right in "，。；：！？、,.!?;:）)]】》〉」』”’…":
            fallback.append(split)
        else:
            preferred.append(split)
    return [
        [runs],
        *([segment(0, split), segment(split, len(text))] for split in preferred + fallback),
    ]


def _require_exact_fields(
    value: dict[str, Any],
    path: str,
    *,
    required: set[str],
    optional: set[str] | None = None,
) -> None:
    optional = optional or set()
    missing = required - set(value)
    if missing:
        raise DataError(f"missing fields in {path}: {sorted(missing)}")
    unknown = set(value) - required - optional
    if unknown:
        raise DataError(f"unknown fields in {path}: {sorted(unknown)}")


def _require_enum(value: Any, path: str, allowed: set[str]) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise DataError(f"{path} must be one of {sorted(allowed)}")
    return value


def _normalize_blocks(
    value: Any,
    path: str,
    *,
    max_items: int,
    min_items: int = 1,
    max_length: int = 5000,
) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not min_items <= len(value) <= max_items:
        raise DataError(
            f"{path} must contain {min_items} to {max_items} content blocks"
        )
    return [
        normalize_content_block(
            block,
            f"{path}[{index}]",
            max_length,
            max_list_depth=LIST_MAX_DEPTH,
        )
        for index, block in enumerate(value)
    ]


def _normalize_schedule(value: Any) -> list[dict[str, Any]]:
    path = "sections.schedule"
    if not isinstance(value, list) or not 1 <= len(value) <= 60:
        raise DataError(f"{path} must contain 1 to 60 entries")
    clean: list[dict[str, Any]] = []
    for index, raw_entry in enumerate(value):
        entry_path = f"{path}[{index}]"
        entry = require_object(raw_entry, entry_path)
        _require_exact_fields(
            entry,
            entry_path,
            required={"period", "content"},
        )
        clean.append(
            {
                "period": require_text(entry["period"], f"{entry_path}.period", 50),
                "content": normalize_paragraph(
                    entry["content"], f"{entry_path}.content", 1500
                ),
            }
        )
    return clean


def _normalize_references(value: Any) -> list[list[dict[str, Any]]]:
    path = "sections.references"
    if not isinstance(value, list) or not 1 <= len(value) <= 100:
        raise DataError(f"{path} must contain 1 to 100 entries")
    return [
        _normalize_text_paragraph(item, f"{path}[{index}]", 1500)
        for index, item in enumerate(value)
    ]


def _normalize_text_paragraph(value: Any, path: str, maximum: int) -> list[dict[str, Any]]:
    runs = normalize_paragraph(value, path, maximum)
    if any(run.get("type") == "inline_equation" for run in runs):
        raise DataError(f"{path} supports text and scripts; inline equations belong in the body")
    return runs


def _normalize_topic_information(value: Any) -> dict[str, Any]:
    path = "sections.topic_information"
    topic = require_object(value, path)
    _require_exact_fields(topic, path, required={"nature", "source"})
    nature = _require_enum(topic["nature"], f"{path}.nature", TOPIC_NATURES)

    source_path = f"{path}.source"
    source = require_object(topic["source"], source_path)
    if "type" not in source:
        raise DataError(f"missing fields in {source_path}: ['type']")
    source_type = _require_enum(source["type"], f"{source_path}.type", SOURCE_TYPES)

    if source_type == "practice_project":
        _require_exact_fields(source, source_path, required={"type"})
        clean_source: dict[str, Any] = {"type": source_type}
    elif source_type == "self_proposed":
        _require_exact_fields(
            source,
            source_path,
            required={"type", "self_proposed_by"},
        )
        clean_source = {
            "type": source_type,
            "self_proposed_by": _require_enum(
                source["self_proposed_by"],
                f"{source_path}.self_proposed_by",
                SELF_PROPOSED_BY,
            ),
        }
    else:
        _require_exact_fields(
            source,
            source_path,
            required={"type", "research_project"},
        )
        project_path = f"{source_path}.research_project"
        project = require_object(source["research_project"], project_path)
        _require_exact_fields(
            project,
            project_path,
            required={"level", "project_number"},
            optional={"other_level"},
        )
        level = _require_enum(project["level"], f"{project_path}.level", PROJECT_LEVELS)
        clean_project = {
            "level": level,
            "project_number": require_text(
                project["project_number"], f"{project_path}.project_number", 50
            ),
        }
        if level == "other":
            clean_project["other_level"] = require_text(
                project.get("other_level"), f"{project_path}.other_level", 50
            )
        elif "other_level" in project:
            raise DataError(
                f"{project_path}.other_level is allowed only when level is 'other'"
            )
        clean_source = {"type": source_type, "research_project": clean_project}

    return {"nature": nature, "source": clean_source}


def _normalize_topic_information_2027(value: Any) -> dict[str, Any]:
    path = "sections.topic_information"
    topic = require_object(value, path)
    _require_exact_fields(topic, path, required={"nature", "source", "proposal_method"})
    nature = _require_enum(topic["nature"], f"{path}.nature", TOPIC_NATURES)
    proposal_method = _require_enum(
        topic["proposal_method"], f"{path}.proposal_method", SELF_PROPOSED_BY,
    )
    source_path = f"{path}.source"
    source = require_object(topic["source"], source_path)
    source_type = _require_enum(source.get("type"), f"{source_path}.type", CURRENT_TOPIC_SOURCE_TYPES)
    clean_source: dict[str, Any] = {"type": source_type}
    required = {"type"}
    detail_field = None
    if source_type == "vertical_research":
        level = _require_enum(source.get("level"), f"{source_path}.level", PROJECT_LEVELS)
        required.add("level")
        clean_source["level"] = level
        if level == "other":
            detail_field = "other_level"
    elif source_type in {"horizontal_research", "industry_project"}:
        detail_field = "organization"
    elif source_type == "other":
        detail_field = "description"

    if detail_field is not None:
        required.add(detail_field)
        field_path = f"{source_path}.{detail_field}"
        raw_text = source.get(detail_field)
        if not isinstance(raw_text, str) or TOPIC_LINE_BREAK.search(raw_text):
            raise DataError(f"{field_path} must be a single line")
        detail = raw_text.strip()
        if detail_field == "other_level":
            # The official form supplies the trailing 级 outside the fill line.
            if detail == "级":
                raise DataError(f"{field_path} must include a level name before 级")
            detail = detail.removesuffix("级").rstrip()
        limit = TOPIC_DETAIL_LIMITS[source_type]
        if len(detail) > limit:
            raise DataError(f"{field_path} exceeds {limit} characters")
        clean_source[detail_field] = detail
    _require_exact_fields(source, source_path, required=required)
    return {"nature": nature, "source": clean_source, "proposal_method": proposal_method}


def validate_data(raw: Any) -> dict[str, Any]:
    """Return one deterministic normalized model for both output renderers."""

    data = require_object(raw, "root")
    _require_exact_fields(
        data,
        "root",
        required={"schema_version", "metadata", "sections"},
    )
    if data["schema_version"] != SCHEMA_VERSION:
        raise DataError(f"schema_version must be {SCHEMA_VERSION!r}")

    metadata = require_object(data["metadata"], "metadata")
    _require_exact_fields(
        metadata,
        "metadata",
        required=set(METADATA_LIMITS) | {"graduation_year", "title"},
    )
    graduation_year = metadata["graduation_year"]
    if (
        isinstance(graduation_year, bool)
        or not isinstance(graduation_year, int)
        or not GRADUATION_YEAR_MIN <= graduation_year <= GRADUATION_YEAR_MAX
    ):
        raise DataError(
            "metadata.graduation_year must be an integer from "
            f"{GRADUATION_YEAR_MIN} to {GRADUATION_YEAR_MAX}"
        )
    title = _normalize_text_paragraph(metadata["title"], "metadata.title", 100)
    if display_width(runs_text(title)) > TITLE_DISPLAY_WIDTH_LIMIT:
        raise DataError(
            "metadata.title exceeds the official cover/table capacity "
            f"(limit {TITLE_DISPLAY_WIDTH_LIMIT:g} display units)"
        )
    clean_metadata = {
        "graduation_year": graduation_year,
        "title": title,
        **{
            key: require_text(metadata[key], f"metadata.{key}", limit)
            for key, limit in METADATA_LIMITS.items()
        },
    }
    if ADVISOR_TITLE_PATTERN.search(clean_metadata["advisor"]):
        raise DataError("metadata.advisor must contain the name only, without a title")

    sections = require_object(data["sections"], "sections")
    _require_exact_fields(
        sections,
        "sections",
        required={
            "basic_content_and_requirements",
            "schedule",
            "required_materials",
            "references",
            "topic_information",
        },
    )
    clean_sections = {
        "basic_content_and_requirements": _normalize_blocks(
            sections["basic_content_and_requirements"],
            "sections.basic_content_and_requirements",
            max_items=80,
        ),
        "schedule": _normalize_schedule(sections["schedule"]),
        "required_materials": _normalize_blocks(
            sections["required_materials"],
            "sections.required_materials",
            max_items=50,
            min_items=0,
        ),
        "references": _normalize_references(sections["references"]),
        "topic_information": (
            _normalize_topic_information_2027 if graduation_year >= 2027 else _normalize_topic_information
        )(sections["topic_information"]),
    }
    content_groups = [
        clean_sections["basic_content_and_requirements"],
        [{"type": "paragraph", "runs": entry["content"]} for entry in clean_sections["schedule"]],
        clean_sections["required_materials"],
    ]
    prepare_figure_content(content_groups)
    prepare_equation_content(content_groups)
    return {
        "schema_version": SCHEMA_VERSION,
        "metadata": clean_metadata,
        "sections": clean_sections,
    }
