from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf"}
DEFAULT_DOCUMENT_DIRECTORY = "data/raw/documents"
DEFAULT_COLLECTION_NAME = "finagentx_documents"


def load_text_file(file_path: str) -> str:
    """Load a UTF-8 text or markdown file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    return path.read_text(encoding="utf-8").strip()


def load_pdf_file(file_path: str) -> str:
    """Extract text from a PDF file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    reader = PdfReader(str(path))
    page_text = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(page_text).strip()


def load_document(file_path: str) -> dict[str, str]:
    """Load one supported document and return source metadata plus text."""
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {extension}")

    if extension == ".pdf":
        text = load_pdf_file(str(path))
    else:
        text = load_text_file(str(path))

    return {
        "source": str(path),
        "filename": path.name,
        "text": text,
    }


def load_documents_from_directory(directory: str) -> list[dict[str, str]]:
    """Load all supported documents from a directory."""
    path = Path(directory)
    if not path.exists() or not path.is_dir():
        raise FileNotFoundError(f"Document directory not found: {directory}")

    documents: list[dict[str, str]] = []
    for file_path in sorted(path.iterdir()):
        if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        document = load_document(str(file_path))
        if document["text"]:
            documents.append(document)

    return documents


def ingest_directory_to_vector_store(
    directory: str = DEFAULT_DOCUMENT_DIRECTORY,
    collection_name: str = DEFAULT_COLLECTION_NAME,
) -> dict[str, int | str]:
    """Load documents from a directory and add them to the vector store."""
    from rag.vector_store import add_documents_to_vector_store

    documents = load_documents_from_directory(directory)
    add_summary = add_documents_to_vector_store(documents, collection_name=collection_name)

    return {
        "documents_loaded": len(documents),
        "chunks_added": int(add_summary["chunks_added"]),
        "collection_name": collection_name,
        "status": "success" if documents else "no_documents_found",
    }


def ingest_documents(path: str) -> dict[str, int | str]:
    """Compatibility wrapper for older ingestion calls."""
    return ingest_directory_to_vector_store(path)
