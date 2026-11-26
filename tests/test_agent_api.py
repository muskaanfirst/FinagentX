from fastapi.testclient import TestClient

from app.main import app


def test_agent_analyze_endpoint_with_mocked_workflow(monkeypatch) -> None:
    def fake_workflow(ticker: str, query: str = "", use_llm: bool = False) -> dict:
        return {
            "ticker": ticker,
            "query": query,
            "market_analysis": {"latest_close": 100.0, "risk_score": 40.0},
            "forecast_analysis": {
                "predicted_risk_score": 50.0,
                "predicted_risk_level": "Medium",
            },
            "retrieved_evidence": [{"filename": "note.txt", "text": "market risk"}],
            "verification_result": {"confidence_level": "High", "warnings": []},
            "final_summary": {
                "ticker": ticker,
                "latest_close": 100.0,
                "current_risk_score": 40.0,
                "predicted_risk_score": 50.0,
                "predicted_risk_level": "Medium",
                "evidence_count": 1,
                "confidence_level": "High",
                "warnings": [],
            },
            "final_report_text": "Report with evidence [1]. This is not financial advice.",
            "report_type": "rule_based",
            "llm_provider": "openai",
            "citation_check": {"valid": True},
            "hallucination_check": {"passed": True},
            "errors": [],
        }

    monkeypatch.setattr("app.main.run_financial_analysis_workflow", fake_workflow)
    client = TestClient(app)

    response = client.get("/agent/analyze/AAPL", params={"query": "market risk"})

    assert response.status_code == 200
    data = response.json()
    assert data["ticker"] == "AAPL"
    assert data["query"] == "market risk"
    assert data["final_summary"]["confidence_level"] == "High"
    assert data["llm_provider"] == "openai"
    assert data["citation_check"]["valid"] is True
    assert data["hallucination_check"]["passed"] is True


def test_debug_llm_config_does_not_expose_keys(monkeypatch) -> None:
    from app.config import get_settings

    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "true")
    monkeypatch.setenv("GEMINI_API_KEY", "secret-gemini-key")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    get_settings.cache_clear()

    client = TestClient(app)
    response = client.get("/debug/llm-config")

    assert response.status_code == 200
    data = response.json()
    assert data["llm_provider"] == "gemini"
    assert data["enable_llm_reports"] is True
    assert data["gemini_key_present"] is True
    assert data["openai_key_present"] is False
    assert "secret-gemini-key" not in response.text

    get_settings.cache_clear()


def test_debug_llm_config_shows_ollama_safely(monkeypatch) -> None:
    from app.config import get_settings

    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "true")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.1:8b")
    get_settings.cache_clear()

    client = TestClient(app)
    response = client.get("/debug/llm-config")

    assert response.status_code == 200
    data = response.json()
    assert data["llm_provider"] == "ollama"
    assert data["enable_llm_reports"] is True
    assert data["ollama_base_url_present"] is True
    assert data["ollama_model"] == "llama3.1:8b"
    assert "API_KEY" not in response.text

    get_settings.cache_clear()
