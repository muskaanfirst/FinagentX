# FinAgentX Architecture

## System Overview

FinAgentX is a local financial research and risk forecasting copilot. It combines a FastAPI backend, Streamlit dashboard, yfinance market data, scikit-learn forecasting, ChromaDB retrieval, LangGraph orchestration, and optional LLM report generation.

The system is intentionally modular:

- API routes live in `app/`.
- Market data access lives in `data_sources/`.
- Forecasting logic lives in `forecasting/`.
- RAG ingestion and retrieval live in `rag/`.
- Specialized agents live in `agents/`.
- Workflow orchestration lives in `workflows/`.
- Evaluation logic lives in `evaluation/`.

## Agent Roles

- Planner Agent: prepares the analysis plan for a ticker and user query.
- Market Analysis Agent: fetches historical price data and computes risk metrics.
- Forecasting Agent: runs the ML risk forecasting model.
- Retrieval Agent: searches local evidence from ChromaDB.
- Verifier Agent: checks whether market data, forecasts, and evidence are available.
- Report Agent: generates a rule-based or optional LLM analyst-style report.

## Data Flow

1. The user enters a ticker or query in the Streamlit dashboard.
2. Streamlit calls FastAPI endpoints.
3. FastAPI invokes market analysis, forecasting, RAG search, or the full LangGraph workflow.
4. The LangGraph workflow coordinates the specialized agents.
5. The report agent returns a structured report with verification, citations, hallucination checks, and errors if any.

## RAG Pipeline

1. Documents are placed in `data/raw/documents/`.
2. `/rag/ingest` loads `.txt`, `.md`, and `.pdf` files.
3. Documents are chunked into smaller passages.
4. Chunks are embedded with a deterministic local embedding function.
5. Chunks are stored in ChromaDB under `data/processed/chroma/`.
6. The retrieval agent searches ChromaDB and returns evidence chunks.

## Forecasting Pipeline

1. Historical OHLCV data is downloaded with yfinance.
2. Features are engineered from returns, rolling means, rolling volatility, momentum, volume change, and price range.
3. A `RandomForestRegressor` predicts near-term volatility.
4. Predicted volatility is converted into an interpretable risk score and risk level.

## Evaluation Pipeline

The evaluation system compares normal RAG retrieval against the agentic workflow.

Normal RAG measures:

- Retrieved evidence count
- Keyword coverage
- Latency
- Errors

Agentic evaluation measures:

- Evidence count
- Keyword coverage
- Citation validity
- Hallucination score
- Confidence level
- Final report availability
- Latency
- Errors

Evaluation inputs live in `data/eval/eval_queries.json`, and evaluation outputs are saved to `reports/evaluation_results.json` and `reports/evaluation_results.csv`.

## Architecture Diagram

```mermaid
flowchart LR
    User["User"] --> Dashboard["Streamlit Dashboard"]
    Dashboard --> API["FastAPI Backend"]
    API --> Graph["LangGraph Workflow"]

    Graph --> Planner["Planner Agent"]
    Planner --> Market["Market Analysis Agent"]
    Market --> Forecast["Forecasting Agent"]
    Forecast --> Retrieval["Retrieval Agent"]
    Retrieval --> Verifier["Verifier Agent"]
    Verifier --> Report["Report Agent"]

    Docs["Local Documents"] --> Loader["Document Loader"]
    Loader --> Chunker["Text Chunking"]
    Chunker --> Chroma["ChromaDB Vector Store"]
    Chroma --> Retrieval

    Market --> YFinance["yfinance Market Data"]
    Forecast --> Model["scikit-learn Forecast Model"]
    Report --> Quality["Citation + Hallucination Checks"]
    API --> Eval["Evaluation Endpoints"]
    Eval --> Reports["JSON + CSV Results"]
```
