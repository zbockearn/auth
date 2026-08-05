"""Formatting helpers for solver and UI output."""

from __future__ import annotations

from html import escape
from typing import Any

import sympy as sp


def to_latex(value: Any) -> str:
    """Convert a Python/SymPy value to LaTeX, falling back to plain text."""
    try:
        return sp.latex(value)
    except Exception:  # pragma: no cover - defensive formatting fallback
        return escape(str(value))


def final_answer_markdown(answer: Any) -> str:
    """Return a consistent final-answer Markdown block."""
    return f"## Final Answer\n\n$$\n{to_latex(answer)}\n$$"


def verified_markdown(question: str, answer: Any, explanation: str | None = None) -> str:
    """Build Markdown for a SymPy-verified solution."""
    if explanation:
        return explanation.strip()
    return (
        "# Solution\n\n"
        "## Step 1\n\n"
        "The expression was parsed and solved with SymPy first.\n\n"
        "## Step 2\n\n"
        "SymPy returned a verified symbolic result.\n\n"
        "---\n\n"
        f"{final_answer_markdown(answer)}"
    )


def warning_markdown(message: str) -> str:
    """Format warning or error text for Gradio Markdown."""
    return f"# Solution\n\n> ⚠️ {escape(message)}"
