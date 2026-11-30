"""Configurable overlapping text chunker for document ingestion."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TextSegment:
    """Extracted text associated with an optional page number."""

    text: str
    page_number: int | None = None


@dataclass(frozen=True)
class DocumentChunk:
    """A single chunk ready for embedding and vector indexing."""

    text: str
    chunk_index: int
    page_number: int | None = None


def chunk_text(
    text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 150,
    page_number: int | None = None,
    start_index: int = 0,
) -> list[DocumentChunk]:
    """Split text into overlapping chunks, preferring natural whitespace/newline breaks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and < chunk_size.")

    normalized = " ".join(text.split())
    if not normalized:
        return []

    chunks: list[DocumentChunk] = []
    start = 0
    idx = start_index
    text_len = len(normalized)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        if end < text_len:
            # Try to break at a sentence or word boundary inside the second half of the window.
            search_start = start + (chunk_size // 2)
            split_at = normalized.rfind(". ", search_start, end)
            if split_at != -1:
                end = split_at + 1
            else:
                space_at = normalized.rfind(" ", search_start, end)
                if space_at != -1:
                    end = space_at

        piece = normalized[start:end].strip()
        if piece:
            chunks.append(
                DocumentChunk(text=piece, chunk_index=idx, page_number=page_number)
            )
            idx += 1

        if end >= text_len:
            break
        next_start = end - chunk_overlap
        start = next_start if next_start > start else end

    return chunks


def chunk_segments(
    segments: list[TextSegment],
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> list[DocumentChunk]:
    """Chunk multiple extracted text segments (e.g., PDF pages) with sequential indices."""
    all_chunks: list[DocumentChunk] = []
    next_index = 0
    for segment in segments:
        page_chunks = chunk_text(
            text=segment.text,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            page_number=segment.page_number,
            start_index=next_index,
        )
        all_chunks.extend(page_chunks)
        next_index += len(page_chunks)
    return all_chunks

