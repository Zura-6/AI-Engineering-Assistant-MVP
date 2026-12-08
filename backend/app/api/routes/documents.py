"""Document management API routes."""

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.connection import get_db
from app.database.repositories.document_repository import DocumentRepository
from app.schemas.document import (
    DocumentListResponse,
    DocumentResponse,
    DocumentUploadResponse,
)
from app.services.document_service import (
    DocumentNotFoundError,
    DocumentProcessingError,
    DocumentService,
    DocumentValidationError,
    DuplicateDocumentError,
)
from app.services.embedding_service import EmbeddingService
from app.services.ollama_service import OllamaService
from app.services.vector_service import VectorService

router = APIRouter(prefix="/api/documents", tags=["Documents"])


def get_document_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> DocumentService:
    """Dependency provider for DocumentService."""
    ollama = OllamaService(settings)
    embeddings = EmbeddingService(ollama)
    vectors = VectorService(settings)
    repo = DocumentRepository(db)
    return DocumentService(settings, repo, embeddings, vectors)


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
    service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    """Upload, validate, chunk, embed, and index a PDF, TXT, or Markdown document."""
    # Stream-read in 64KB chunks to enforce max_file_size_bytes before buffering huge files
    chunks: list[bytes] = []
    total_bytes = 0
    max_bytes = settings.max_file_size_bytes
    while True:
        chunk = await file.read(65536)
        if not chunk:
            break
        total_bytes += len(chunk)
        if total_bytes > max_bytes:
            max_mb = max_bytes // (1024 * 1024)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File exceeds maximum allowed size of {max_mb} MB.",
            )
        chunks.append(chunk)

    content = b"".join(chunks)
    filename = file.filename or ""
    try:
        record = await service.ingest_document(filename=filename, content=content)
    except DocumentValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except DuplicateDocumentError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except DocumentProcessingError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc

    return DocumentUploadResponse(
        document=DocumentResponse.model_validate(record, from_attributes=True),
        message=f"Document '{record.filename}' indexed into {record.chunk_count} chunks.",
    )


@router.get("", response_model=DocumentListResponse)
def list_documents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    service: DocumentService = Depends(get_document_service),
) -> DocumentListResponse:
    """List uploaded documents with pagination."""
    records = service.list_documents()
    sliced = records[offset : offset + limit]
    items = [DocumentResponse.model_validate(r, from_attributes=True) for r in sliced]
    return DocumentListResponse(documents=items, total=len(records))


@router.post("/{document_id}/reindex", response_model=DocumentUploadResponse)
async def reindex_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    """Re-extract, re-chunk, and re-embed an existing document (increments version)."""
    try:
        record = await service.reindex_document(document_id)
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except DocumentProcessingError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc

    return DocumentUploadResponse(
        document=DocumentResponse.model_validate(record, from_attributes=True),
        message=f"Document '{record.filename}' re-indexed (v{record.version}, {record.chunk_count} chunks).",
    )


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
def delete_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service),
) -> dict[str, str]:
    """Delete a document and its indexed vector chunks."""
    try:
        service.delete_document(document_id)
    except DocumentNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return {"message": f"Document '{document_id}' deleted successfully."}

