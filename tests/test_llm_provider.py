from app.config import get_settings
from llm.provider import generate_response, selected_model, selected_provider


def test_gemini_provider_selected(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.0-flash")
    get_settings.cache_clear()

    assert selected_provider() == "gemini"
    assert selected_model() == "gemini-2.0-flash"

    get_settings.cache_clear()


def test_ollama_provider_selected(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.1:8b")
    get_settings.cache_clear()

    assert selected_provider() == "ollama"
    assert selected_model() == "llama3.1:8b"

    get_settings.cache_clear()


def test_ollama_provider_routes_to_ollama_client(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.1:8b")
    get_settings.cache_clear()

    def fake_generate_ollama_response(prompt: str, model: str | None = None) -> str:
        assert prompt == "hello"
        assert model == "llama3.1:8b"
        return "local response"

    monkeypatch.setattr("llm.provider.generate_ollama_response", fake_generate_ollama_response)

    assert generate_response("hello") == "local response"

    get_settings.cache_clear()


def test_missing_gemini_key_mentions_gemini_not_openai(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    get_settings.cache_clear()

    try:
        generate_response("hello")
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected missing Gemini key error.")

    assert "GEMINI_API_KEY is missing" in message
    assert "OPENAI_API_KEY" not in message

    get_settings.cache_clear()
