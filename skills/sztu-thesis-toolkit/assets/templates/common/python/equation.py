"""Render normalized process-document equations as LaTeX."""

from __future__ import annotations

from typing import Any


GREEK_LATEX = {
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta",
    "ε": r"\epsilon", "ζ": r"\zeta", "η": r"\eta", "θ": r"\theta",
    "ι": r"\iota", "κ": r"\kappa", "λ": r"\lambda", "μ": r"\mu",
    "ν": r"\nu", "ξ": r"\xi", "ο": "o", "π": r"\pi", "ρ": r"\rho",
    "σ": r"\sigma", "τ": r"\tau", "υ": r"\upsilon", "φ": r"\phi",
    "χ": r"\chi", "ψ": r"\psi", "ω": r"\omega", "Γ": r"\Gamma",
    "Δ": r"\Delta", "Θ": r"\Theta", "Λ": r"\Lambda", "Ξ": r"\Xi",
    "Π": r"\Pi", "Σ": r"\Sigma", "Υ": r"\Upsilon", "Φ": r"\Phi",
    "Ψ": r"\Psi", "Ω": r"\Omega",
}
MATH_OPERATOR_LATEX = {
    "×": r"\times ", "·": r"\cdot ", "≤": r"\leq ", "≥": r"\geq ",
    "−": "-", "%": r"\%", " ": r"\,",
}


def _latex_text(value: str) -> str:
    return "".join(
        GREEK_LATEX.get(char, MATH_OPERATOR_LATEX.get(char, char)) for char in value
    )


def latex_math(node: dict[str, Any]) -> str:
    """Render normalized math AST to a command-injection-free LaTeX fragment."""
    node_type = node["type"]
    if node_type == "text":
        return _latex_text(node["value"])
    if node_type == "row":
        return "".join(latex_math(item) for item in node["items"])
    if node_type == "fraction":
        return rf"\frac{{{latex_math(node['numerator'])}}}{{{latex_math(node['denominator'])}}}"
    if node_type == "subscript":
        return rf"{{{latex_math(node['base'])}}}_{{{latex_math(node['sub'])}}}"
    if node_type == "superscript":
        return rf"{{{latex_math(node['base'])}}}^{{{latex_math(node['super'])}}}"
    if node_type == "square_root":
        return rf"\sqrt{{{latex_math(node['body'])}}}"
    raise AssertionError(f"unsupported normalized math node: {node_type}")


def latex_display(expression: dict[str, Any], label: str | None = None) -> str:
    """Render one centered display equation with an optional right-aligned label."""
    math = latex_math(expression)
    if label is None:
        return rf"\[\displaystyle {math}\]"
    return (
        r"\par\noindent"
        rf"\makebox[0pt][l]{{\hspace{{\linewidth}}\makebox[0pt][r]{{{label}}}}}"
        rf"\makebox[\linewidth][c]{{$\displaystyle {math}$}}\par"
    )
