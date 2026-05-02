from pathlib import Path
from typing import Any

import pytest
from langchain_core.messages import AIMessage

from src.config import Settings
from src.groq_client import GroqConfigurationError, GroqJSONClient


def test_missing_api_key_errors() -> None:
    with pytest.raises(GroqConfigurationError):
        GroqJSONClient(Settings(groq_api_key=None, groq_model="openai/gpt-oss-120b", db_path=Path("data/test_groq_missing.db")))


def test_complete_json_parses_mocked_response() -> None:
    settings = Settings(groq_api_key="key", groq_model="openai/gpt-oss-120b", db_path=Path("data/test_groq_mock.db"))

    class FakeRunnable:
        kwargs: dict[str, Any] | None = None

        def bind(self, **kwargs):
            self.kwargs = kwargs
            return self

        def invoke(self, messages):
            assert self.kwargs is not None
            assert self.kwargs["response_format"]["type"] == "json_object"
            assert self.kwargs["include_reasoning"] is False
            assert len(messages) == 2
            return AIMessage(content='{"ok": true}')

    client = GroqJSONClient(settings, llm=FakeRunnable())
    assert client.complete_json("system", {"a": 1}, "test") == {"ok": True}
