def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    """Split text into deterministic overlapping chunks."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0.")
    if overlap < 0:
        raise ValueError("overlap cannot be negative.")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")

    clean_text = " ".join(text.split())
    if not clean_text:
        return []

    chunks: list[str] = []
    start = 0
    step = chunk_size - overlap

    while start < len(clean_text):
        chunk = clean_text[start : start + chunk_size].strip()
        if chunk:
            chunks.append(chunk)

        if start + chunk_size >= len(clean_text):
            break
        start += step

    return chunks


def retrieve(query: str) -> list[dict[str, object]]:
    """Compatibility wrapper for simple retrieval calls."""
    from rag.vector_store import search_vector_store

    return search_vector_store(query)
