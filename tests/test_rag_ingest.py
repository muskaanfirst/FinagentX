from pathlib import Path

import pytest

from rag.ingest import (
    ingest_directory_to_vector_store,
    load_documents_from_directory,
    load_text_file,
)


class FakeEmbeddingFunction:
    def name(self) -> str:
        return "default"

    def __call__(self, input: list[str]) -> list[list[float]]:
        return [[float(text.lower().count("risk")), float(len(text))] for text in input]

    def embed_query(self, input: list[str]) -> list[list[float]]:
        return self(input)

    def embed_documents(self, input: list[str]) -> list[list[float]]:
        return self(input)

    def is_legacy(self) -> bool:
        return True


def test_load_text_file(tmp_path: Path) -> None:
    note = tmp_path / "note.txt"
    note.write_text("Revenue growth and market risk.", encoding="utf-8")

    assert load_text_file(str(note)) == "Revenue growth and market risk."


def test_load_documents_from_directory_skips_unsupported_and_empty_files(tmp_path: Path) -> None:
    (tmp_path / "company.md").write_text("Competition and volatility remain important.", encoding="utf-8")
    (tmp_path / "empty.txt").write_text("", encoding="utf-8")
    (tmp_path / "ignore.csv").write_text("not,supported", encoding="utf-8")

    documents = load_documents_from_directory(str(tmp_path))

    assert len(documents) == 1
    assert documents[0]["filename"] == "company.md"
    assert "volatility" in documents[0]["text"]


def test_load_documents_from_missing_directory_raises_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Document directory not found"):
        load_documents_from_directory(str(tmp_path / "missing"))


def test_ingest_directory_to_vector_store_with_temp_files(tmp_path: Path, monkeypatch) -> None:
    documents_dir = tmp_path / "documents"
    chroma_dir = tmp_path / "chroma"
    documents_dir.mkdir()
    (documents_dir / "sample.txt").write_text(
        "Market risk and investor caution are elevated. " * 20,
        encoding="utf-8",
    )

    monkeypatch.setattr("rag.vector_store.PERSIST_DIRECTORY", chroma_dir)
    monkeypatch.setattr("rag.vector_store.EMBEDDING_FUNCTION", FakeEmbeddingFunction())

    summary = ingest_directory_to_vector_store(
        directory=str(documents_dir),
        collection_name="test_ingest_collection",
    )

    assert summary["documents_loaded"] == 1
    assert summary["chunks_added"] >= 1
    assert summary["collection_name"] == "test_ingest_collection"
    assert summary["status"] == "success"
