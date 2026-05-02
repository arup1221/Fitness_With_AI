from __future__ import annotations

from typing import Any

from langchain_groq import ChatGroq

from .config import Settings
from .food_graph import run_json_graph
from .prompts import FOOD_ANALYSIS_SCHEMA, FOOD_ANALYZER_SYSTEM_PROMPT


class GroqConfigurationError(RuntimeError):
    pass


class GroqJSONClient:
    def __init__(self, settings: Settings, llm: Any | None = None):
        if not settings.groq_api_key:
            raise GroqConfigurationError("GROQ_API_KEY is missing. Add it to .env to use model-powered analysis.")
        self.model = settings.groq_model
        self.llm = llm or ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=0.2,
        )

    def analyze_food(self, context: dict[str, Any], food_input: dict[str, Any]) -> dict[str, Any]:
        payload = {
            "profile_context": context,
            "food_input": food_input,
        }
        return self.complete_json(
            FOOD_ANALYZER_SYSTEM_PROMPT,
            payload,
            schema_name="food_analysis",
            schema=FOOD_ANALYSIS_SCHEMA,
        )

    def action_json(self, system_prompt: str, payload: dict[str, Any], schema_name: str = "action_response") -> dict[str, Any]:
        return self.complete_json(system_prompt, payload, schema_name=schema_name)

    def complete_json(
        self,
        system_prompt: str,
        payload: dict[str, Any],
        schema_name: str,
        schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return run_json_graph(
            llm=self.llm,
            system_prompt=system_prompt,
            payload=payload,
            schema_name=schema_name,
            schema=schema,
        )
