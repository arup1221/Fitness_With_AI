from __future__ import annotations

import json
from typing import Any, NotRequired, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph

from .privacy import sanitize_for_llm


class FoodGraphState(TypedDict):
    system_prompt: str
    payload: dict[str, Any]
    schema_name: str
    schema: NotRequired[dict[str, Any] | None]
    sanitized_payload: NotRequired[dict[str, Any]]
    removed_fields: NotRequired[list[str]]
    response: NotRequired[dict[str, Any]]


def run_json_graph(
    llm: Any,
    system_prompt: str,
    payload: dict[str, Any],
    schema_name: str,
    schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    graph = build_json_graph(llm)
    result = graph.invoke(
        {
            "system_prompt": system_prompt,
            "payload": payload,
            "schema_name": schema_name,
            "schema": schema,
        }
    )
    return result["response"]


def build_json_graph(llm: Any):
    workflow = StateGraph(FoodGraphState)

    def sanitize_node(state: FoodGraphState) -> dict[str, Any]:
        sanitized = sanitize_for_llm(state["payload"])
        return {
            "sanitized_payload": sanitized["user_context_sanitized"],
            "removed_fields": sanitized["removed_fields"],
        }

    def model_node(state: FoodGraphState) -> dict[str, Any]:
        response_format = _response_format(state["schema_name"], state.get("schema"))
        runnable = llm.bind(
            response_format=response_format,
            include_reasoning=False,
        )
        message = runnable.invoke(
            [
                SystemMessage(content=state["system_prompt"]),
                HumanMessage(content=json.dumps(state["sanitized_payload"], ensure_ascii=True)),
            ]
        )
        return {"response": _parse_message_content(message.content)}

    workflow.add_node("privacy_sanitizer", sanitize_node)
    workflow.add_node("llm_json_call", model_node)
    workflow.add_edge(START, "privacy_sanitizer")
    workflow.add_edge("privacy_sanitizer", "llm_json_call")
    workflow.add_edge("llm_json_call", END)
    return workflow.compile()


def _response_format(schema_name: str, schema: dict[str, Any] | None) -> dict[str, Any]:
    if schema:
        return {
            "type": "json_schema",
            "json_schema": {
                "name": schema_name,
                "schema": schema,
            },
        }
    return {"type": "json_object"}


def _parse_message_content(content: Any) -> dict[str, Any]:
    if isinstance(content, dict):
        return content
    if isinstance(content, list):
        text = "".join(str(part.get("text", part)) if isinstance(part, dict) else str(part) for part in content)
    else:
        text = str(content or "{}")
    return json.loads(text)
