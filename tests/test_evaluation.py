from evaluation.agent_eval import run_agentic_eval_case
from evaluation.rag_eval import calculate_keyword_coverage, run_normal_rag_baseline


def test_calculate_keyword_coverage() -> None:
    text = "Market risk is elevated while volatility remains high."

    coverage = calculate_keyword_coverage(text, ["risk", "volatility", "competition"])

    assert coverage == 0.6667


def test_calculate_keyword_coverage_handles_empty_keywords() -> None:
    assert calculate_keyword_coverage("risk volatility", []) == 0.0
    assert calculate_keyword_coverage("risk volatility", None) == 0.0


def test_run_normal_rag_baseline_with_mocked_vector_search(monkeypatch) -> None:
    def fake_search_vector_store(query: str, top_k: int = 5) -> list[dict]:
        assert query == "market risk"
        assert top_k == 2
        return [
            {
                "text": "Market risk and volatility are elevated.",
                "source": "note.txt",
                "filename": "note.txt",
                "chunk_id": 0,
                "score": 0.1,
            }
        ]

    monkeypatch.setattr("evaluation.rag_eval.search_vector_store", fake_search_vector_store)

    result = run_normal_rag_baseline(
        "market risk",
        top_k=2,
        expected_keywords=["risk", "volatility", "competition"],
    )

    assert result["evidence_count"] == 1
    assert result["keyword_coverage"] == 0.6667
    assert result["errors"] == []
    assert result["latency_seconds"] >= 0


def test_run_agentic_eval_case_with_mocked_workflow(monkeypatch) -> None:
    def fake_workflow(ticker: str, query: str, use_llm: bool = False) -> dict:
        assert ticker == "AAPL"
        assert query == "market risk"
        assert use_llm is False
        return {
            "retrieved_evidence": [
                {
                    "text": "Market risk and competition are important.",
                    "source": "note.txt",
                    "filename": "note.txt",
                    "chunk_id": 0,
                    "score": 0.1,
                }
            ],
            "verification_result": {"confidence_level": "High"},
            "forecast_analysis": {"predicted_risk_level": "Medium"},
            "citation_check": {"valid": True},
            "hallucination_check": {"score": 95},
            "final_report_text": "Risk and volatility may remain elevated [1].",
            "final_summary": {"evidence_count": 1},
            "report_type": "rule_based",
            "errors": [],
        }

    monkeypatch.setattr("evaluation.agent_eval.run_financial_analysis_workflow", fake_workflow)

    result = run_agentic_eval_case(
        ticker="AAPL",
        query="market risk",
        expected_keywords=["risk", "volatility", "competition"],
        use_llm=False,
    )

    assert result["evidence_count"] == 1
    assert result["confidence_level"] == "High"
    assert result["citation_valid"] is True
    assert result["hallucination_score"] == 95
    assert result["final_report_available"] is True
    assert result["keyword_coverage"] == 1.0
    assert result["errors"] == []
