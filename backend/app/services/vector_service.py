"""ChromaDB vector storage and semantic retrieval service."""

from dataclasses import dataclass
from typing import Any
import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import Settings
from app.core.logging import get_logger
from app.utils.chunking import DocumentChunk

logger = get_logger(__name__)


@dataclass(frozen=True)
class RetrievedChunk:
    """A retrieved document chunk with similarity score and source metadata."""

    chunk_id: str
    document_id: str
    filename: str
    chunk_index: int
    page_number: int | None
    content: str
    score: float


class VectorService:
    """Manages persistent ChromaDB storage and cosine-similarity retrieval."""

    def __init__(self, settings: Settings) -> None:
        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def upsert_document_chunks(
        self,
        document_id: str,
        filename: str,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> None:
        """Store chunk texts, embeddings, and citation metadata in ChromaDB."""
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings count mismatch.")
        if not chunks:
            return

        ids = [f"{document_id}_chunk_{c.chunk_index}" for c in chunks]
        documents = [c.text for c in chunks]
        metadatas: list[dict[str, Any]] = []
        for c in chunks:
            meta: dict[str, Any] = {
                "document_id": document_id,
                "filename": filename,
                "chunk_index": c.chunk_index,
            }
            if c.page_number is not None:
                meta["page_number"] = c.page_number
            metadatas.append(meta)

        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
        logger.info("Indexed %d chunks for document %s (%s)", len(chunks), filename, document_id)

    def query_similar(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        min_score: float = 0.0,
        document_id: str | None = None,
    ) -> list[RetrievedChunk]:
        """Retrieve top-k chunks ordered by cosine similarity descending."""
        count = self._collection.count()
        if count == 0:
            return []

        n_results = min(max(top_k, 1), count)
        where_filter = {"document_id": document_id} if document_id else None

        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter,
            include=["documents", "metadatas", "distances"],
        )

        ids_list = results.get("ids", [[]])[0]
        docs_list = results.get("documents", [[]])[0]
        metas_list = results.get("metadatas", [[]])[0]
        distances_list = results.get("distances", [[]])[0]

        retrieved: list[RetrievedChunk] = []
        for chunk_id, doc_text, meta, distance in zip(
            ids_list, docs_list, metas_list, distances_list
        ):
            # Chroma cosine distance is in [0, 2]; similarity = 1 - distance
            score = max(0.0, round(1.0 - float(distance), 4))
            if score < min_score:
                continue
            retrieved.append(
                RetrievedChunk(
                    chunk_id=chunk_id,
                    document_id=str(meta.get("document_id", "")),
                    filename=str(meta.get("filename", "unknown")),
                    chunk_index=int(meta.get("chunk_index", 0)),
                    page_number=meta.get("page_number"),
                    content=doc_text,
                    score=score,
                )
            )
        return retrieved

    def get_all_chunks(self, document_id: str | None = None) -> list[RetrievedChunk]:
        """Return stored chunks (optionally filtered by document_id) for BM25 or inspection."""
        if self._collection.count() == 0:
            return []
        where_filter = {"document_id": document_id} if document_id else None
        results = self._collection.get(
            where=where_filter,
            include=["documents", "metadatas"],
        )
        ids_list = results.get("ids") or []
        docs_list = results.get("documents") or []
        metas_list = results.get("metadatas") or []

        chunks: list[RetrievedChunk] = []
        for chunk_id, doc_text, meta in zip(ids_list, docs_list, metas_list):
            if doc_text is None:
                continue
            safe_meta = meta or {}
            chunks.append(
                RetrievedChunk(
                    chunk_id=chunk_id,
                    document_id=str(safe_meta.get("document_id", "")),
                    filename=str(safe_meta.get("filename", "unknown")),
                    chunk_index=int(safe_meta.get("chunk_index", 0)),
                    page_number=safe_meta.get("page_number"),
                    content=doc_text,
                    score=1.0,
                )
            )
        chunks.sort(key=lambda c: (c.document_id, c.chunk_index))
        return chunks

    def delete_document_chunks(self, document_id: str) -> None:
        """Delete all vectors belonging to a specific document_id."""
        self._collection.delete(where={"document_id": document_id})
        logger.info("Deleted vectors for document_id=%s", document_id)
