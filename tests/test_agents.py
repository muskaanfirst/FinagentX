from agents.planner_agent import planner_agent
from agents.report_agent import report_agent
from agents.verifier_agent import verifier_agent


def test_planner_agent_adds_default_plan() -> None:
    state = planner_agent({"ticker": "aapl", "query": "market risk"})

    assert state["ticker"] == "AAPL"
    assert state["query"] == "market risk"
    assert state["plan"] == [
        "market_analysis",
        "risk_forecast",
        "evidence_retrieval",
        "verification",
        "summary",
    ]


def test_verifier_agent_sets_high_confidence_when_all_outputs_exist() -> None:
    state = verifier_agent(
        {
            "market_analysis": {"risk_score": 40},
            "forecast_analysis": {"predicted_risk_score": 42},
            "retrieved_evidence": [{"text": "market risk"}],
        }
    )

    verification = state["verification_result"]
    assert verification["evidence_available"] is True
    assert verification["market_data_available"] is True
    assert verification["forecast_available"] is True
    assert verification["confidence_level"] == "High"
    assert verification["warnings"] == []


def test_verifier_agent_sets_medium_confidence_without_evidence() -> None:
    state = verifier_agent(
        {
            "market_analysis": {"risk_score": 40},
            "forecast_analysis": {"predicted_risk_score": 42},
            "retrieved_evidence": [],
        }
    )

    verification = state["verification_result"]
    assert verification["confidence_level"] == "Medium"
    assert "No retrieved document evidence is available." in verification["warnings"]


def test_report_agent_creates_structured_summary() -> None:
    state = report_agent(
        {
            "ticker": "AAPL",
            "market_analysis": {"latest_close": 123.45, "risk_score": 40.0},
            "forecast_analysis": {
                "predicted_risk_score": 45.0,
                "predicted_risk_level": "Medium",
            },
            "retrieved_evidence": [{"text": "evidence"}],
            "verification_result": {
                "confidence_level": "High",
                "warnings": [],
            },
        }
    )

    summary = state["final_summary"]
    assert summary["ticker"] == "AAPL"
    assert summary["latest_close"] == 123.45
    assert summary["current_risk_score"] == 40.0
    assert summary["predicted_risk_score"] == 45.0
    assert summary["predicted_risk_level"] == "Medium"
    assert summary["evidence_count"] == 1
    assert summary["confidence_level"] == "High"
