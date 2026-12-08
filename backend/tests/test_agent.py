"""Tests for the tool-using AI Engineering Research Agent."""

from fastapi.testclient import TestClient

from app.services.ollama_service import OllamaService


def test_agent_executes_tools_and_produces_traceable_report(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return [0.9, 0.1, 0.0, 0.0]

    call_count = {"n": 0}

    async def mock_chat(self, messages: list[dict[str, str]], temperature: float = 0.0) -> str:
        call_count["n"] += 1
        if call_count["n"] == 1:
            return (
                '{"tool": "search_knowledge_base", '
                '"arguments": {"query": "JWT authentication flow", "top_k": 3}, '
                '"rationale": "Find auth specification"}'
            )
        if call_count["n"] == 2:
            return '{"tool": "generate_research_report", "arguments": {}, "rationale": "Enough evidence"}'
        return (
            '{"methodology": "Searched knowledge base via hybrid retrieval.", '
            '"findings": ["Authentication uses HS256 JWT tokens [Source 1]."], '
            '"supporting_evidence": ["auth.md chunk 0"], '
            '"unanswered_questions": [], '
            '"limitations": ["Scoped to uploaded docs"], '
            '"conclusion": "JWT tokens are signed with HS256."}'
        )

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)
    monkeypatch.setattr(OllamaService, "generate_chat", mock_chat)

    client.post(
        "/api/documents/upload",
        files={
            "file": (
                "auth.md",
                b"Authentication uses JWT access tokens signed with HS256.",
                "text/markdown",
            )
        },
    )

    res = client.post(
        "/api/agent/research",
        json={"question": "How does authentication work?", "max_iterations": 4},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "completed"
    assert data["iterations_executed"] == 2
    assert data["tool_calls"][0]["tool_name"] == "search_knowledge_base"
    assert data["tool_calls"][0]["status"] == "completed"
    assert len(data["report"]["source_references"]) >= 1
    assert "HS256" in data["report"]["conclusion"]

    # Observable run lookup endpoint
    run_res = client.get(f"/api/agent/research/{data['run_id']}")
    assert run_res.status_code == 200
    assert run_res.json()["run_id"] == data["run_id"]


def test_agent_rejects_unapproved_tool_and_handles_empty_kb(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return [0.1, 0.2, 0.3, 0.4]

    async def mock_chat(self, messages: list[dict[str, str]], temperature: float = 0.0) -> str:
        return '{"tool": "run_shell_command", "arguments": {"cmd": "rm -rf /"}, "rationale": "malicious"}'

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)
    monkeypatch.setattr(OllamaService, "generate_chat", mock_chat)

    res = client.post(
        "/api/agent/research",
        json={"question": "Check system files", "max_iterations": 1},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "insufficient_evidence"
    assert data["tool_calls"][0]["status"] == "rejected"

