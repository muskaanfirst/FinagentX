from __future__ import annotations

from app.config import get_settings
from llm.gemini_client import generate_gemini_response
from llm.ollama_client import generate_ollama_response
from llm.openai_client import generate_openai_response


SUPPORTED_PROVIDERS = {"openai", "gemini", "ollama"}


def selected_provider() -> str:
    """Return the configured LLM provider name."""
    return get_settings().llm_provider.strip().lower() or "openai"


def selected_model() -> str:
    """Return the configured model for the selected provider."""
    settings = get_settings()
    provider = selected_provider()
    if provider == "gemini":
        return settings.gemini_model
    if provider == "openai":
        return settings.openai_model
    if provider == "ollama":
        return settings.ollama_model
    return ""


def generate_response(prompt: str) -> str:
    """Generate an LLM response using the configured provider."""
    provider = selected_provider()
    model = selected_model()

    if provider == "gemini":
        return generate_gemini_response(prompt, model=model)
    if provider == "openai":
        return generate_openai_response(prompt, model=model)
    if provider == "groq":
        raise ValueError("LLM_PROVIDER 'groq' is not supported yet.")
    if provider == "openrouter":
        raise ValueError("LLM_PROVIDER 'openrouter' is not supported yet.")
    if provider == "ollama":
        return generate_ollama_response(prompt, model=model)

    raise ValueError(
        f"Unsupported LLM_PROVIDER '{get_settings().llm_provider}'. "
        "Supported providers: openai, gemini, ollama."
    )
