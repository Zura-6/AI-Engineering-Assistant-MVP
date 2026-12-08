"""Pydantic schemas for document management endpoints."""

from datetime import datetime
from pydantic import BaseModel


class DocumentResponse(BaseModel):
    """Public representation of an indexed or failed document."""

    id: str
    filename: str
    file_type: str
    file_size_bytes: int
    version: int = 1
    chunk_count: int
    status: str
    error_message: str | None = None
    created_at: datetime


class DocumentUploadResponse(BaseModel):
    """Response returned after uploading and processing a document."""

    document: DocumentResponse
    message: str


class DocumentListResponse(BaseModel):
    """List of documents in the knowledge base."""

    documents: list[DocumentResponse]
    total: int

