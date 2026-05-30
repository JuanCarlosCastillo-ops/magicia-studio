from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from app.core.config import settings


@dataclass
class AgentResult:
    agent: str
    title: str
    payload: dict[str, Any]
    requires_approval: bool = False


class LLMClient:
    """Optional AI client.

    The product is operational even without an API key: it falls back to deterministic templates.
    When OPENAI_API_KEY is present, agents can request structured JSON from OpenAI.
    """

    def __init__(self) -> None:
        self.enabled = bool(settings.openai_api_key)

    def json_response(self, system: str, user: str, schema_hint: dict[str, Any]) -> dict[str, Any]:
        if not self.enabled:
            return {"mode": "local_template", "schema_hint": schema_hint, "note": "OPENAI_API_KEY not set."}
        try:
            from openai import OpenAI

            client = OpenAI(api_key=settings.openai_api_key)
            response = client.responses.create(
                model=settings.openai_model,
                input=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "agent_output",
                        "schema": {
                            "type": "object",
                            "additionalProperties": True,
                            "properties": schema_hint.get("properties", {}),
                        },
                    }
                },
            )
            raw = response.output_text
            return json.loads(raw)
        except Exception as exc:  # pragma: no cover - depends on external API
            return {"mode": "fallback_after_llm_error", "error": str(exc), "schema_hint": schema_hint}


class BaseAgent:
    name = "base_agent"

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        raise NotImplementedError
