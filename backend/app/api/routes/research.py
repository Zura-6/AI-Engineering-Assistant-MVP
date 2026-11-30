"""Engineering Research Assistant workflow API route."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import Settings, get_settings
from app.schemas.research import ResearchRequest, ResearchResponse
from app.services.embedding_service import EmbeddingService
from app.services.ollama_service import (
    OllamaConnectionError,
    OllamaError,
    OllamaService,
    OllamaTimeoutError,
)
from app.services.research_service import ResearchService
from app.services.vector_service import VectorService

router = APIRouter(prefix="/api/research", tags=["Research Workflow"])


def get_research_service(settings: Settings = Depends(get_settings)) -> ResearchService:
    """Dependency provider for ResearchService."""
    ollama = OllamaService(settings)
    embeddings = EmbeddingService(ollama)
    vectors = VectorService(settings)
    return ResearchService(embeddings, vectors, ollama)


@router.post("", response_model=ResearchResponse)
async def run_research_workflow(
    payload: ResearchRequest,
    service: ResearchService = Depends(get_research_service),
) -> ResearchResponse:
    """Execute the deterministic Engineering Research Assistant workflow."""
    try:
        return await service.run_research(
            question=payload.question,
            top_k=payload.top_k,
            min_score=payload.min_score,
        )
    except OllamaConnectionError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except OllamaTimeoutError as exc:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(exc)) from exc
    except OllamaError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

