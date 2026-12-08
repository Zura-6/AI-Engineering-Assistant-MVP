"""Chat and conversation history API routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.connection import get_db
from app.database.repositories.conversation_repository import ConversationRepository
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationCreateRequest,
    ConversationDetailResponse,
    ConversationSummary,
)
from app.services.conversation_service import (
    ConversationNotFoundError,
    ConversationService,
)
from app.services.embedding_service import EmbeddingService
from app.services.ollama_service import (
    OllamaConnectionError,
    OllamaError,
    OllamaService,
    OllamaTimeoutError,
)
from app.services.rag_service import RAGService
from app.services.vector_service import VectorService

router = APIRouter(prefix="/api", tags=["Chat & Conversations"])


def get_conversation_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ConversationService:
    """Dependency provider for ConversationService."""
    ollama = OllamaService(settings)
    embeddings = EmbeddingService(ollama)
    vectors = VectorService(settings)
    rag = RAGService(embeddings, vectors, ollama)
    repo = ConversationRepository(db)
    return ConversationService(repo, rag)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    service: ConversationService = Depends(get_conversation_service),
) -> ChatResponse:
    """Send a user message, execute RAG + LLM generation, and persist history."""
    try:
        convo, user_msg, assistant_msg = await service.send_message(
            user_text=payload.message,
            conversation_id=payload.conversation_id,
            use_rag=payload.use_rag,
            strict_rag=payload.strict_rag,
            top_k=payload.top_k,
            retrieval_mode=payload.retrieval_mode,
        )
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except OllamaConnectionError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except OllamaTimeoutError as exc:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(exc)) from exc
    except OllamaError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    return ChatResponse(
        conversation_id=convo.id,
        conversation_title=convo.title,
        user_message=service.serialize_message(user_msg),
        assistant_message=service.serialize_message(assistant_msg),
    )


@router.get("/conversations", response_model=list[ConversationSummary])
def list_conversations(
    service: ConversationService = Depends(get_conversation_service),
) -> list[ConversationSummary]:
    """List all conversations ordered by most recently updated."""
    convos = service.list_conversations()
    return [ConversationSummary.model_validate(c, from_attributes=True) for c in convos]


@router.post(
    "/conversations",
    response_model=ConversationSummary,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(
    payload: ConversationCreateRequest,
    service: ConversationService = Depends(get_conversation_service),
) -> ConversationSummary:
    """Create a new empty conversation."""
    convo = service.create_conversation(title=payload.title)
    return ConversationSummary.model_validate(convo, from_attributes=True)


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation(
    conversation_id: str,
    service: ConversationService = Depends(get_conversation_service),
) -> ConversationDetailResponse:
    """Retrieve a single conversation and all its messages."""
    try:
        convo = service.get_conversation(conversation_id)
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return ConversationDetailResponse(
        id=convo.id,
        title=convo.title,
        created_at=convo.created_at,
        updated_at=convo.updated_at,
        messages=[service.serialize_message(m) for m in convo.messages],
    )


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    service: ConversationService = Depends(get_conversation_service),
) -> dict[str, str]:
    """Delete a conversation and all associated messages."""
    try:
        service.delete_conversation(conversation_id)
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return {"message": f"Conversation '{conversation_id}' deleted."}

