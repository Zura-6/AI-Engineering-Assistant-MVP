"""Repository for document metadata CRUD operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import DocumentRecord


class DocumentRepository:
    """Encapsulates SQLAlchemy queries for DocumentRecord."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, record: DocumentRecord) -> DocumentRecord:
        self._db.add(record)
        self._db.commit()
        self._db.refresh(record)
        return record

    def update(self, record: DocumentRecord) -> DocumentRecord:
        self._db.add(record)
        self._db.commit()
        self._db.refresh(record)
        return record

    def get_by_id(self, document_id: str) -> DocumentRecord | None:
        return self._db.get(DocumentRecord, document_id)

    def get_by_hash(self, file_hash: str) -> DocumentRecord | None:
        stmt = select(DocumentRecord).where(DocumentRecord.file_hash == file_hash)
        return self._db.scalar(stmt)

    def list_all(self) -> list[DocumentRecord]:
        stmt = select(DocumentRecord).order_by(DocumentRecord.created_at.desc())
        return list(self._db.scalars(stmt).all())

    def delete(self, record: DocumentRecord) -> None:
        self._db.delete(record)
        self._db.commit()

