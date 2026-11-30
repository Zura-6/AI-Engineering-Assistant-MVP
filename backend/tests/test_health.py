"""Tests for /health and /health/ai endpoints."""

from fastapi.testclient import TestClient

from app.services.ollama_service import OllamaConnectionError, OllamaService


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["app_name"] == "AI Engineering Assistant"


def test_ai_health_when_ollama_available(
    client: TestClient, monkeypatch
) -> None:
    async def mock_list_models(self) -> list[str]:
        return ["llama3.2:latest", "nomic-embed-text:latest"]

    monkeypatch.setattr(OllamaService, "list_models", mock_list_models)

    response = client.get("/health/ai")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["ollama_reachable"] is True
    assert data["chat_model_available"] is True
    assert data["embed_model_available"] is True


def test_ai_health_when_ollama_unreachable(
    client: TestClient, monkeypatch
) -> None:
    async def mock_list_models(self) -> list[str]:
        raise OllamaConnectionError("Connection refused")

    monkeypatch.setattr(OllamaService, "list_models", mock_list_models)

    response = client.get("/health/ai")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "degraded"
    assert data["ollama_reachable"] is False
    assert "Connection refused" in data["message"]

