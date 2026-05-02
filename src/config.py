from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
DB_PATH = DATA_DIR / "gut_health.sqlite3"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"


@dataclass(frozen=True)
class Settings:
    groq_api_key: str | None
    groq_model: str
    db_path: Path
    langchain_api_key: str | None = None
    langsmith_project: str | None = None
    langsmith_endpoint: str | None = None
    tavily_api_key: str | None = None


def load_settings() -> Settings:
    load_dotenv(ROOT_DIR / ".env")
    _configure_observability_and_tools()
    return Settings(
        groq_api_key=os.getenv("GROQ_API_KEY") or None,
        groq_model=os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL),
        langchain_api_key=os.getenv("LANGCHAIN_API_KEY") or None,
        langsmith_project=os.getenv("LANGSMITH_PROJECT") or None,
        langsmith_endpoint=os.getenv("LANGSMITH_ENDPOINT") or None,
        tavily_api_key=os.getenv("TAVILY_API_KEY") or None,
        db_path=DB_PATH,
    )


def _configure_observability_and_tools() -> None:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    for key in ("LANGCHAIN_API_KEY", "LANGSMITH_PROJECT", "LANGSMITH_ENDPOINT", "TAVILY_API_KEY"):
        value = os.getenv(key)
        if value:
            os.environ[key] = value
