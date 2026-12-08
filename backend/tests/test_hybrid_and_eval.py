"""Tests for hybrid BM25 + semantic search, document versioning, re-indexing, and RAG evaluation."""

from fastapi.testclient import TestClient

from app.services.ollama_service import OllamaService
from app.utils.hybrid_search import reciprocal_rank_fusion, score_bm25
from evals.rag_eval import run_retrieval_evaluation


def test_bm25_and_rrf_rank_exact_identifier_match_first() -> None:
    corpus = [
        "General overview of web server configuration.",
        "Set OLLAMA_TIMEOUT_SECONDS=120 for production RAG prompts.",
        "React frontend uses Vite for bundling.",
    ]
    scores = score_bm25("OLLAMA_TIMEOUT_SECONDS", corpus)
    assert scores[1] > scores[0]
    assert scores[1] > scores[2]

    fused = reciprocal_rank_fusion([["doc2", "doc1"], ["doc2", "doc3"]])
    assert fused["doc2"] > fused["doc1"]
    assert fused["doc2"] > fused["doc3"]


def test_document_versioning_and_reindex(client: TestClient, monkeypatch) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return [0.5, 0.5, 0.0, 0.0]

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)

    res1 = client.post(
        "/api/documents/upload",
        files={"file": ("arch.md", b"Version 1 content about FastAPI.", "text/markdown")},
    )
    assert res1.status_code == 201
    doc1 = res1.json()["document"]
    assert doc1["version"] == 1

    # Uploading updated content with same filename increments version
    res2 = client.post(
        "/api/documents/upload",
        files={"file": ("arch.md", b"Version 2 content with ChromaDB.", "text/markdown")},
    )
    assert res2.status_code == 201
    doc2 = res2.json()["document"]
    assert doc2["version"] == 2

    # Explicit reindex increments version safely
    reindex_res = client.post(f"/api/documents/{doc2['id']}/reindex")
    assert reindex_res.status_code == 200
    assert reindex_res.json()["document"]["version"] == 3


def test_hybrid_search_endpoint(client: TestClient, monkeypatch) -> None:
    async def mock_embed(self, text: str) -> list[float]:
        return [0.2, 0.8, 0.0, 0.0]

    monkeypatch.setattr(OllamaService, "generate_embedding", mock_embed)

    client.post(
        "/api/documents/upload",
        files={
            "file": (
                "limits.txt",
                b"Configured MAX_FILE_SIZE_MB=10 and SHA-256 deduplication.",
                "text/plain",
            )
        },
    )

    for mode in ("hybrid", "semantic", "keyword"):
        res = client.post(
            "/api/search",
            json={"query": "SHA-256 deduplication", "top_k": 3, "retrieval_mode": mode},
        )
        assert res.status_code == 200
        assert res.json()["total_results"] == 1


def test_rag_evaluation_suite_is_repeatable() -> None:
    metrics = run_retrieval_evaluation(top_k=3)
    assert metrics["total_questions"] == 32
    # Lexical-only BM25 + RRF baseline (dense embeddings improve synonym recall further)
    assert metrics["mean_recall_at_k"] >= 0.75
    assert metrics["mrr"] >= 0.80
    assert metrics["insufficient_evidence_accuracy"] >= 0.80
