# FinAgentX Demo Script

## 2-3 Minute Walkthrough

**0:00 - Problem**

Hi, this is FinAgentX, an agentic AI financial research and risk forecasting copilot. Financial research combines numeric market data with qualitative evidence, so a useful system needs more than a chat interface.

**0:15 - Why it is not just a chatbot**

A normal chatbot can produce fluent text, but it may not use current ticker data, run a forecasting model, show its evidence, or evaluate its own output. FinAgentX connects those pieces in one local workflow and preserves a rule-based fallback when an LLM is unavailable.

**0:30 - Market analysis**

In the Streamlit dashboard, I will enter `AAPL` and run Market Analysis. FastAPI fetches historical data through yfinance and returns the latest close, annualized volatility, max drawdown, a simple risk score, and the number of records used. Changing the ticker produces a new analysis rather than a static sample.

**0:50 - Risk forecasting**

Next, Risk Forecasting trains a scikit-learn random forest from engineered return, rolling-statistic, momentum, and volume features. I forecast near-term volatility and convert it into a risk score and level. I chose risk rather than an exact future price because it is more appropriate for portfolio monitoring and avoids false precision.

**1:10 - Local RAG**

The Document Evidence Retrieval section ingests local text, Markdown, and PDF files into ChromaDB. A research query retrieves relevant chunks with source metadata, giving the report step evidence beyond market statistics.

**1:30 - Agentic workflow**

Agentic Financial Analysis runs the LangGraph pipeline: planner, market analysis, forecasting, retrieval, verifier, and report agent. The report agent can use OpenAI, Gemini, or local Ollama, but this demo can run deterministically with the rule-based report.

**1:50 - Quality checks**

The result exposes its evidence and verification status. Citation checks confirm that report references such as `[1]` map to retrieved chunks. The basic hallucination check flags missing citations, unsafe certainty language, missing uncertainty or disclaimer text, and missing numeric risk references. These are transparent heuristics, not a guarantee that every statement is correct.

**2:15 - Evaluation and deployment**

The Evaluation Dashboard compares plain RAG with the complete agentic workflow using evidence count, keyword coverage, latency, errors, citation validity, hallucination score, confidence, and report availability. FastAPI and Streamlit can run locally or together through Docker Compose using a shared Python dependency layer.

**2:40 - Close**

FinAgentX shows how I approach applied AI as a complete engineering system: live data, ML, RAG, agent orchestration, provider fallbacks, verification, evaluation, APIs, UI, tests, and deployment packaging. It is an educational research project and does not provide financial advice.
