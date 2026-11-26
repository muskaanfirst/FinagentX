from __future__ import annotations

from evaluation.citation_check import extract_citation_ids


RISKY_PHRASES = ["guaranteed", "certain", "risk-free", "sure profit"]
UNCERTAINTY_WORDS = ["may", "could", "uncertain", "uncertainty", "risk", "appears", "likely"]


def basic_hallucination_check(
    report: str,
    evidence: list[dict],
    market_analysis: dict,
    forecast_analysis: dict,
) -> dict:
    """Run simple rule-based hallucination and safety checks."""
    issues: list[str] = []
    warnings: list[str] = []
    report_lower = report.lower()

    if evidence and not extract_citation_ids(report):
        issues.append("Report does not include citations despite available evidence.")

    risky_found = [phrase for phrase in RISKY_PHRASES if phrase in report_lower]
    if risky_found:
        issues.append(f"Report contains prohibited certainty language: {', '.join(risky_found)}.")

    if not any(word in report_lower for word in UNCERTAINTY_WORDS):
        warnings.append("Report does not include clear uncertainty wording.")

    if "not financial advice" not in report_lower:
        issues.append('Report must include "not financial advice".')

    _check_numeric_reference(
        report,
        market_analysis.get("risk_score"),
        "current risk score",
        warnings,
    )
    _check_numeric_reference(
        report,
        forecast_analysis.get("predicted_risk_score"),
        "predicted risk score",
        warnings,
    )

    predicted_level = forecast_analysis.get("predicted_risk_level")
    if predicted_level and str(predicted_level).lower() not in report_lower:
        warnings.append("Report does not reference the predicted risk level.")

    score = 100
    score -= 25 * len(issues)
    score -= 10 * len(warnings)
    score = max(score, 0)

    return {
        "passed": not issues,
        "score": score,
        "issues": issues,
        "warnings": warnings,
    }


def score_hallucination_risk(report: str) -> dict[str, object]:
    """Compatibility helper for older hallucination scoring calls."""
    return {"report_length": len(report), "status": "use_basic_hallucination_check"}


def _check_numeric_reference(
    report: str,
    value: float | int | None,
    label: str,
    warnings: list[str],
) -> None:
    if value is None:
        return

    value_text = f"{float(value):.2f}"
    compact_value_text = value_text.rstrip("0").rstrip(".")
    if value_text not in report and compact_value_text not in report:
        warnings.append(f"Report does not reference {label} ({value_text}).")
