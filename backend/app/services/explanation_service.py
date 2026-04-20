from __future__ import annotations

import json
from typing import Any

import httpx

from app.core.config import Settings


class ExplanationService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def build_recommendation_explanation(
        self,
        request_summary: dict[str, Any],
        solution_summary: dict[str, Any],
        decision: str,
        dimensions: dict[str, float],
        fallback_text: str,
    ) -> str:
        if not self.settings.llm_enabled:
            return fallback_text

        try:
            return self._call_llm(
                system_prompt=(
                    "You explain AI solution reuse recommendations for a banking AI lab. "
                    "Be concise, auditable, and business-friendly."
                ),
                user_payload={
                    "request": request_summary,
                    "solution": solution_summary,
                    "decision": decision,
                    "dimensions": dimensions,
                    "instruction": "Write a 2 sentence recommendation rationale.",
                },
                fallback_text=fallback_text,
            )
        except Exception:
            return fallback_text

    def build_gap_summary(
        self,
        request_summary: dict[str, Any],
        solution_summary: dict[str, Any],
        missing_capabilities: list[str],
        fallback_text: str,
    ) -> str:
        if not self.settings.llm_enabled:
            return fallback_text

        try:
            return self._call_llm(
                system_prompt=(
                    "You summarize capability gaps between an incoming AI request and an existing banking solution. "
                    "Be explicit and practical."
                ),
                user_payload={
                    "request": request_summary,
                    "solution": solution_summary,
                    "missing_capabilities": missing_capabilities,
                    "instruction": "Summarize the key gap in 2 sentences and mention whether extension or collaboration is sensible.",
                },
                fallback_text=fallback_text,
            )
        except Exception:
            return fallback_text

    def _call_llm(self, system_prompt: str, user_payload: dict[str, Any], fallback_text: str) -> str:
        response = httpx.post(
            f"{self.settings.llm_base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {self.settings.llm_api_key}"},
            json={
                "model": self.settings.llm_model_name,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": json.dumps(user_payload)},
                ],
                "temperature": 0.1,
            },
            timeout=15.0,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip() or fallback_text
