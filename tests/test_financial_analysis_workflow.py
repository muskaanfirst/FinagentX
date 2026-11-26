from app.config import get_settings
from workflows.financial_analysis_graph import run_financial_analysis_workflow


def test_run_financial_analysis_workflow_with_mocked_agents(monkeypatch) -> None:
    monkeypatch.setenv("ENABLE_LLM_REPORTS", "false")
    get_settings.cache_clear()

    def fake_market_agent(state: dict) -> dict:
        state["market_analysis"] = {
            "ticker": state["ticker"],
            "latest_close": 100.0,
            "risk_score": 40.0,
        }
        return state

    def fake_forecasting_agent(state: dict) -> dict:
        state["forecast_analysis"] = {
            "ticker": state["ticker"],
            "predicted_risk_score": 50.0,
            "predicted_risk_level": "Medium",
        }
        return state

    def fake_retrieval_agent(state: dict) -> dict:
        state["retrieved_evidence"] = [{"filename": "note.txt", "text": "market risk"}]
        return state

    monkeypatch.setattr(
        "workflows.financial_analysis_graph.market_analysis_agent",
        fake_market_agent,
    )
    monkeypatch.setattr(
        "workflows.financial_analysis_graph.forecasting_agent",
        fake_forecasting_agent,
    )
    monkeypatch.setattr(
        "workflows.financial_analysis_graph.retrieval_agent",
        fake_retrieval_agent,
    )

    result = run_financial_analysis_workflow("aapl", "market risk")

    assert result["ticker"] == "AAPL"
    assert result["query"] == "market risk"
    assert result["market_analysis"]["latest_close"] == 100.0
    assert result["forecast_analysis"]["predicted_risk_level"] == "Medium"
    assert result["verification_result"]["confidence_level"] == "High"
    assert result["final_summary"]["evidence_count"] == 1
    assert result["final_report_text"]
    assert result["report_type"] == "rule_based"
    assert "citation_check" in result
    assert "hallucination_check" in result
    assert result["errors"] == []

    get_settings.cache_clear()
