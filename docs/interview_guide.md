# FinAgentX Interview Guide

## 1. What problem does FinAgentX solve?

FinAgentX turns a ticker and research question into a structured risk-research workflow. It combines historical market analysis, near-term risk forecasting, local document evidence, verification, and an analyst-style report in one application. It is intended for educational research, not investment recommendations.

## 2. Why did you build it?

I wanted to build a portfolio project that connects applied machine learning with modern AI application engineering. A financial research workflow is a useful test case because it requires numeric analysis, evidence retrieval, uncertainty, fallbacks, and evaluation rather than text generation alone.

## 3. What makes it agentic?

The workflow has specialized steps with a shared typed state: planning, market analysis, forecasting, retrieval, verification, and reporting. LangGraph executes those nodes in a defined sequence, and each node contributes a structured result that later nodes use. The current graph is deterministic rather than an autonomous open-ended planner, which keeps the MVP understandable and testable.

## 4. Why LangGraph?

LangGraph makes workflow state and execution order explicit. It is easier to inspect, test, and extend than placing all logic inside one large prompt or endpoint. It also provides a clean path to conditional routing, retries, or human review in a future production version.

## 5. Why RAG?

Market statistics do not explain every company or sector risk. RAG lets FinAgentX retrieve context from local text, Markdown, and PDF documents and pass only relevant chunks into the report step. ChromaDB keeps this evidence store local and reproducible.

## 6. Why forecast risk instead of an exact stock price?

Exact price prediction is noisy and easy to present with false precision. Risk measures such as volatility and drawdown are better aligned with portfolio monitoring. FinAgentX predicts near-term volatility, then converts it into an interpretable risk score and level while exposing model error metrics.

## 7. How does the verifier work?

The verifier checks whether document evidence, market analysis, and forecast analysis are present. It assigns High confidence when all three are available, Medium when the two numeric analyses are available without document evidence, and Low when core analysis is missing. It also returns explicit warnings. This is a workflow completeness check, not an independent fact-checking model.

## 8. How do citation checks work?

Retrieved evidence chunks are numbered `[1]`, `[2]`, and so on. The citation checker extracts numeric citation IDs from the final report, verifies that each ID maps to an available chunk, reports invalid IDs, and calculates coverage. It validates references, but it does not perform semantic entailment for every sentence.

## 9. How do hallucination checks work?

The project uses deterministic heuristics. It checks for missing citations when evidence exists, prohibited certainty language, missing uncertainty language, the financial-advice disclaimer, key risk-score references, and the predicted risk level. Issues and warnings reduce a score from 100. This makes common failures visible, but it is not a guarantee of factual correctness.

## 10. How does evaluation work?

FinAgentX runs small predefined ticker/query cases and compares plain ChromaDB retrieval with the full agentic workflow. It records evidence count, expected-keyword coverage, latency, errors, citation validity, hallucination score, confidence, forecast availability, and final report availability. Results can be viewed in Streamlit and saved as JSON and CSV.

## 11. Why FastAPI and Streamlit?

FastAPI provides typed request and response models, automatic API documentation, and clean service boundaries. Streamlit makes the entire workflow easy to demonstrate without building a separate JavaScript frontend. Together they keep the project beginner-readable while still showing backend and UI integration.

## 12. Why Docker?

Docker gives the backend and dashboard a repeatable Python 3.11 runtime. Docker Compose connects both services and sets the dashboard's internal backend URL. The multi-stage Dockerfile also lets both images reuse the same dependency layer.

## 13. What are the current limitations?

The model is educational and trains from historical market data at request time. `yfinance` and cloud LLM availability can vary. RAG quality depends on local documents, embeddings are intentionally lightweight, and citation/hallucination checks are heuristic. There is no authentication, production observability, durable job queue, or investment-grade backtesting.

## 14. How would you improve it in production?

I would add first-party regulatory and financial-statement data, stronger embeddings and reranking, time-aware data lineage, cached or versioned model artifacts, walk-forward validation, async background jobs, authentication, rate limiting, tracing, prompt and model versioning, and a larger human-reviewed evaluation set. I would also put high-impact reports behind human approval.

## 15. What did you learn?

I learned that reliable AI applications are systems problems. Model generation is only one component; data quality, structured state, deterministic analytics, graceful provider fallback, evidence tracking, evaluation, API design, tests, and deployment all matter. I also learned to state limitations precisely instead of treating heuristic checks as guarantees.
