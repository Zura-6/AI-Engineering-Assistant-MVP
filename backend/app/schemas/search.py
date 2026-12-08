"""Pydantic schemas for semantic search and source citations."""

from typing import Literal
from pydantic import BaseModel, Field


RetrievalMode = Literal["hybrid", "semantic", "keyword"]


class SourceCitation(BaseModel):
    """Citation metadata for a retrieved document chunk."""

    citation_id: str
    document_id: str
    filename: str
    chunk_index: int
    page_number: int | None = None
    score: float
    excerpt: str


class SearchRequest(BaseModel):
    """Request body for semantic search."""

    query: str = Field(..., min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    min_score: float = Field(default=0.0, ge=0.0, le=1.0)
    document_id: str | None = None
    retrieval_mode: RetrievalMode = "hybrid"


class SearchResponse(BaseModel):
    """Response body for semantic search."""

    query: str
    results: list[SourceCitation]
    total_results: int
    message: str

