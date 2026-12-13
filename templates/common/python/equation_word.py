"""Render normalized process-document equations as native Word math."""

from __future__ import annotations

from typing import Any

from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Mm


def _append_omml_children(parent, node: dict[str, Any]) -> None:
    node_type = node["type"]
    if node_type == "text":
        run = OxmlElement("m:r")
        text = OxmlElement("m:t")
        text.text = node["value"]
        run.append(text)
        parent.append(run)
        return
    if node_type == "row":
        for item in node["items"]:
            _append_omml_children(parent, item)
        return
    element_names = {
        "fraction": ("m:f", (("m:num", "numerator"), ("m:den", "denominator"))),
        "subscript": ("m:sSub", (("m:e", "base"), ("m:sub", "sub"))),
        "superscript": ("m:sSup", (("m:e", "base"), ("m:sup", "super"))),
        "square_root": ("m:rad", (("m:e", "body"),)),
    }
    element_name, children = element_names[node_type]
    element = OxmlElement(element_name)
    if node_type == "square_root":
        properties = OxmlElement("m:radPr")
        degree_hidden = OxmlElement("m:degHide")
        degree_hidden.set(qn("m:val"), "1")
        properties.append(degree_hidden)
        element.append(properties)
        element.append(OxmlElement("m:deg"))
    for child_name, field in children:
        container = OxmlElement(child_name)
        _append_omml_children(container, node[field])
        element.append(container)
    parent.append(element)


def append_omml(paragraph, expression: dict[str, Any]) -> None:
    """Append a centered native Word equation to an existing paragraph."""
    math_para = OxmlElement("m:oMathPara")
    properties = OxmlElement("m:oMathParaPr")
    justification = OxmlElement("m:jc")
    justification.set(qn("m:val"), "center")
    properties.append(justification)
    math_para.append(properties)
    math = OxmlElement("m:oMath")
    _append_omml_children(math, expression)
    math_para.append(math)
    paragraph._p.append(math_para)


def append_inline_omml(paragraph, expression: dict[str, Any]) -> None:
    """Append a native inline Word math object within an ordinary paragraph."""
    math = OxmlElement("m:oMath")
    _append_omml_children(math, expression)
    paragraph._p.append(math)


def add_numbered_omml_table(
    cell,
    expression: dict[str, Any],
    label: str,
    *,
    width_mm: float,
    center_fraction: float = 0.64,
):
    """Add a borderless full-width equation row and return its three paragraphs."""
    table = cell.add_table(rows=1, cols=3)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    side_width = width_mm * (1 - center_fraction) / 2
    widths = [side_width, width_mm * center_fraction, side_width]
    table_width = table._tbl.tblPr.find(qn("w:tblW"))
    if table_width is None:
        table_width = OxmlElement("w:tblW")
        table._tbl.tblPr.insert(0, table_width)
    table_width.set(qn("w:w"), str(round(Mm(width_mm).twips)))
    table_width.set(qn("w:type"), "dxa")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{edge}")
        border.set(qn("w:val"), "nil")
        borders.append(border)
    table._tbl.tblPr.append(borders)
    row_properties = table.rows[0]._tr.get_or_add_trPr()
    row_properties.append(OxmlElement("w:cantSplit"))
    for grid_col, column_width in zip(table._tbl.tblGrid.gridCol_lst, widths, strict=True):
        grid_col.set(qn("w:w"), str(round(Mm(column_width).twips)))
    paragraphs = []
    for target, column_width in zip(table.rows[0].cells, widths, strict=True):
        target.width = Mm(column_width)
        target.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        tc_width = target._tc.get_or_add_tcPr().get_or_add_tcW()
        tc_width.set(qn("w:w"), str(round(Mm(column_width).twips)))
        tc_width.set(qn("w:type"), "dxa")
        paragraphs.append(target.paragraphs[0])
    paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraphs[1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraphs[2].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    append_omml(paragraphs[1], expression)
    paragraphs[2].add_run(label)
    return table, paragraphs
