"""Document validation, extraction, chunking, indexing, and deletion service."""

import hashlib
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader

from app.core.config import Settings
from app.core.logging import get_logger
from app.database.repositories.document_repository import DocumentRepository
from app.models.document import DocumentRecord
from app.services.embedding_service import EmbeddingService
from app.services.ollama_service import OllamaError
from app.services.vector_service import VectorService
from app.utils.chunking import TextSegment, chunk_segments

logger = get_logger(__name__)

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".markdown"}


class DocumentValidationError(Exception):
    """Raised when an uploaded file fails type, size, or content validation."""


class DuplicateDocumentError(Exception):
    """Raised when an identical file (by SHA-256 hash) is already indexed."""


class DocumentProcessingError(Exception):
    """Raised when extraction, embedding, or vector indexing fails."""


class DocumentNotFoundError(Exception):
    """Raised when a requested document ID does not exist."""


class DocumentService:
    """Orchestrates document ingestion and lifecycle management."""

    def __init__(
        self,
        settings: Settings,
        repo: DocumentRepository,
        embedding_service: EmbeddingService,
        vector_service: VectorService,
    ) -> None:
        self._settings = settings
        self._repo = repo
        self._embeddings = embedding_service
        self._vectors = vector_service

    @staticmethod
    def validate_file(filename: str, content: bytes, max_size_bytes: int) -> str:
        """Validate filename extension, non-empty content, and size limit."""
        if not filename:
            raise DocumentValidationError("Filename is required.")
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise DocumentValidationError(
                f"Unsupported file type '{ext}'. Allowed types: PDF, TXT, MD."
            )
        if not content:
            raise DocumentValidationError("Uploaded file is empty.")
        if len(content) > max_size_bytes:
            max_mb = max_size_bytes // (1024 * 1024)
            raise DocumentValidationError(
                f"File exceeds maximum allowed size of {max_mb} MB."
            )
        return ext.lstrip(".")

    @staticmethod
    def compute_hash(content: bytes) -> str:
        """Return SHA-256 hex digest of raw file bytes."""
        return hashlib.sha256(content).hexdigest()

    @staticmethod
    def extract_segments(file_type: str, content: bytes) -> list[TextSegment]:
        """Extract text segments (with page numbers for PDFs) from file bytes."""
        if file_type == "pdf":
            try:
                reader = PdfReader(BytesIO(content))
            except Exception as exc:
                raise DocumentProcessingError(
                    f"Failed to parse PDF file: {exc}"
                ) from exc

            segments: list[TextSegment] = []
            for page_idx, page in enumerate(reader.pages, start=1):
                page_text = (page.extract_text() or "").strip()
                if page_text:
                    segments.append(TextSegment(text=page_text, page_number=page_idx))
            if not segments:
                raise DocumentProcessingError(
                    "No extractable text found in PDF (it may be scanned images without OCR)."
                )
            return segments

        # TXT or Markdown
        try:
            decoded = content.decode("utf-8")
        except UnicodeDecodeError:
            decoded = content.decode("latin-1", errors="replace")

        cleaned = decoded.strip()
        if not cleaned:
            raise DocumentProcessingError("Document contains no readable text.")
        return [TextSegment(text=cleaned, page_number=None)]

    async def ingest_document(self, filename: str, content: bytes) -> DocumentRecord:
        """Validate, deduplicate, extract, chunk, embed, and store a document."""
        safe_name = Path(filename).name
        file_type = self.validate_file(
            safe_name, content, self._settings.max_file_size_bytes
        )
        file_hash = self.compute_hash(content)

        existing = self._repo.get_by_hash(file_hash)
        if existing is not None:
            if existing.status == "indexed":
                raise DuplicateDocumentError(
                    f"Duplicate document: '{existing.filename}' with identical content is already indexed."
                )
            # Clean up prior failed record so the user can retry cleanly
            self._vectors.delete_document_chunks(existing.id)
            self._repo.delete(existing)

        record = DocumentRecord(
            filename=safe_name,
            file_type=file_type,
            file_size_bytes=len(content),
            file_hash=file_hash,
            chunk_count=0,
            status="processing",
        )
        record = self._repo.create(record)

        try:
            segments = self.extract_segments(file_type, content)
            chunks = chunk_segments(
                segments,
                chunk_size=self._settings.chunk_size,
                chunk_overlap=self._settings.chunk_overlap,
            )
            if not chunks:
                raise DocumentProcessingError("Document produced zero text chunks.")

            embeddings = await self._embeddings.embed_texts([c.text for c in chunks])
            self._vectors.upsert_document_chunks(
                document_id=record.id,
                filename=safe_name,
                chunks=chunks,
                embeddings=embeddings,
            )

            record.chunk_count = len(chunks)
            record.status = "indexed"
            record.error_message = None
            return self._repo.update(record)

        except (DocumentProcessingError, OllamaError, ValueError) as exc:
            logger.error("Document ingestion failed for %s: %s", safe_name, exc)
            record.status = "failed"
            record.error_message = str(exc)
            self._repo.update(record)
            raise DocumentProcessingError(str(exc)) from exc
        except Exception as exc:
            logger.exception("Unexpected error ingesting %s", safe_name)
            record.status = "failed"
            record.error_message = "Unexpected processing failure."
            self._repo.update(record)
            raise DocumentProcessingError("Unexpected processing failure.") from exc

    def list_documents(self) -> list[DocumentRecord]:
        """Return all documents sorted by newest first."""
        return self._repo.list_all()

    def delete_document(self, document_id: str) -> None:
        """Delete document vectors from ChromaDB and metadata from SQLite."""
        record = self._repo.get_by_id(document_id)
        if record is None:
            raise DocumentNotFoundError(f"Document '{document_id}' not found.")
        self._vectors.delete_document_chunks(document_id)
        self._repo.delete(record)

