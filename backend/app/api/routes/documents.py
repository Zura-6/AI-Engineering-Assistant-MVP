"""Document management API routes."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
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
    service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    """Upload, validate, chunk, embed, and index a PDF, TXT, or Markdown document."""
    content = await file.read()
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
    service: DocumentService = Depends(get_document_service),
) -> DocumentListResponse:
    """List all uploaded documents and their processing status."""
    records = service.list_documents()
    items = [DocumentResponse.model_validate(r, from_attributes=True) for r in records]
    return DocumentListResponse(documents=items, total=len(items))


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

