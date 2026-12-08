"""API routes for the controlled tool-using AI Engineering Research Agent."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.connection import get_db
from app.database.repositories.document_repository import DocumentRepository
from app.schemas.agent import AgentResearchRequest, AgentResearchResponse
from app.services.embedding_service import EmbeddingService
from app.services.ollama_service import (
    OllamaConnectionError,
    OllamaError,
    OllamaService,
    OllamaTimeoutError,
)
from app.services.rag_service import RAGService
from app.services.research_agent import ResearchAgentService, run_registry
from app.services.vector_service import VectorService

router = APIRouter(prefix="/api/agent", tags=["Research Agent"])


def get_research_agent(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ResearchAgentService:
    """Dependency provider for ResearchAgentService."""
    ollama = OllamaService(settings)
    embeddings = EmbeddingService(ollama)
    vectors = VectorService(settings)
    rag = RAGService(embeddings, vectors, ollama)
    doc_repo = DocumentRepository(db)
    return ResearchAgentService(doc_repo, vectors, rag, ollama)


@router.post("/research", response_model=AgentResearchResponse)
async def run_agent_research(
    payload: AgentResearchRequest,
    agent: ResearchAgentService = Depends(get_research_agent),
) -> AgentResearchResponse:
    """Execute the controlled tool-using Research Agent."""
    try:
        return await agent.run(
            question=payload.question,
            max_iterations=payload.max_iterations,
            timeout_seconds=payload.timeout_seconds,
        )
    except OllamaConnectionError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except OllamaTimeoutError as exc:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(exc)) from exc
    except OllamaError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/research/{run_id}", response_model=AgentResearchResponse)
def get_agent_run(run_id: str) -> AgentResearchResponse:
    """Retrieve the observable result and tool log of a completed agent run."""
    result = run_registry.get_result(run_id)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent run '{run_id}' not found.",
        )
    return result


@router.post("/research/{run_id}/cancel")
def cancel_agent_run(run_id: str) -> dict[str, str]:
    """Signal cancellation for an active agent run."""
    if not run_registry.cancel(run_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent run '{run_id}' not found.",
        )
    return {"message": f"Cancellation requested for run '{run_id}'."}

