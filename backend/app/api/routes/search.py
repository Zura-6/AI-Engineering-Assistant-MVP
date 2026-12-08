"""Semantic search API routes."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import Settings, get_settings
from app.schemas.search import SearchRequest, SearchResponse
from app.services.embedding_service import EmbeddingService
from app.services.ollama_service import (
    OllamaConnectionError,
    OllamaError,
    OllamaService,
    OllamaTimeoutError,
)
from app.services.rag_service import RAGService
from app.services.vector_service import VectorService

router = APIRouter(prefix="/api/search", tags=["Search"])


def get_rag_service(settings: Settings = Depends(get_settings)) -> RAGService:
    """Dependency provider for RAGService."""
    ollama = OllamaService(settings)
    embeddings = EmbeddingService(ollama)
    vectors = VectorService(settings)
    return RAGService(embeddings, vectors, ollama)


@router.post("", response_model=SearchResponse)
async def semantic_search(
    payload: SearchRequest,
    rag_service: RAGService = Depends(get_rag_service),
) -> SearchResponse:
    """Perform semantic vector search across indexed documents."""
    try:
        results = await rag_service.semantic_search(
            query=payload.query,
            top_k=payload.top_k,
            min_score=payload.min_score,
            document_id=payload.document_id,
            retrieval_mode=payload.retrieval_mode,
        )
    except OllamaConnectionError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except OllamaTimeoutError as exc:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(exc)) from exc
    except OllamaError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    message = (
        f"Found {len(results)} relevant chunk(s)."
        if results
        else "No matching document chunks found for this query."
    )
    return SearchResponse(
        query=payload.query,
        results=results,
        total_results=len(results),
        message=message,
    )

