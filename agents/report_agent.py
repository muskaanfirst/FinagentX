from __future__ import annotations

from app.config import get_settings
from evaluation.citation_check import (
    check_citations_are_valid,
    format_evidence_for_prompt,
)
from evaluation.hallucination_score import basic_hallucination_check
from llm.provider import generate_response, selected_provider


def report_agent(state: dict) -> dict:
    """Create a structured rule-based summary and report text."""
    market = state.get("market_analysis") or {}
    forecast = state.get("forecast_analysis") or {}
    evidence = state.get("retrieved_evidence") or []
    verification = state.get("verification_result") or {}
    ticker = state.get("ticker", "")
    query = state.get("query", "")

    state["final_summary"] = {
        "ticker": ticker,
        "query": query,
        "latest_close": market.get("latest_close"),
        "annualized_volatility": market.get("annualized_volatility"),
        "max_drawdown": market.get("max_drawdown"),
        "current_risk_score": market.get("risk_score"),
        "predicted_volatility": forecast.get("predicted_volatility"),
        "predicted_risk_score": forecast.get("predicted_risk_score"),
        "predicted_risk_level": forecast.get("predicted_risk_level"),
        "evidence_count": len(evidence),
        "confidence_level": verification.get("confidence_level", "Low"),
        "warnings": verification.get("warnings", []),
    }
    state["final_report_text"] = _build_rule_based_report_text(state)
    return state


def llm_report_agent(state: dict) -> dict:
    """Generate an optional LLM report, falling back to rule-based output."""
    settings = get_settings()
    provider = selected_provider()
    state["llm_provider"] = provider
    requested_llm = state.get("use_llm")
    if requested_llm is None:
        use_llm = settings.enable_llm_reports
    else:
        use_llm = settings.enable_llm_reports and bool(requested_llm)

    if not use_llm:
        return _finalize_rule_based_report(state)

    try:
        prompt = _build_llm_prompt(state)
        report_text = generate_response(prompt)
        state = report_agent(state)
        state["final_report_text"] = report_text
        state["report_type"] = "llm_generated"
        state["llm_provider"] = provider
        _attach_quality_checks(state)
        return state
    except Exception as exc:
        state.setdefault("errors", []).append(
            f"LLM report generation failed using provider {provider}. "
            f"Used rule-based fallback: {_safe_error(exc)}"
        )
        return _finalize_rule_based_report(state)


def generate_report(analysis: dict[str, object]) -> dict[str, object]:
    """Compatibility helper for older report calls."""
    state = report_agent({"market_analysis": analysis, "retrieved_evidence": []})
    return state["final_summary"]


def _finalize_rule_based_report(state: dict) -> dict:
    state = report_agent(state)
    state["report_type"] = "rule_based"
    state["llm_provider"] = selected_provider()
    _attach_quality_checks(state)
    return state


def _safe_error(exc: Exception) -> str:
    message = str(exc)
    settings = get_settings()
    for secret in (settings.openai_api_key, settings.gemini_api_key):
        if secret:
            message = message.replace(secret, "[redacted]")
    return message


def _attach_quality_checks(state: dict) -> None:
    report_text = state.get("final_report_text", "")
    evidence = state.get("retrieved_evidence", [])
    market = state.get("market_analysis", {})
    forecast = state.get("forecast_analysis", {})

    state["citation_check"] = check_citations_are_valid(report_text, evidence)
    state["hallucination_check"] = basic_hallucination_check(
        report_text,
        evidence,
        market,
        forecast,
    )


def _build_rule_based_report_text(state: dict) -> str:
    market = state.get("market_analysis") or {}
    forecast = state.get("forecast_analysis") or {}
    evidence = state.get("retrieved_evidence") or []
    verification = state.get("verification_result") or {}
    ticker = state.get("ticker", "")
    query = state.get("query", "")

    evidence_lines = []
    if evidence:
        for index, item in enumerate(evidence, start=1):
            evidence_lines.append(
                f"- {item.get('filename', 'evidence')}: {item.get('text', '')[:240]} [{index}]"
            )
    else:
        evidence_lines.append("- Evidence is limited because no document chunks were retrieved.")

    warnings = verification.get("warnings", [])
    warning_text = "\n".join(f"- {warning}" for warning in warnings) if warnings else "- No workflow warnings."

    return f"""# FinAgentX Analyst Report: {ticker}

## Executive Summary
This report analyzes {ticker} for the query: "{query or "market risk"}". The latest close is {market.get("latest_close", "N/A")}, current risk score is {market.get("risk_score", "N/A")}, and predicted risk score is {forecast.get("predicted_risk_score", "N/A")}. The predicted risk level is {forecast.get("predicted_risk_level", "Unknown")}. This assessment may change as market conditions and available evidence change.

## Market Risk Snapshot
For {ticker}, annualized volatility is {market.get("annualized_volatility", "N/A")}, max drawdown is {market.get("max_drawdown", "N/A")}, and the current risk score is {market.get("risk_score", "N/A")}.

## Forecasted Risk Outlook
The model predicts {forecast.get("predicted_volatility", "N/A")} volatility over the next 5 trading days, with a {forecast.get("predicted_risk_level", "Unknown")} risk level and a predicted risk score of {forecast.get("predicted_risk_score", "N/A")}.

## Evidence-Based Observations
Evidence count: {len(evidence)}.
{chr(10).join(evidence_lines)}

## Key Warnings
{warning_text}

## Confidence Level
Confidence level: {verification.get("confidence_level", "Low")}.

## Not Financial Advice Disclaimer
This is not financial advice.
"""


def _build_llm_prompt(state: dict) -> str:
    evidence_text = format_evidence_for_prompt(state.get("retrieved_evidence", []))
    return f"""You are FinAgentX, a financial research and risk forecasting copilot.

Generate a structured analyst-style report using only the provided data.

Strict rules:
- Use only the provided evidence and numeric analysis.
- Every evidence-based claim must cite sources using [1], [2], etc.
- Do not invent news, company facts, financial statements, or events.
- If evidence is missing, clearly say evidence is limited.
- Do not provide buy/sell/hold recommendations.
- Do not promise profit or certainty.
- Include uncertainty and warnings.
- Include the exact sentence: "This is not financial advice."

Required sections:
1. Executive Summary
2. Market Risk Snapshot
3. Forecasted Risk Outlook
4. Evidence-Based Observations
5. Key Warnings
6. Confidence Level
7. Not Financial Advice Disclaimer

Ticker: {state.get("ticker", "")}
User query: {state.get("query", "")}

Market analysis:
{state.get("market_analysis", {})}

Forecast analysis:
{state.get("forecast_analysis", {})}

Verification result:
{state.get("verification_result", {})}

Evidence:
{evidence_text}
"""
