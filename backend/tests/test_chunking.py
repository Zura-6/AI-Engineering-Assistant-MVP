"""Unit tests for text chunking utility."""

import pytest

from app.utils.chunking import TextSegment, chunk_segments, chunk_text


def test_chunk_text_creates_overlapping_chunks() -> None:
    text = " ".join(f"word{i}" for i in range(80))
    chunks = chunk_text(text, chunk_size=120, chunk_overlap=30)
    assert len(chunks) > 1
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))
    assert all(len(c.text) <= 120 for c in chunks)


def test_chunk_text_empty_returns_empty_list() -> None:
    assert chunk_text("   \n\t  ", chunk_size=200, chunk_overlap=40) == []


def test_chunk_text_invalid_overlap_raises() -> None:
    with pytest.raises(ValueError):
        chunk_text("hello", chunk_size=100, chunk_overlap=100)


def test_chunk_segments_preserves_page_numbers() -> None:
    segments = [
        TextSegment(text="Page one technical specification details.", page_number=1),
        TextSegment(text="Page two architecture diagram notes.", page_number=2),
    ]
    chunks = chunk_segments(segments, chunk_size=200, chunk_overlap=20)
    assert len(chunks) == 2
    assert chunks[0].page_number == 1
    assert chunks[1].page_number == 2
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1

