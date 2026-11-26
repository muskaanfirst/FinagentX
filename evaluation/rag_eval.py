from __future__ import annotations

import time

from rag.vector_store import search_vector_store


def calculate_keyword_coverage(text: str, expected_keywords: list[str] | None) -> float:
    """Return the share of expected keywords found in text."""
    if not expected_keywords:
        return 0.0

    normalized_text = text.lower()
    unique_keywords = {keyword.strip().lower() for keyword in expected_keywords if keyword.strip()}
    if not unique_keywords:
        return 0.0

    matches = sum(1 for keyword in unique_keywords if keyword in normalized_text)
    return round(matches / len(unique_keywords), 4)


def run_normal_rag_baseline(
    query: str,
    top_k: int = 5,
    expected_keywords: list[str] | None = None,
) -> dict:
    """Evaluate plain vector retrieval without the agentic workflow."""
    started_at = time.perf_counter()
    errors: list[str] = []
    retrieved_chunks: list[dict] = []

    try:
        retrieved_chunks = search_vector_store(query, top_k=top_k)
    except Exception as exc:
        errors.append(str(exc))

    latency_seconds = round(time.perf_counter() - started_at, 4)
    combined_text = " ".join(chunk.get("text", "") for chunk in retrieved_chunks)

    return {
        "query": query,
        "top_k": top_k,
        "retrieved_chunks": retrieved_chunks,
        "evidence_count": len(retrieved_chunks),
        "keyword_coverage": calculate_keyword_coverage(combined_text, expected_keywords),
        "latency_seconds": latency_seconds,
        "errors": errors,
    }


def evaluate_rag_response(response: str) -> dict[str, object]:
    """Compatibility helper for older RAG evaluation calls."""
    return {"response_length": len(response), "status": "available"}
