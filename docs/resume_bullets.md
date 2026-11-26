# FinAgentX Resume Bullets

Select the version that best matches the role and available resume space. Do not use every section at once.

## 1. One-Line Resume Version

- Built FinAgentX, an agentic AI financial research copilot using LangGraph, RAG, ChromaDB, ML risk forecasting, FastAPI, Streamlit, evaluation checks, and Docker.

## 2. AI/ML Engineer Version

- Developed an end-to-end agentic AI workflow with LangGraph agents for planning, market analysis, risk forecasting, evidence retrieval, verification, and analyst-style reporting.
- Implemented local RAG with ChromaDB and deterministic embeddings, plus optional OpenAI, Gemini, and Ollama generation with a reliable rule-based fallback.
- Added citation validation and heuristic hallucination checks for evidence references, unsafe certainty language, uncertainty, disclaimers, and numeric risk grounding.
- Built an evaluation dashboard comparing plain RAG with the agentic workflow across evidence, keyword coverage, latency, errors, confidence, citation validity, and report availability.

## 3. Data Science Version

- Engineered a financial risk forecasting pipeline from yfinance OHLCV history using returns, rolling volatility, moving averages, momentum, and volume-change features.
- Trained and evaluated a scikit-learn random forest to predict near-term volatility and map predictions to interpretable risk scores and Low, Medium, or High levels.
- Integrated current volatility, max drawdown, forecast outputs, and retrieved document evidence into a structured research workflow.
- Exposed model error metrics and workflow evaluation results through FastAPI and a Streamlit evaluation dashboard.

## 4. Backend/Full-Stack AI Version

- Designed typed FastAPI endpoints for market analysis, forecasting, ChromaDB ingestion and search, LangGraph analysis, evaluation, and safe LLM configuration diagnostics.
- Built a multi-section Streamlit dashboard for live ticker workflows, local evidence retrieval, analyst reports, citation and hallucination checks, and RAG-versus-agentic comparisons.
- Integrated OpenAI, Gemini, and local Ollama providers behind a shared interface while preserving rule-based operation during disabled, failed, or quota-limited LLM requests.
- Packaged backend and dashboard services with Docker Compose and shared multi-stage Python dependencies; added pytest coverage for analytics, forecasting, RAG, agents, providers, APIs, and UI helpers.
