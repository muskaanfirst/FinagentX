# FinAgentX - Codex Instructions

You are helping build FinAgentX, a portfolio-grade multi-agent financial research and risk forecasting copilot.

## Project Goal
Build an end-to-end AI system that takes a company ticker or sector query, retrieves relevant financial information, performs risk forecasting, verifies claims, and generates an evidence-grounded analyst-style report.

## Core Requirements
- Use Python.
- Use FastAPI for backend APIs.
- Use Streamlit for dashboard.
- Use LangGraph for agent workflow orchestration.
- Use ChromaDB for local vector storage.
- Use yfinance for market data.
- Keep the code modular and beginner-readable.
- Add docstrings and comments only where useful.
- Do not hardcode API keys.
- Use `.env` for secrets.
- Add tests for important logic.
- Make every feature runnable locally.

## Agent Roles
- Planner Agent: breaks user query into steps.
- Research Agent: gathers company/sector context.
- Retrieval Agent: retrieves relevant evidence from vector DB.
- Forecasting Agent: calculates returns, volatility, moving averages, and risk score.
- Verifier Agent: checks whether claims are supported by evidence.
- Report Agent: generates final report.

## Code Style
- Prefer simple, clean Python.
- Avoid overengineering.
- Make functions small and testable.
- Return structured JSON wherever possible.
- Use Pydantic schemas for API inputs/outputs.

## MVP Scope
The current version should support:
1. User enters ticker symbol.
2. System fetches price data.
3. System computes risk metrics.
4. FastAPI returns a structured JSON analysis.
5. Streamlit dashboard displays latest close, volatility, max drawdown, risk score, and record count.
6. System trains a simple ML risk forecasting model.
7. System ingests local documents into ChromaDB and retrieves evidence chunks.
8. System runs a local LangGraph agent workflow for market analysis, forecasting, retrieval, verification, and summary.
9. System optionally generates LLM analyst reports with citations and hallucination checks, while preserving rule-based fallback.
