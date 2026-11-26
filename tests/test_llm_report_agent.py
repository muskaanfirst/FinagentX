from agents.report_agent import llm_report_agent
from app.config import get_settings


def _sample_state() -> dict:
    return {
        "ticker": "AAPL",
        "query": "market risk",
        "market_analysis": {"latest_close": 100.0, "risk_score": 40.0},
        "forecast_analysis": {
            "predicted_volatility": 0.25,
            "predicted_risk_score": 38.35,
            "predicted_risk_level": "Medium",
        },
        "retrieved_evidence": [
            {
                "filename": "note.txt",
                "source": "data/raw/documents/note.txt",
                "text": "Market risk remains elevated.",
                "chunk_id": 0,
                "score": 0.1,
            }
        ],
        "verification_result": {"confidence_level": "High", "warnings": []},
        "errors": [],
        "use_llm": False,
    }


def test_llm_report_agent_falls_back_when_disabled(monkeypatch) -> None:
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "false")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    get_settings.cache_clear()

    state = _sample_state()
    state["use_llm"] = True
    result = llm_report_agent(state)

    assert result["report_type"] == "rule_based"
    assert result["errors"] == []
    assert "This is not financial advice." in result["final_report_text"]
    assert result["citation_check"]["valid"] is True
    assert result["hallucination_check"]["passed"] is True

    get_settings.cache_clear()


def test_llm_report_agent_uses_mocked_llm_response(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "true")
    get_settings.cache_clear()

    def fake_generate_response(prompt: str) -> str:
        assert "Market analysis" in prompt
        return (
            "## Executive Summary\n"
            "Current risk score is 40.00 and predicted risk score is 38.35. "
            "Predicted risk level is Medium. Market risk may remain elevated [1].\n\n"
            "This is not financial advice."
        )

    monkeypatch.setattr("agents.report_agent.generate_response", fake_generate_response)
    state = _sample_state()
    state["use_llm"] = True

    result = llm_report_agent(state)

    assert result["report_type"] == "llm_generated"
    assert result["llm_provider"] == "openai"
    assert result["citation_check"]["valid"] is True
    assert result["hallucination_check"]["passed"] is True

    get_settings.cache_clear()


def test_llm_report_agent_uses_gemini_provider(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.0-flash")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "true")
    get_settings.cache_clear()

    def fake_generate_response(prompt: str) -> str:
        assert "Evidence:" in prompt
        return (
            "## Executive Summary\n"
            "Current risk score is 40.00 and predicted risk score is 38.35. "
            "Predicted risk level is Medium. Market risk may remain elevated [1].\n\n"
            "This is not financial advice."
        )

    monkeypatch.setattr("agents.report_agent.generate_response", fake_generate_response)
    state = _sample_state()
    state["use_llm"] = True

    result = llm_report_agent(state)

    assert result["report_type"] == "llm_generated"
    assert result["llm_provider"] == "gemini"
    assert result["citation_check"]["valid"] is True
    assert result["hallucination_check"]["passed"] is True

    get_settings.cache_clear()


def test_llm_report_agent_falls_back_when_gemini_key_missing(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "true")
    get_settings.cache_clear()

    state = _sample_state()
    state["use_llm"] = True

    result = llm_report_agent(state)

    assert result["report_type"] == "rule_based"
    assert "provider gemini" in result["errors"][0]
    assert "GEMINI_API_KEY is missing" in result["errors"][0]
    assert "This is not financial advice." in result["final_report_text"]

    get_settings.cache_clear()


def test_llm_report_agent_falls_back_when_provider_fails(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "true")
    get_settings.cache_clear()

    def fake_generate_response(prompt: str) -> str:
        raise ValueError("temporary provider failure")

    monkeypatch.setattr("agents.report_agent.generate_response", fake_generate_response)
    state = _sample_state()
    state["use_llm"] = True

    result = llm_report_agent(state)

    assert result["report_type"] == "rule_based"
    assert result["llm_provider"] == "gemini"
    assert "provider gemini" in result["errors"][0]
    assert "temporary provider failure" in result["errors"][0]

    get_settings.cache_clear()


def test_llm_report_agent_falls_back_when_ollama_fails(monkeypatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.1:8b")
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "true")
    get_settings.cache_clear()

    def fake_generate_response(prompt: str) -> str:
        raise ValueError("Ollama is not running or not reachable.")

    monkeypatch.setattr("agents.report_agent.generate_response", fake_generate_response)
    state = _sample_state()
    state["use_llm"] = True

    result = llm_report_agent(state)

    assert result["report_type"] == "rule_based"
    assert result["llm_provider"] == "ollama"
    assert "provider ollama" in result["errors"][0]
    assert "Used rule-based fallback" in result["errors"][0]

    get_settings.cache_clear()
