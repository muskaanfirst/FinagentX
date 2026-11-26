from pathlib import Path

from rag.vector_store import add_documents_to_vector_store, reset_collection, search_vector_store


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


def test_vector_store_add_and_search_with_temp_collection(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("rag.vector_store.PERSIST_DIRECTORY", tmp_path / "chroma")
    monkeypatch.setattr("rag.vector_store.EMBEDDING_FUNCTION", FakeEmbeddingFunction())
    collection_name = "test_vector_collection"
    reset_collection(collection_name)

    documents = [
        {
            "source": "sample.txt",
            "filename": "sample.txt",
            "text": "The company faces market risk, volatility, and competition. " * 10,
        }
    ]

    summary = add_documents_to_vector_store(documents, collection_name=collection_name)
    results = search_vector_store("market risk", top_k=2, collection_name=collection_name)

    assert summary["chunks_added"] >= 1
    assert len(results) >= 1
    assert "market risk" in results[0]["text"].lower()
    assert results[0]["filename"] == "sample.txt"
    assert "score" in results[0]


def test_vector_store_handles_empty_documents(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("rag.vector_store.PERSIST_DIRECTORY", tmp_path / "chroma")
    monkeypatch.setattr("rag.vector_store.EMBEDDING_FUNCTION", FakeEmbeddingFunction())

    summary = add_documents_to_vector_store([], collection_name="test_empty_collection")

    assert summary["documents_received"] == 0
    assert summary["chunks_added"] == 0
