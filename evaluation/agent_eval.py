from __future__ import annotations

import time

from evaluation.rag_eval import calculate_keyword_coverage, run_normal_rag_baseline
from workflows.financial_analysis_graph import run_financial_analysis_workflow


def run_agentic_eval_case(
    ticker: str,
    query: str,
    expected_keywords: list[str] | None = None,
    use_llm: bool = False,
) -> dict:
    """Evaluate one ticker/query through the full agentic workflow."""
    started_at = time.perf_counter()
    errors: list[str] = []
    result: dict = {}

    try:
        result = run_financial_analysis_workflow(ticker, query=query, use_llm=use_llm)
        errors.extend(result.get("errors", []))
    except Exception as exc:
        errors.append(str(exc))

    latency_seconds = round(time.perf_counter() - started_at, 4)
    evidence = result.get("retrieved_evidence", [])
    final_report_text = result.get("final_report_text", "")
    citation_check = result.get("citation_check", {})
    hallucination_check = result.get("hallucination_check", {})
    verification_result = result.get("verification_result", {})
    forecast_analysis = result.get("forecast_analysis", {})
    evidence_text = " ".join(item.get("text", "") for item in evidence)

    return {
        "ticker": ticker.strip().upper(),
        "query": query,
        "evidence_count": len(evidence),
        "confidence_level": verification_result.get("confidence_level", "Low"),
        "citation_valid": citation_check.get("valid", False),
        "hallucination_score": hallucination_check.get("score", 0),
        "final_report_available": bool(final_report_text.strip()),
        "keyword_coverage": calculate_keyword_coverage(
            f"{final_report_text} {evidence_text}",
            expected_keywords,
        ),
        "latency_seconds": latency_seconds,
        "errors": errors,
        "report_type": result.get("report_type", ""),
        "has_verification": bool(verification_result),
        "has_forecast": bool(forecast_analysis),
        "retrieved_evidence": evidence,
        "final_summary": result.get("final_summary", {}),
    }


def compare_normal_rag_vs_agentic(
    ticker: str,
    query: str,
    expected_keywords: list[str] | None = None,
    use_llm: bool = False,
) -> dict:
    """Compare plain retrieval with the agentic workflow for one case."""
    normal_rag = run_normal_rag_baseline(query, expected_keywords=expected_keywords)
    agentic_workflow = run_agentic_eval_case(
        ticker=ticker,
        query=query,
        expected_keywords=expected_keywords,
        use_llm=use_llm,
    )

    return {
        "ticker": ticker.strip().upper(),
        "query": query,
        "normal_rag": normal_rag,
        "agentic_workflow": agentic_workflow,
        "comparison": {
            "better_evidence_count": _pick_better(
                normal_rag.get("evidence_count", 0),
                agentic_workflow.get("evidence_count", 0),
            ),
            "better_keyword_coverage": _pick_better(
                normal_rag.get("keyword_coverage", 0),
                agentic_workflow.get("keyword_coverage", 0),
            ),
            "agentic_has_verification": agentic_workflow.get("has_verification", False),
            "agentic_has_forecast": agentic_workflow.get("has_forecast", False),
        },
    }


def _pick_better(normal_value: float | int, agentic_value: float | int) -> str:
    if agentic_value > normal_value:
        return "agentic_workflow"
    if normal_value > agentic_value:
        return "normal_rag"
    return "tie"
