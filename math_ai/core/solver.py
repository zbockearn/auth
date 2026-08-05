"""SymPy-first mathematical problem detection and solving."""

from __future__ import annotations

from dataclasses import dataclass
import logging
import re
from typing import Any

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

LOGGER = logging.getLogger(__name__)
TRANSFORMATIONS = standard_transformations + (implicit_multiplication_application, convert_xor)


@dataclass(frozen=True)
class SolveResult:
    """Result of a SymPy solving attempt."""

    succeeded: bool
    operation: str
    answer: Any | None = None
    error: str | None = None


SAFE_LOCALS: dict[str, Any] = {
    "x": sp.Symbol("x"),
    "y": sp.Symbol("y"),
    "z": sp.Symbol("z"),
    "t": sp.Symbol("t"),
    "a": sp.Symbol("a"),
    "b": sp.Symbol("b"),
    "c": sp.Symbol("c"),
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "cot": sp.cot,
    "sec": sp.sec,
    "csc": sp.csc,
    "log": sp.log,
    "ln": sp.log,
    "exp": sp.exp,
    "sqrt": sp.sqrt,
    "pi": sp.pi,
    "E": sp.E,
    "I": sp.I,
    "Matrix": sp.Matrix,
}


def normalize_input(question: str) -> str:
    """Normalize common mathematical unicode characters."""
    return (
        question.strip()
        .replace("²", "^2")
        .replace("³", "^3")
        .replace("−", "-")
        .replace("×", "*")
        .replace("÷", "/")
        .replace("π", "pi")
    )


def detect_operation(text: str) -> str:
    """Detect the requested mathematical operation from free-form text."""
    lowered = text.lower()
    operations = {
        "differentiate": ("differentiate", "derivative", "diff"),
        "integrate": ("integrate", "integral"),
        "factor": ("factor",),
        "expand": ("expand",),
        "simplify": ("simplify",),
        "limit": ("limit", "lim"),
        "determinant": ("determinant", " det"),
        "inverse": ("inverse", "invert"),
        "eigenvalues": ("eigenvalues", "eigen values"),
        "eigenvectors": ("eigenvectors", "eigen vectors"),
        "series": ("series",),
        "roots": ("roots", "root"),
        "solve": ("solve", "=", "equation"),
    }
    for operation, keywords in operations.items():
        if any(keyword in lowered for keyword in keywords):
            return operation
    return "simplify"


def strip_command(text: str, operation: str) -> str:
    """Remove leading natural-language command words before parsing."""
    pattern = rf"^\s*({operation}|solve|simplify|expand|factor|differentiate|derivative|diff|integrate|integral|limit|lim|determinant|inverse|eigenvalues|eigenvectors|series|roots?)\s+"
    return re.sub(pattern, "", text, flags=re.IGNORECASE).strip()


def parse_math_expression(expression: str) -> Any:
    """Parse a math expression with SymPy transformations enabled."""
    return parse_expr(
        expression,
        local_dict=SAFE_LOCALS,
        transformations=TRANSFORMATIONS,
        evaluate=True,
    )


def _parse_equation(expr_text: str) -> sp.Equality | Any:
    if "=" not in expr_text:
        return parse_math_expression(expr_text)
    left, right = expr_text.split("=", 1)
    return sp.Eq(parse_math_expression(left), parse_math_expression(right))


def _parse_matrix(expr_text: str) -> sp.MatrixBase:
    parsed = parse_math_expression(expr_text)
    if isinstance(parsed, sp.MatrixBase):
        return parsed
    if isinstance(parsed, list):
        return sp.Matrix(parsed)
    raise ValueError("Expected a matrix, for example Matrix([[1, 2], [3, 4]]).")


def solve_with_sympy(question: str) -> SolveResult:
    """Attempt to solve a user question using SymPy before involving AI."""
    if not question.strip():
        return SolveResult(False, "unknown", error="Empty input. Please enter a math problem.")

    normalized = normalize_input(question)
    operation = detect_operation(normalized)
    expr_text = strip_command(normalized, operation)

    try:
        x = SAFE_LOCALS["x"]
        if operation == "solve":
            equation = _parse_equation(expr_text)
            answer = sp.solve(equation, dict=True) if isinstance(equation, sp.Equality) else sp.solve(equation, x)
        elif operation == "differentiate":
            answer = sp.diff(parse_math_expression(expr_text), x)
        elif operation == "integrate":
            answer = sp.integrate(parse_math_expression(expr_text), x)
        elif operation == "factor":
            answer = sp.factor(parse_math_expression(expr_text))
        elif operation == "expand":
            answer = sp.expand(parse_math_expression(expr_text))
        elif operation == "simplify":
            answer = sp.simplify(parse_math_expression(expr_text))
        elif operation == "limit":
            answer = sp.limit(parse_math_expression(expr_text), x, 0)
        elif operation == "determinant":
            answer = _parse_matrix(expr_text).det()
        elif operation == "inverse":
            answer = _parse_matrix(expr_text).inv()
        elif operation == "eigenvalues":
            answer = _parse_matrix(expr_text).eigenvals()
        elif operation == "eigenvectors":
            answer = _parse_matrix(expr_text).eigenvects()
        elif operation == "series":
            answer = sp.series(parse_math_expression(expr_text), x, 0, 6)
        elif operation == "roots":
            answer = sp.roots(parse_math_expression(expr_text), x)
        else:
            answer = sp.simplify(parse_math_expression(expr_text))
        return SolveResult(True, operation, answer=answer)
    except Exception as exc:  # SymPy parsing/solving is intentionally isolated.
        LOGGER.warning("SymPy failed for %r: %s", question, exc)
        return SolveResult(False, operation, error=f"SymPy could not verify this problem: {exc}")
