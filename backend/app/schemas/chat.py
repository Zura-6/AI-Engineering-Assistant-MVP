"""Pydantic schemas for chat and conversation history endpoints."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.search import RetrievalMode, SourceCitation


AnswerMode = Literal["rag", "general", "insufficient_evidence"]


class ChatRequest(BaseModel):
    """Request payload for sending a chat message."""

    message: str = Field(..., min_length=1, max_length=8000)
    conversation_id: str | None = None
    use_rag: bool = True
    strict_rag: bool = False
    top_k: int = Field(default=5, ge=1, le=15)
    retrieval_mode: RetrievalMode = "hybrid"


class MessageResponse(BaseModel):
    """A persisted chat message."""

    id: str
    conversation_id: str
    role: str
    content: str
    sources: list[SourceCitation] = Field(default_factory=list)
    answer_mode: AnswerMode | None = None
    created_at: datetime


class ChatResponse(BaseModel):
    """Response returned by POST /api/chat."""

    conversation_id: str
    conversation_title: str
    user_message: MessageResponse
    assistant_message: MessageResponse


class ConversationSummary(BaseModel):
    """Conversation metadata for sidebar listing."""

    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationCreateRequest(BaseModel):
    """Optional title when creating a new conversation."""

    title: str = Field(default="New Conversation", min_length=1, max_length=200)


class ConversationDetailResponse(BaseModel):
    """Full conversation with ordered message history."""

    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: list[MessageResponse]

