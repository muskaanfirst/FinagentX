from __future__ import annotations

from openai import OpenAI

from app.config import get_settings


def generate_openai_response(prompt: str, model: str | None = None) -> str:
    """Generate a plain-text response using OpenAI."""
    settings = get_settings()
    api_key = settings.openai_api_key.strip()
    if not api_key:
        raise ValueError("OPENAI_API_KEY is required for LLM report generation.")

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=model or settings.openai_model,
        input=prompt,
    )

    if getattr(response, "output_text", None):
        return response.output_text.strip()

    return str(response).strip()
