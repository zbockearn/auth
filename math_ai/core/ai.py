"""Groq client wrapper for explanations and AI fallback solving."""

from __future__ import annotations

import logging

from groq import Groq

from .prompts import SYSTEM_PROMPT, UNVERIFIED_SOLVE_PROMPT, VERIFIED_EXPLANATION_PROMPT
from .utils import DEFAULT_MODEL, get_env

LOGGER = logging.getLogger(__name__)


class GroqMathClient:
    """Small adapter around the Groq SDK."""

    def __init__(self) -> None:
        self.api_key = get_env("GROQ_API_KEY")
        self.model = get_env("MODEL_NAME") or get_env("GROQ_MODEL", DEFAULT_MODEL) or DEFAULT_MODEL
        self._client = Groq(api_key=self.api_key) if self.api_key else None

    @property
    def configured(self) -> bool:
        """Return whether the Groq API key is available."""
        return self._client is not None

    def _chat(self, prompt: str) -> str:
        if not self._client:
            raise RuntimeError("GROQ_API_KEY is not configured. Copy .env.example to .env and set your key.")
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=2048,
        )
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("Groq returned an empty response.")
        return content

    def explain_verified(self, question: str, answer: str) -> str:
        """Ask Groq to explain, but not recalculate, a SymPy-verified answer."""
        prompt = VERIFIED_EXPLANATION_PROMPT.format(question=question, answer=answer)
        return self._chat(prompt)

    def solve_unverified(self, question: str) -> str:
        """Ask Groq to solve when SymPy cannot verify the result."""
        prompt = UNVERIFIED_SOLVE_PROMPT.format(question=question)
        return self._chat(prompt)
