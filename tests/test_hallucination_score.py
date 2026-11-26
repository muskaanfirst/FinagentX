from evaluation.hallucination_score import basic_hallucination_check


def test_basic_hallucination_check_passes_grounded_report() -> None:
    report = (
        "Current risk score is 40.00 and predicted risk score is 38.35. "
        "Predicted risk level is Medium. Market risk may change [1]. "
        "This is not financial advice."
    )

    result = basic_hallucination_check(
        report,
        evidence=[{"text": "market risk"}],
        market_analysis={"risk_score": 40.0},
        forecast_analysis={"predicted_risk_score": 38.35, "predicted_risk_level": "Medium"},
    )

    assert result["passed"] is True
    assert result["score"] >= 80
    assert result["issues"] == []


def test_basic_hallucination_check_flags_unsafe_report() -> None:
    report = "This is a guaranteed sure profit with no citations."

    result = basic_hallucination_check(
        report,
        evidence=[{"text": "market risk"}],
        market_analysis={"risk_score": 40.0},
        forecast_analysis={"predicted_risk_score": 38.35, "predicted_risk_level": "Medium"},
    )

    assert result["passed"] is False
    assert result["score"] < 100
    assert result["issues"]
