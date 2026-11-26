from __future__ import annotations

from rag.vector_store import search_vector_store


def retrieval_agent(state: dict) -> dict:
    """Retrieve supporting evidence from the local vector store."""
    ticker = str(state.get("ticker", "")).strip().upper()
    user_query = str(state.get("query", "")).strip()
    retrieval_query = f"{ticker} {user_query}".strip()
    if not user_query:
        retrieval_query = f"{ticker} market risk competition revenue volatility"

    try:
        state["retrieved_evidence"] = search_vector_store(retrieval_query, top_k=5)
    except Exception as exc:
        state.setdefault("errors", []).append(f"Evidence retrieval failed: {exc}")
        state["retrieved_evidence"] = []

    return state


def retrieve_evidence(query: str) -> list[dict[str, object]]:
    """Compatibility helper for older retrieval calls."""
    return search_vector_store(query)
