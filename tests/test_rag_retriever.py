import pytest

from rag.retriever import chunk_text


def test_chunk_text_splits_with_overlap() -> None:
    text = "abcdefghijklmnopqrstuvwxyz"

    chunks = chunk_text(text, chunk_size=10, overlap=2)

    assert chunks == ["abcdefghij", "ijklmnopqr", "qrstuvwxyz"]


def test_chunk_text_avoids_empty_chunks() -> None:
    assert chunk_text("   ") == []


def test_chunk_text_rejects_invalid_parameters() -> None:
    with pytest.raises(ValueError, match="chunk_size"):
        chunk_text("hello", chunk_size=0)

    with pytest.raises(ValueError, match="overlap cannot be negative"):
        chunk_text("hello", chunk_size=10, overlap=-1)

    with pytest.raises(ValueError, match="overlap must be smaller"):
        chunk_text("hello", chunk_size=10, overlap=10)
