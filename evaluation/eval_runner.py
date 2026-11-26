from __future__ import annotations

import csv
import json
from pathlib import Path

from evaluation.agent_eval import compare_normal_rag_vs_agentic


DEFAULT_EVAL_PATH = "data/eval/eval_queries.json"
REPORTS_DIR = Path("reports")
JSON_REPORT_PATH = REPORTS_DIR / "evaluation_results.json"
CSV_REPORT_PATH = REPORTS_DIR / "evaluation_results.csv"


def load_eval_queries(path: str = DEFAULT_EVAL_PATH) -> list[dict]:
    """Load evaluation cases from a small JSON file."""
    eval_path = Path(path)
    with eval_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Evaluation query file must contain a list of cases.")

    return data


def run_evaluation_suite(use_llm: bool = False) -> dict:
    """Run every evaluation case and save JSON plus CSV summaries."""
    eval_cases = load_eval_queries()
    results = [
        compare_normal_rag_vs_agentic(
            ticker=case["ticker"],
            query=case["query"],
            expected_keywords=case.get("expected_keywords", []),
            use_llm=use_llm,
        )
        for case in eval_cases
    ]

    summary = {
        "total_cases": len(results),
        "results": results,
        "average_normal_rag_latency": _average(
            result["normal_rag"].get("latency_seconds", 0) for result in results
        ),
        "average_agentic_latency": _average(
            result["agentic_workflow"].get("latency_seconds", 0) for result in results
        ),
        "average_normal_keyword_coverage": _average(
            result["normal_rag"].get("keyword_coverage", 0) for result in results
        ),
        "average_agentic_keyword_coverage": _average(
            result["agentic_workflow"].get("keyword_coverage", 0) for result in results
        ),
        "average_hallucination_score": _average(
            result["agentic_workflow"].get("hallucination_score", 0) for result in results
        ),
        "agentic_success_rate": _success_rate(results),
    }

    _save_json(summary)
    _save_csv(results)
    return summary


def _average(values) -> float:
    numbers = [float(value) for value in values]
    if not numbers:
        return 0.0
    return round(sum(numbers) / len(numbers), 4)


def _success_rate(results: list[dict]) -> float:
    if not results:
        return 0.0

    successful = 0
    for result in results:
        agentic = result.get("agentic_workflow", {})
        if agentic.get("final_report_available") and not agentic.get("errors"):
            successful += 1

    return round(successful / len(results), 4)


def _save_json(summary: dict) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with JSON_REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)


def _save_csv(results: list[dict]) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with CSV_REPORT_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "ticker",
                "query",
                "normal_evidence_count",
                "agentic_evidence_count",
                "normal_keyword_coverage",
                "agentic_keyword_coverage",
                "normal_latency_seconds",
                "agentic_latency_seconds",
                "confidence_level",
                "citation_valid",
                "hallucination_score",
                "final_report_available",
                "agentic_error_count",
            ],
        )
        writer.writeheader()
        for result in results:
            normal = result["normal_rag"]
            agentic = result["agentic_workflow"]
            writer.writerow(
                {
                    "ticker": result["ticker"],
                    "query": result["query"],
                    "normal_evidence_count": normal.get("evidence_count", 0),
                    "agentic_evidence_count": agentic.get("evidence_count", 0),
                    "normal_keyword_coverage": normal.get("keyword_coverage", 0),
                    "agentic_keyword_coverage": agentic.get("keyword_coverage", 0),
                    "normal_latency_seconds": normal.get("latency_seconds", 0),
                    "agentic_latency_seconds": agentic.get("latency_seconds", 0),
                    "confidence_level": agentic.get("confidence_level", "Low"),
                    "citation_valid": agentic.get("citation_valid", False),
                    "hallucination_score": agentic.get("hallucination_score", 0),
                    "final_report_available": agentic.get("final_report_available", False),
                    "agentic_error_count": len(agentic.get("errors", [])),
                }
            )
