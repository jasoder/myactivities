import json
import logging
import os
import re
from typing import Any, Dict, Optional

import httpx

from app.ai.fallback_planner import generate_fallback_response
from app.core.security_middleware import validate_external_ai_url

logger = logging.getLogger(__name__)


class AIClient:
    """Async LLM client supporting OpenAI-compatible and Anthropic endpoints with deterministic fallback."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_url: Optional[str] = None,
        model: Optional[str] = None,
        backup_model: Optional[str] = None,
    ):
        self.api_key = os.getenv("AI_API_KEY", "") if api_key is None else api_key
        self.api_url = os.getenv("AI_API_URL", "") if api_url is None else api_url
        self.model = os.getenv("AI_MODEL", "") if model is None else model
        self.backup_model = os.getenv("AI_BACKUP_MODEL", "") if backup_model is None else backup_model

    async def _call_provider(
        self, system_prompt: str, user_prompt: str, model: str, timeout: float
    ) -> Dict[str, Any]:
        target_url = validate_external_ai_url(self.api_url)
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        is_anthropic = "anthropic.com" in target_url or target_url.endswith("/messages")

        async with httpx.AsyncClient(timeout=timeout) as client:
            if is_anthropic:
                if self.api_key:
                    headers["x-api-key"] = self.api_key
                headers["anthropic-version"] = "2023-06-01"
                payload: Dict[str, Any] = {
                    "model": model,
                    "max_tokens": 4096,
                    "system": system_prompt + "\nYou must respond with valid raw JSON only, no markdown wrapping.",
                    "messages": [{"role": "user", "content": user_prompt}],
                }
                response = await client.post(target_url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                content = (data["content"][0].get("text") or "").strip()
            else:
                if self.api_key:
                    headers["Authorization"] = f"Bearer {self.api_key}"

                endpoint = target_url
                if endpoint.endswith("/v1") or endpoint.endswith("/v1/"):
                    endpoint = f"{endpoint.rstrip('/')}/chat/completions"

                payload = {
                    "temperature": 0.3,
                    "messages": [
                        {
                            "role": "system",
                            "content": system_prompt + "\nYou must respond with valid raw JSON only, no markdown formatting.",
                        },
                        {"role": "user", "content": user_prompt},
                    ],
                }
                if model:
                    payload["model"] = model

                response = await client.post(endpoint, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                content = (data["choices"][0]["message"].get("content") or "").strip()

            if not content:
                raise ValueError("Empty AI response content")
            return self._parse_json(content)

    async def generate_json(
        self, system_prompt: str, user_prompt: str, timeout: float = 35.0
    ) -> Dict[str, Any]:
        if not self.api_url:
            return self._fallback_response(user_prompt)

        try:
            return await self._call_provider(system_prompt, user_prompt, self.model, timeout)
        except Exception as exc:
            if self.backup_model and self.backup_model != self.model:
                logger.warning("Primary AI model failed (%s). Retrying backup model %s.", exc, self.backup_model)
                try:
                    return await self._call_provider(
                        system_prompt, user_prompt, self.backup_model, min(timeout, 20.0)
                    )
                except Exception as backup_exc:
                    logger.warning("Backup AI model failed (%s). Using fallback engine.", backup_exc)
            else:
                logger.warning("AI provider failed (%s). Using adaptive fallback engine.", exc)
            return self._fallback_response(user_prompt)

    def _parse_json(self, text: str) -> Dict[str, Any]:
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        try:
            return json.loads(text)
        except Exception:
            pass

        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            sub = text[start : end + 1]
            try:
                return json.loads(sub)
            except Exception:
                cleaned = re.sub(r",\s*([\]}])", r"\1", sub)
                try:
                    return json.loads(cleaned)
                except Exception:
                    pass
        raise ValueError(f"Failed to parse structured JSON from AI response: {text[:150]}")

    def _fallback_response(self, user_prompt: str) -> Dict[str, Any]:
        return generate_fallback_response(user_prompt)
