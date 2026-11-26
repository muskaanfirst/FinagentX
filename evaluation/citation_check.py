from __future__ import annotations

import re


def format_evidence_for_prompt(evidence: list[dict]) -> str:
    """Format retrieved evidence chunks for grounded prompts."""
    if not evidence:
        return "No retrieved evidence is available."

    formatted_chunks: list[str] = []
    for index, item in enumerate(evidence, start=1):
        formatted_chunks.append(
            "\n".join(
                [
                    f"[{index}] filename: {item.get('filename', 'unknown')}",
                    f"Source: {item.get('source', '')}",
                    f"Text: {item.get('text', '')}",
                ]
            )
        )

    return "\n\n".join(formatted_chunks)


def extract_citation_ids(text: str) -> list[int]:
    """Extract citation IDs such as [1] and [2] from text."""
    ids = {int(match) for match in re.findall(r"\[(\d+)\]", text)}
    return sorted(ids)


def check_citations_are_valid(report: str, evidence: list[dict]) -> dict:
    """Check whether report citations refer to available evidence chunks."""
    if not evidence:
        return {
            "valid": False,
            "used_citations": extract_citation_ids(report),
            "invalid_citations": extract_citation_ids(report),
            "available_citations": [],
            "citation_coverage": 0.0,
            "reason": "No evidence is available for citation validation.",
        }

    available = list(range(1, len(evidence) + 1))
    used = extract_citation_ids(report)
    invalid = [citation_id for citation_id in used if citation_id not in available]
    valid_used = [citation_id for citation_id in used if citation_id in available]
    coverage = len(set(valid_used)) / len(evidence)

    return {
        "valid": len(invalid) == 0,
        "used_citations": used,
        "invalid_citations": invalid,
        "available_citations": available,
        "citation_coverage": round(coverage, 4),
    }


def check_citations(report: str) -> dict[str, object]:
    """Compatibility helper for older citation checks."""
    return {"used_citations": extract_citation_ids(report)}
