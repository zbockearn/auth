"""Shared utilities for Math AI Solver."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_MODEL = "openai/gpt-oss-120b"


def configure_logging() -> None:
    """Configure application logging once at startup."""
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )


def load_environment() -> None:
    """Load environment variables from a local .env file when present."""
    env_path = Path(__file__).resolve().parents[2] / ".env"
    load_dotenv(dotenv_path=env_path if env_path.exists() else None)


def get_env(name: str, default: str | None = None) -> str | None:
    """Return a stripped environment variable value or a default."""
    value = os.getenv(name, default)
    return value.strip() if isinstance(value, str) else value
