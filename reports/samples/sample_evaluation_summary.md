# Sample Evaluation Summary

Sample output only. This is not financial advice.

## Evaluation Goal

Compare normal RAG retrieval against the full agentic workflow for financial research queries.

## Sample Case

- Ticker: `AAPL`
- Query: `market risk`
- LLM enabled: `false`

## Normal RAG Baseline

| Metric | Sample Value |
| --- | --- |
| Evidence count | 1 |
| Keyword coverage | 0.67 |
| Latency seconds | 0.03 |
| Errors | 0 |

## Agentic Workflow

| Metric | Sample Value |
| --- | --- |
| Evidence count | 1 |
| Keyword coverage | 1.00 |
| Citation valid | true |
| Hallucination score | 100 |
| Confidence level | High |
| Final report available | true |
| Latency seconds | 2.40 |
| Errors | 0 |

## Interpretation

Normal RAG is faster and useful for direct evidence lookup. The agentic workflow is slower because it also performs market analysis, forecasting, verification, and report generation. In exchange, it produces a more complete research artifact with citations, risk metrics, forecast output, and quality checks.

## Disclaimer

This project is for educational and research purposes only and does not provide financial advice.
