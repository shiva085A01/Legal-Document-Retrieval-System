"""
Ollama provider -- talks to a locally running Ollama server
(https://ollama.com). This is the default, zero-API-key provider so
LegalGPT works fully offline out of the box, as long as the user has
Ollama installed and has pulled a model (e.g. `ollama pull llama3`).
"""
import json
import os
from typing import AsyncIterator, List

import httpx

from app.core.exceptions import LLMProviderError
from app.services.llm.base import ChatTurn, LLMProvider


class OllamaProvider(LLMProvider):
    name = "ollama"

    def __init__(self, base_url: str, model: str):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._resolved_model: str | None = None

    async def _resolve_model(self, client: httpx.AsyncClient) -> str:
        if self._resolved_model:
            return self._resolved_model
        try:
            resp = await client.get(f"{self.base_url}/api/tags", timeout=5.0)
            if resp.status_code == 200:
                tags = [m.get("name") for m in resp.json().get("models", [])]
                # Direct match or version match
                for t in tags:
                    if t == self.model or t.startswith(f"{self.model}:") or self.model.startswith(f"{t}:"):
                        self._resolved_model = t
                        return t
                # Prefer llama3.2:1b if present for speed
                for preferred in ("llama3.2:1b", "llama3.2:latest", "llama3:latest", "llama3"):
                    if preferred in tags:
                        self._resolved_model = preferred
                        return preferred
                if tags:
                    self._resolved_model = tags[0]
                    return tags[0]
        except Exception:
            pass
        self._resolved_model = self.model
        return self.model

    async def generate(self, messages: List[ChatTurn], *, temperature: float, max_tokens: int) -> str:
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                model = await self._resolve_model(client)
                payload = {
                    "model": model,
                    "messages": messages,
                    "stream": False,
                    "keep_alive": "60m",
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "num_ctx": 2048,
                        "num_thread": os.cpu_count() or 8,
                    },
                }
                resp = await client.post(f"{self.base_url}/api/chat", json=payload)
                resp.raise_for_status()
                data = resp.json()
                return data.get("message", {}).get("content", "")
        except httpx.ConnectError as exc:
            raise LLMProviderError(
                f"Could not reach Ollama at {self.base_url}. Is Ollama running? "
                "Run `ollama serve` or start Ollama from the Windows application menu."
            ) from exc
        except Exception as exc:  # noqa: BLE001
            raise LLMProviderError(f"Ollama generation failed: {exc}") from exc

    async def stream(
        self, messages: List[ChatTurn], *, temperature: float, max_tokens: int
    ) -> AsyncIterator[str]:
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                model = await self._resolve_model(client)
                payload = {
                    "model": model,
                    "messages": messages,
                    "stream": True,
                    "keep_alive": "60m",
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "num_ctx": 2048,
                        "num_thread": os.cpu_count() or 8,
                    },
                }
                async with client.stream("POST", f"{self.base_url}/api/chat", json=payload) as resp:
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if not line:
                            continue
                        chunk = json.loads(line)
                        content = chunk.get("message", {}).get("content", "")
                        if content:
                            yield content
                        if chunk.get("done"):
                            break
        except httpx.ConnectError as exc:
            raise LLMProviderError(
                f"Could not reach Ollama at {self.base_url}. Is Ollama running? "
                "Run `ollama serve` or start Ollama from the Windows application menu."
            ) from exc
        except Exception as exc:  # noqa: BLE001
            raise LLMProviderError(f"Ollama streaming failed: {exc}") from exc

