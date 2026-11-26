from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from agents.forecasting_agent import forecasting_agent
from agents.planner_agent import planner_agent
from agents.report_agent import llm_report_agent
from agents.research_agent import market_analysis_agent
from agents.retrieval_agent import retrieval_agent
from agents.verifier_agent import verifier_agent


class FinancialAnalysisState(TypedDict, total=False):
    ticker: str
    query: str
    plan: list[str]
    market_analysis: dict[str, Any]
    forecast_analysis: dict[str, Any]
    retrieved_evidence: list[dict[str, Any]]
    verification_result: dict[str, Any]
    final_summary: dict[str, Any]
    final_report_text: str
    report_type: str
    llm_provider: str
    citation_check: dict[str, Any]
    hallucination_check: dict[str, Any]
    errors: list[str]
    use_llm: bool | None


def build_financial_analysis_graph():
    """Build the FinAgentX LangGraph workflow."""
    workflow = StateGraph(FinancialAnalysisState)

    workflow.add_node("planner", planner_agent)
    workflow.add_node("market_analysis", market_analysis_agent)
    workflow.add_node("forecasting", forecasting_agent)
    workflow.add_node("retrieval", retrieval_agent)
    workflow.add_node("verifier", verifier_agent)
    workflow.add_node("llm_report", llm_report_agent)

    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "market_analysis")
    workflow.add_edge("market_analysis", "forecasting")
    workflow.add_edge("forecasting", "retrieval")
    workflow.add_edge("retrieval", "verifier")
    workflow.add_edge("verifier", "llm_report")
    workflow.add_edge("llm_report", END)

    return workflow.compile()


def run_financial_analysis_workflow(
    ticker: str,
    query: str = "",
    use_llm: bool | None = None,
) -> dict[str, Any]:
    """Run the local agentic financial analysis workflow."""
    initial_state: FinancialAnalysisState = {
        "ticker": ticker.strip().upper(),
        "query": query.strip(),
        "market_analysis": {},
        "forecast_analysis": {},
        "retrieved_evidence": [],
        "verification_result": {},
        "final_summary": {},
        "final_report_text": "",
        "report_type": "rule_based",
        "llm_provider": "",
        "citation_check": {},
        "hallucination_check": {},
        "errors": [],
        "use_llm": use_llm,
    }

    graph = build_financial_analysis_graph()
    result = graph.invoke(initial_state)

    return {
        "ticker": result.get("ticker", ""),
        "query": result.get("query", ""),
        "market_analysis": result.get("market_analysis", {}),
        "forecast_analysis": result.get("forecast_analysis", {}),
        "retrieved_evidence": result.get("retrieved_evidence", []),
        "verification_result": result.get("verification_result", {}),
        "final_summary": result.get("final_summary", {}),
        "final_report_text": result.get("final_report_text", ""),
        "report_type": result.get("report_type", "rule_based"),
        "llm_provider": result.get("llm_provider", ""),
        "citation_check": result.get("citation_check", {}),
        "hallucination_check": result.get("hallucination_check", {}),
        "errors": result.get("errors", []),
    }
