"""Gradio application entrypoint for Math AI Solver."""

from __future__ import annotations

import logging
import gradio as gr

from core.ai import GroqMathClient
from core.formatter import to_latex, verified_markdown, warning_markdown
from core.solver import solve_with_sympy
from core.utils import configure_logging, load_environment

load_environment()
configure_logging()
LOGGER = logging.getLogger(__name__)
AI_CLIENT = GroqMathClient()

EXAMPLES = [
    "solve x²+5x+6=0",
    "integrate x²+5x",
    "differentiate sin(x)",
    "factor x²−9",
    "expand (x+2)^3",
    "determinant Matrix([[1, 2], [3, 4]])",
    "inverse Matrix([[1, 2], [3, 4]])",
    "series sin(x)",
]

CSS = """
.gradio-container {max-width: 1180px !important; margin: auto;}
#title {text-align: center; margin-bottom: 0;}
#subtitle {text-align: center; opacity: 0.82; margin-top: 0;}
#status_box textarea {font-weight: 700;}
"""


def solve_question(question: str, history: list[list[str]]) -> tuple[str, str, list[list[str]], list[list[str]], str]:
    """Solve a math question and return Markdown, status, session history and copy text."""
    if not question.strip():
        message = warning_markdown("Empty Input. Please enter a mathematics question.")
        return message, "⚠️ Empty input", history, history, message

    result = solve_with_sympy(question)
    try:
        if result.succeeded:
            answer = to_latex(result.answer)
            status = f"✅ Verified by SymPy ({result.operation})"
            try:
                markdown = AI_CLIENT.explain_verified(question, answer)
            except Exception as exc:
                LOGGER.exception("Groq explanation failed")
                markdown = verified_markdown(question, result.answer) + (
                    "\n\n> ⚠️ Groq explanation unavailable: " + str(exc)
                )
                status = "✅ Verified by SymPy; ⚠️ Groq explanation unavailable"
        else:
            warning = "This answer is AI generated because SymPy could not verify it."
            try:
                markdown = f"> ⚠️ {warning}\n\n" + AI_CLIENT.solve_unverified(question)
                status = "⚠️ AI generated; not SymPy verified"
            except Exception as exc:
                LOGGER.exception("Groq fallback failed")
                markdown = warning_markdown(f"{result.error or warning}\nGroq error: {exc}")
                status = "❌ Unable to solve"
    except Exception as exc:
        LOGGER.exception("Unexpected application error")
        markdown = warning_markdown(f"Unexpected error: {exc}")
        status = "❌ Unexpected error"

    updated_history = [[question, status], *history][:20]
    return markdown, status, updated_history, updated_history, markdown


def clear_all() -> tuple[str, str, list[list[str]], list[list[str]], str, str]:
    """Clear the UI inputs and session state."""
    return "", "Ready", [], [], "", ""


def build_app() -> gr.Blocks:
    """Create and configure the Gradio Blocks application."""
    with gr.Blocks(theme=gr.themes.Soft(primary_hue="indigo", neutral_hue="slate"), css=CSS, title="Math AI Solver") as demo:
        gr.Markdown("# Math AI Solver", elem_id="title")
        gr.Markdown("### Solve Mathematics Step by Step using SymPy + GPT OSS 120B", elem_id="subtitle")

        history_state: gr.State = gr.State([])
        with gr.Row(equal_height=True):
            with gr.Column(scale=5):
                question = gr.Textbox(
                    label="Math Question",
                    placeholder="Example:\nsolve x²+5x+6=0\nintegrate x²+5x\ndifferentiate sin(x)\nfactor x²−9",
                    lines=10,
                    max_lines=18,
                )
                with gr.Row():
                    solve_button = gr.Button("🚀 Solve", variant="primary")
                    clear_button = gr.Button("🧹 Clear")
                    copy_button = gr.Button("📋 Copy Output")
                    theme_toggle = gr.Button("🌗 Theme Toggle")
                status = gr.Textbox("Ready", label="Status Indicator", interactive=False, elem_id="status_box")
            with gr.Column(scale=7):
                output = gr.Markdown(label="Solution", latex_delimiters=[{"left": "$$", "right": "$$", "display": True}, {"left": "\\(", "right": "\\)", "display": False}])
                copy_buffer = gr.Textbox(label="Copy Buffer", visible=False)
                history = gr.Dataframe(headers=["Question", "Status"], datatype=["str", "str"], label="Question History (current session)", interactive=False)

        gr.Examples(examples=EXAMPLES, inputs=question, label="Example Questions")
        solve_button.click(
            solve_question,
            inputs=[question, history_state],
            outputs=[output, status, history_state, history, copy_buffer],
            show_progress="full",
        )
        question.submit(
            solve_question,
            inputs=[question, history_state],
            outputs=[output, status, history_state, history, copy_buffer],
            show_progress="full",
        )
        clear_button.click(clear_all, outputs=[question, status, history_state, history, output, copy_buffer])
        copy_button.click(None, inputs=copy_buffer, js="(text) => navigator.clipboard.writeText(text || '')")
        theme_toggle.click(None, js="() => document.body.classList.toggle('dark')")
    return demo


if __name__ == "__main__":
    build_app().launch(inbrowser=True)
