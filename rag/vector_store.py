from __future__ import annotations

import hashlib
import math
from pathlib import Path
import re
from typing import Any

import chromadb

from rag.retriever import chunk_text


PERSIST_DIRECTORY = Path("data/processed/chroma")
DEFAULT_COLLECTION_NAME = "finagentx_documents"
EMBEDDING_DIMENSIONS = 64


class LocalHashEmbeddingFunction:
    """Small deterministic embedding function for local development."""

    def __call__(self, input: list[str]) -> list[list[float]]:
        return [self._embed_text(text) for text in input]

    def embed_query(self, input: list[str]) -> list[list[float]]:
        return self(input)

    def embed_documents(self, input: list[str]) -> list[list[float]]:
        return self(input)

    def name(self) -> str:
        return "default"

    def is_legacy(self) -> bool:
        return True

    def _embed_text(self, text: str) -> list[float]:
        vector = [0.0] * EMBEDDING_DIMENSIONS
        tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
            index = int(digest[:8], 16) % EMBEDDING_DIMENSIONS
            vector[index] += 1.0

        magnitude = math.sqrt(sum(value * value for value in vector))
        if magnitude == 0:
            return vector

        return [value / magnitude for value in vector]


EMBEDDING_FUNCTION = LocalHashEmbeddingFunction()


def get_chroma_client():
    """Return a persistent local ChromaDB client."""
    _configure_default_embedding_cache()
    PERSIST_DIRECTORY.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(PERSIST_DIRECTORY))


def get_or_create_collection(collection_name: str = DEFAULT_COLLECTION_NAME):
    """Return a ChromaDB collection using the default local embedding function."""
    client = get_chroma_client()
    return client.get_or_create_collection(name=collection_name, embedding_function=EMBEDDING_FUNCTION)


def reset_collection(collection_name: str = DEFAULT_COLLECTION_NAME) -> None:
    """Delete and recreate a collection."""
    client = get_chroma_client()
    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass
    client.get_or_create_collection(name=collection_name, embedding_function=EMBEDDING_FUNCTION)


def add_documents_to_vector_store(
    documents: list[dict[str, str]],
    collection_name: str = DEFAULT_COLLECTION_NAME,
) -> dict[str, int | str]:
    """Chunk documents and add them to ChromaDB."""
    if not documents:
        return {"documents_received": 0, "chunks_added": 0, "collection_name": collection_name}

    collection = get_or_create_collection(collection_name)
    ids: list[str] = []
    texts: list[str] = []
    metadatas: list[dict[str, str | int]] = []

    for document in documents:
        source = document.get("source", "")
        filename = document.get("filename", Path(source).name)
        text = document.get("text", "")

        for chunk_id, chunk in enumerate(chunk_text(text)):
            unique_id = _build_chunk_id(source, chunk_id, chunk)
            ids.append(unique_id)
            texts.append(chunk)
            metadatas.append(
                {
                    "source": source,
                    "filename": filename,
                    "chunk_id": chunk_id,
                }
            )

    if ids:
        collection.upsert(ids=ids, documents=texts, metadatas=metadatas)

    return {
        "documents_received": len(documents),
        "chunks_added": len(ids),
        "collection_name": collection_name,
    }


def search_vector_store(
    query: str,
    top_k: int = 5,
    collection_name: str = DEFAULT_COLLECTION_NAME,
) -> list[dict[str, Any]]:
    """Search ChromaDB and return JSON-ready evidence chunks."""
    clean_query = query.strip()
    if not clean_query:
        raise ValueError("Search query is required.")
    if top_k <= 0:
        raise ValueError("top_k must be greater than 0.")

    collection = get_or_create_collection(collection_name)
    if collection.count() == 0:
        return []

    results = collection.query(query_texts=[clean_query], n_results=top_k)
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    evidence: list[dict[str, Any]] = []
    for text, metadata, distance in zip(documents, metadatas, distances):
        evidence.append(
            {
                "text": text,
                "source": metadata.get("source", ""),
                "filename": metadata.get("filename", ""),
                "chunk_id": int(metadata.get("chunk_id", 0)),
                "score": float(distance),
            }
        )

    return evidence


def get_vector_store():
    """Compatibility wrapper for older vector store calls."""
    return get_or_create_collection()


def _build_chunk_id(source: str, chunk_id: int, text: str) -> str:
    raw_id = f"{source}:{chunk_id}:{text}".encode("utf-8")
    digest = hashlib.sha256(raw_id).hexdigest()[:16]
    return f"{Path(source).stem}-{chunk_id}-{digest}"


def _configure_default_embedding_cache() -> None:
    """Keep Chroma's default ONNX model cache inside the project directory."""
    try:
        from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import ONNXMiniLM_L6_V2

        ONNXMiniLM_L6_V2.DOWNLOAD_PATH = (
            PERSIST_DIRECTORY / "onnx_cache" / ONNXMiniLM_L6_V2.MODEL_NAME
        )
    except Exception:
        pass
