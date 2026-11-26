from __future__ import annotations


def verifier_agent(state: dict) -> dict:
    """Verify whether the workflow has enough evidence and analysis outputs."""
    evidence_available = bool(state.get("retrieved_evidence"))
    market_data_available = bool(state.get("market_analysis"))
    forecast_available = bool(state.get("forecast_analysis"))

    warnings: list[str] = []
    if not evidence_available:
        warnings.append("No retrieved document evidence is available.")
    if not market_data_available:
        warnings.append("Market analysis is missing.")
    if not forecast_available:
        warnings.append("Forecast analysis is missing.")

    if evidence_available and market_data_available and forecast_available:
        confidence_level = "High"
    elif market_data_available and forecast_available:
        confidence_level = "Medium"
    else:
        confidence_level = "Low"

    state["verification_result"] = {
        "evidence_available": evidence_available,
        "market_data_available": market_data_available,
        "forecast_available": forecast_available,
        "warnings": warnings,
        "confidence_level": confidence_level,
    }
    return state


def verify_claims(claims: list[str], evidence: list[str]) -> dict[str, object]:
    """Compatibility helper for older verification calls."""
    state = verifier_agent(
        {
            "retrieved_evidence": evidence,
            "market_analysis": {"claims": claims} if claims else {},
            "forecast_analysis": {},
        }
    )
    return state["verification_result"]
