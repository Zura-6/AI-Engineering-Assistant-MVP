"""Tests for document upload, validation, deduplication, and deletion."""

from fastapi.testclient import TestClient

from app.services.ollama_service import OllamaConnectionError, OllamaService
from app.services.document_service import DocumentService
from app.utils.chunking import TextSegment


def _fake_embedding(_text: str) -> list[float]:
    return [0.1, 0.2, 0.3, 0.4]


def test_upload_rejects_unsupported_extension(client: TestClient) -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("script.py", b"print('hi')", "text/plain")},
    )
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_upload_rejects_empty_file(client: TestClient) -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("empty.txt", b"", "text/plain")},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_upload_rejects_oversized_file(client: TestClient) -> None:
    oversized = b"x" * (1024 * 1024 + 10)
    response = client.post(
        "/api/documents/upload",
        files={"file": ("big.txt", oversized, "text/plain")},
    )
    assert response.status_code == 400
    assert "maximum allowed size" in response.json()["detail"].lower()


def test_upload_markdown_and_prevent_duplicate(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return _fake_embedding(text)

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)

    content = b"# API Guide\nFastAPI uses Pydantic for validation and dependency injection."
    res1 = client.post(
        "/api/documents/upload",
        files={"file": ("api_guide.md", content, "text/markdown")},
    )
    assert res1.status_code == 201
    doc = res1.json()["document"]
    assert doc["filename"] == "api_guide.md"
    assert doc["status"] == "indexed"
    assert doc["chunk_count"] >= 1

    # Duplicate upload should return 409 Conflict
    res2 = client.post(
        "/api/documents/upload",
        files={"file": ("copy_api_guide.md", content, "text/markdown")},
    )
    assert res2.status_code == 409

    # List documents
    list_res = client.get("/api/documents")
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 1

    # Delete document
    del_res = client.delete(f"/api/documents/{doc['id']}")
    assert del_res.status_code == 200
    assert client.get("/api/documents").json()["total"] == 0


def test_upload_pdf_extraction(client: TestClient, monkeypatch) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return _fake_embedding(text)

    def mock_extract(file_type: str, content: bytes) -> list[TextSegment]:
        assert file_type == "pdf"
        return [TextSegment(text="Extracted PDF architecture content.", page_number=1)]

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)
    monkeypatch.setattr(DocumentService, "extract_segments", staticmethod(mock_extract))

    res = client.post(
        "/api/documents/upload",
        files={"file": ("spec.pdf", b"%PDF-1.4 mock", "application/pdf")},
    )
    assert res.status_code == 201
    assert res.json()["document"]["file_type"] == "pdf"
    assert res.json()["document"]["status"] == "indexed"


def test_upload_marks_failed_when_ollama_down(
    client: TestClient, monkeypatch
) -> None:
    async def mock_embed_fail(self, text: str) -> list[float]:
        raise OllamaConnectionError("Ollama offline")

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed_fail)

    res = client.post(
        "/api/documents/upload",
        files={"file": ("notes.txt", b"Important engineering notes.", "text/plain")},
    )
    assert res.status_code == 422

    docs = client.get("/api/documents").json()["documents"]
    assert len(docs) == 1
    assert docs[0]["status"] == "failed"
    assert "Ollama offline" in docs[0]["error_message"]

