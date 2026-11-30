"""Service for communicating with a local Ollama server over HTTP."""

from typing import Any
import httpx

from app.core.config import Settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class OllamaError(Exception):
    """Base exception for Ollama service failures."""


class OllamaConnectionError(OllamaError):
    """Raised when Ollama cannot be reached."""


class OllamaTimeoutError(OllamaError):
    """Raised when an Ollama request exceeds the configured timeout."""


class OllamaModelError(OllamaError):
    """Raised when Ollama returns an error or a required model is missing."""


class OllamaService:
    """Async client wrapper for Ollama chat, generation, embedding, and health APIs."""

    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.ollama_base_url.rstrip("/")
        self._chat_model = settings.ollama_chat_model
        self._embed_model = settings.ollama_embed_model
        self._timeout = settings.ollama_timeout_seconds

    @staticmethod
    def _model_matches(target: str, available_names: list[str]) -> bool:
        """Match model name with or without `:latest` tag."""
        target_base = target.split(":")[0]
        for name in available_names:
            if name == target or name.split(":")[0] == target_base:
                return True
        return False

    async def list_models(self) -> list[str]:
        """Return model names currently installed in Ollama."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self._base_url}/api/tags")
                response.raise_for_status()
                payload = response.json()
        except httpx.ConnectError as exc:
            raise OllamaConnectionError(
                f"Cannot connect to Ollama at {self._base_url}. Ensure Ollama is running."
            ) from exc
        except httpx.TimeoutException as exc:
            raise OllamaTimeoutError("Timed out checking Ollama availability.") from exc
        except httpx.HTTPStatusError as exc:
            raise OllamaModelError(
                f"Ollama returned HTTP {exc.response.status_code} while listing models."
            ) from exc

        models = payload.get("models", [])
        return [m.get("name", "") for m in models if m.get("name")]

    async def check_health(self) -> dict[str, Any]:
        """Inspect Ollama reachability and required chat/embedding model availability."""
        try:
            available = await self.list_models()
        except OllamaError as exc:
            return {
                "status": "degraded",
                "ollama_reachable": False,
                "ollama_base_url": self._base_url,
                "chat_model": self._chat_model,
                "chat_model_available": False,
                "embed_model": self._embed_model,
                "embed_model_available": False,
                "available_models": [],
                "message": str(exc),
            }

        chat_ok = self._model_matches(self._chat_model, available)
        embed_ok = self._model_matches(self._embed_model, available)
        all_ok = chat_ok and embed_ok

        if all_ok:
            message = "Ollama is reachable and all required models are available."
        else:
            missing = []
            if not chat_ok:
                missing.append(self._chat_model)
            if not embed_ok:
                missing.append(self._embed_model)
            message = (
                f"Ollama is reachable, but missing model(s): {', '.join(missing)}. "
                f"Run `ollama pull <model>` to install them."
            )

        return {
            "status": "ok" if all_ok else "degraded",
            "ollama_reachable": True,
            "ollama_base_url": self._base_url,
            "chat_model": self._chat_model,
            "chat_model_available": chat_ok,
            "embed_model": self._embed_model,
            "embed_model_available": embed_ok,
            "available_models": available,
            "message": message,
        }

    async def generate_chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.2,
    ) -> str:
        """Send a multi-turn chat request to Ollama and return the assistant text."""
        payload = {
            "model": self._chat_model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(f"{self._base_url}/api/chat", json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.ConnectError as exc:
            raise OllamaConnectionError(
                f"Cannot connect to Ollama at {self._base_url}. Ensure Ollama is running."
            ) from exc
        except httpx.TimeoutException as exc:
            raise OllamaTimeoutError(
                f"LLM generation timed out after {self._timeout}s."
            ) from exc
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:300]
            raise OllamaModelError(
                f"Ollama chat failed ({exc.response.status_code}): {detail}"
            ) from exc

        content = data.get("message", {}).get("content")
        if not content:
            raise OllamaModelError("Ollama returned an empty response.")
        return content

    async def generate_embedding(self, text: str) -> list[float]:
        """Generate a vector embedding for the given text using the configured embed model."""
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("Cannot generate embedding for empty text.")

        payload = {
            "model": self._embed_model,
            "input": cleaned,
        }
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(f"{self._base_url}/api/embed", json=payload)
                if response.status_code == 404:
                    # Fallback for older Ollama versions supporting /api/embeddings
                    response = await client.post(
                        f"{self._base_url}/api/embeddings",
                        json={"model": self._embed_model, "prompt": cleaned},
                    )
                response.raise_for_status()
                data = response.json()
        except httpx.ConnectError as exc:
            raise OllamaConnectionError(
                f"Cannot connect to Ollama at {self._base_url}. Ensure Ollama is running."
            ) from exc
        except httpx.TimeoutException as exc:
            raise OllamaTimeoutError("Embedding generation timed out.") from exc
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:300]
            raise OllamaModelError(
                f"Ollama embedding failed ({exc.response.status_code}): {detail}"
            ) from exc

        if "embeddings" in data and data["embeddings"]:
            return data["embeddings"][0]
        if "embedding" in data and data["embedding"]:
            return data["embedding"]
        raise OllamaModelError("Ollama returned no embedding vector.")

