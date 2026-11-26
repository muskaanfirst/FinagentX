from evaluation.citation_check import (
    check_citations_are_valid,
    extract_citation_ids,
    format_evidence_for_prompt,
)


def test_format_evidence_for_prompt() -> None:
    evidence = [
        {
            "filename": "sample.txt",
            "source": "data/raw/documents/sample.txt",
            "text": "Market risk remains elevated.",
        }
    ]

    formatted = format_evidence_for_prompt(evidence)

    assert "[1] filename: sample.txt" in formatted
    assert "Source: data/raw/documents/sample.txt" in formatted
    assert "Text: Market risk remains elevated." in formatted


def test_extract_citation_ids() -> None:
    assert extract_citation_ids("See [2], [1], and [2].") == [1, 2]


def test_check_citations_are_valid() -> None:
    evidence = [{"text": "one"}, {"text": "two"}, {"text": "three"}]

    result = check_citations_are_valid("Supported by [1] and [3].", evidence)

    assert result["valid"] is True
    assert result["used_citations"] == [1, 3]
    assert result["invalid_citations"] == []
    assert result["available_citations"] == [1, 2, 3]
    assert result["citation_coverage"] == 0.6667


def test_check_citations_flags_invalid_ids() -> None:
    result = check_citations_are_valid("Unsupported [4].", [{"text": "one"}])

    assert result["valid"] is False
    assert result["invalid_citations"] == [4]
