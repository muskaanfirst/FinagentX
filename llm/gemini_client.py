from __future__ import annotations

from app.config import get_settings


def generate_gemini_response(prompt: str, model: str | None = None) -> str:
    """Generate a plain-text response using Gemini."""
    settings = get_settings()
    api_key = settings.gemini_api_key.strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    try:
        from google import genai
    except ImportError as exc:
        raise ValueError("google-genai is required for Gemini support.") from exc

    client = genai.Client(api_key=api_key)
    try:
        response = client.models.generate_content(
            model=model or settings.gemini_model,
            contents=prompt,
        )
    finally:
        close = getattr(client, "close", None)
        if callable(close):
            close()

    if getattr(response, "text", None):
        return response.text.strip()

    return str(response).strip()
