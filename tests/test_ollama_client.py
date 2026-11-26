import requests

from app.config import get_settings
from llm.ollama_client import generate_ollama_response


class _FakeResponse:
    def __init__(self, status_code: int, data: dict | None = None, text: str = "") -> None:
        self.status_code = status_code
        self._data = data or {}
        self.text = text

    def json(self) -> dict:
        return self._data

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(response=self)


def test_ollama_client_builds_correct_payload(monkeypatch) -> None:
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.1:8b")
    get_settings.cache_clear()
    captured = {}

    def fake_post(url: str, json: dict, timeout: int):
        captured["url"] = url
        captured["json"] = json
        captured["timeout"] = timeout
        return _FakeResponse(200, {"response": "Local report text"})

    monkeypatch.setattr("llm.ollama_client.requests.post", fake_post)

    result = generate_ollama_response("test prompt")

    assert result == "Local report text"
    assert captured["url"] == "http://localhost:11434/api/generate"
    assert captured["json"] == {
        "model": "llama3.1:8b",
        "prompt": "test prompt",
        "stream": False,
    }

    get_settings.cache_clear()


def test_ollama_client_connection_failure_is_friendly(monkeypatch) -> None:
    get_settings.cache_clear()

    def fake_post(url: str, json: dict, timeout: int):
        raise requests.exceptions.ConnectionError("connection refused")

    monkeypatch.setattr("llm.ollama_client.requests.post", fake_post)

    try:
        generate_ollama_response("test prompt")
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected Ollama connection failure.")

    assert message == "Ollama is not running or not reachable."


def test_ollama_client_missing_model_message(monkeypatch) -> None:
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.1:8b")
    get_settings.cache_clear()

    def fake_post(url: str, json: dict, timeout: int):
        return _FakeResponse(404, {"error": "model not found"})

    monkeypatch.setattr("llm.ollama_client.requests.post", fake_post)

    try:
        generate_ollama_response("test prompt")
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("Expected missing Ollama model error.")

    assert message == "Ollama model not found. Run: ollama pull llama3.1:8b"

    get_settings.cache_clear()
