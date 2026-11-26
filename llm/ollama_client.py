from __future__ import annotations

import requests

from app.config import get_settings


def generate_ollama_response(prompt: str, model: str | None = None) -> str:
    """Generate a plain-text response using a local Ollama server."""
    settings = get_settings()
    base_url = settings.ollama_base_url.strip() or "http://localhost:11434"
    selected_model = (model or settings.ollama_model).strip()
    if not selected_model:
        raise ValueError("OLLAMA_MODEL is required for Ollama report generation.")

    try:
        response = requests.post(
            f"{base_url.rstrip('/')}/api/generate",
            json={"model": selected_model, "prompt": prompt, "stream": False},
            timeout=120,
        )
    except requests.exceptions.ConnectionError as exc:
        raise ValueError("Ollama is not running or not reachable.") from exc
    except requests.exceptions.Timeout as exc:
        raise ValueError("Ollama request timed out.") from exc
    except requests.exceptions.RequestException as exc:
        raise ValueError(f"Ollama request failed: {exc}") from exc

    if response.status_code == 404:
        raise ValueError(f"Ollama model not found. Run: ollama pull {selected_model}")

    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as exc:
        message = _extract_ollama_error(response)
        if "not found" in message.lower() or "pull" in message.lower():
            raise ValueError(f"Ollama model not found. Run: ollama pull {selected_model}") from exc
        raise ValueError(f"Ollama request failed: {message}") from exc

    data = response.json()
    text = str(data.get("response", "")).strip()
    if not text:
        raise ValueError("Ollama returned an empty response.")

    return text


def _extract_ollama_error(response: requests.Response) -> str:
    try:
        data = response.json()
    except ValueError:
        return response.text or f"HTTP {response.status_code}"

    return str(data.get("error", data))
