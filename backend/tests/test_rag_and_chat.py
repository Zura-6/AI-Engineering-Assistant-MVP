"""Tests for semantic search, RAG pipeline, and conversation persistence."""

from fastapi.testclient import TestClient

from app.services.ollama_service import OllamaConnectionError, OllamaService


def test_semantic_search_and_rag_chat_with_citations(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        if "timeout" in text.lower() or "retry" in text.lower():
            return [0.9, 0.1, 0.0, 0.0]
        return [0.0, 0.0, 0.9, 0.1]

    async def mock_chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        return "Configure exponential backoff with a 30s request timeout [Source 1]."

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)
    monkeypatch.setattr(OllamaService, "generate_chat", mock_chat)

    # Index a document first
    upload_res = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "resilience.md",
                b"Always configure exponential backoff retries and a 30s timeout for HTTP clients.",
                "text/markdown",
            )
        },
    )
    assert upload_res.status_code == 201

    # Semantic search
    search_res = client.post(
        "/api/search",
        json={"query": "HTTP client timeout and retry policy", "top_k": 3},
    )
    assert search_res.status_code == 200
    search_data = search_res.json()
    assert search_data["total_results"] == 1
    assert search_data["results"][0]["filename"] == "resilience.md"

    # RAG chat creates conversation and returns citations
    chat_res = client.post(
        "/api/chat",
        json={"message": "What timeout and retry policy should we use?", "use_rag": True},
    )
    assert chat_res.status_code == 200
    chat_data = chat_res.json()
    convo_id = chat_data["conversation_id"]
    assert chat_data["assistant_message"]["answer_mode"] == "rag"
    assert len(chat_data["assistant_message"]["sources"]) == 1
    assert chat_data["assistant_message"]["sources"][0]["filename"] == "resilience.md"

    # Verify conversation persistence
    convo_res = client.get(f"/api/conversations/{convo_id}")
    assert convo_res.status_code == 200
    assert len(convo_res.json()["messages"]) == 2

    # Delete conversation
    del_res = client.delete(f"/api/conversations/{convo_id}")
    assert del_res.status_code == 200
    assert client.get(f"/api/conversations/{convo_id}").status_code == 404


def test_strict_rag_insufficient_evidence_when_kb_empty(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return [0.5, 0.5, 0.0, 0.0]

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)

    res = client.post(
        "/api/chat",
        json={
            "message": "What does our internal runbook say about Redis failover?",
            "use_rag": True,
            "strict_rag": True,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["assistant_message"]["answer_mode"] == "insufficient_evidence"
    assert data["assistant_message"]["sources"] == []


def test_chat_returns_503_when_ollama_unreachable(
    client: TestClient, monkeypatch
) -> None:
    async def mock_chat_fail(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        raise OllamaConnectionError("Ollama is not running")

    monkeypatch.setattr(OllamaService, "generate_chat", mock_chat_fail)

    res = client.post(
        "/api/chat",
        json={"message": "Explain CAP theorem", "use_rag": False},
    )
    assert res.status_code == 503

