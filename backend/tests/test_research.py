"""Tests for the Engineering Research Assistant workflow."""

from fastapi.testclient import TestClient

from app.services.ollama_service import OllamaService


def test_research_workflow_with_empty_kb_returns_insufficient_evidence(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return [0.1, 0.2, 0.3, 0.4]

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)

    res = client.post(
        "/api/research",
        json={"question": "How is authentication implemented in this system?"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "insufficient_evidence"
    assert len(data["steps"]) == 4
    assert data["steps"][3]["status"] == "skipped"
    assert data["sources"] == []


def test_research_workflow_synthesizes_structured_findings(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return [0.8, 0.2, 0.0, 0.0]

    async def mock_chat(self, messages: list[dict[str, str]], temperature: float = 0.1) -> str:
        return (
            "## Summary\n"
            "The service uses JWT tokens with 15-minute expiry [Source 1].\n\n"
            "## Key Findings\n"
            "- Access tokens expire after 15 minutes [Source 1].\n\n"
            "## Gaps and Limitations\n"
            "- Refresh token rotation interval is not specified."
        )

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)
    monkeypatch.setattr(OllamaService, "generate_chat", mock_chat)

    client.post(
        "/api/documents/upload",
        files={
            "file": (
                "auth_spec.txt",
                b"Authentication uses signed JWT access tokens with a 15-minute TTL.",
                "text/plain",
            )
        },
    )

    res = client.post(
        "/api/research",
        json={"question": "How does token expiration work?", "top_k": 4, "min_score": 0.1},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "completed"
    assert "JWT" in data["summary"]
    assert len(data["key_findings"]) >= 1
    assert len(data["gaps_and_limitations"]) >= 1
    assert len(data["sources"]) == 1
    assert data["sources"][0]["filename"] == "auth_spec.txt"

