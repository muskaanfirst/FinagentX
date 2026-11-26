from fastapi import FastAPI, HTTPException, Query

from app.schemas import (
    AnalyzeResponse,
    AgentAnalysisResponse,
    EvalCompareResponse,
    EvalRunResponse,
    ForecastResponse,
    HealthResponse,
    LlmConfigDebugResponse,
    RagIngestResponse,
    RagSearchResponse,
)
from app.config import get_settings
from data_sources.market_data import fetch_price_history
from forecasting.model import forecast_ticker_risk
from forecasting.risk_metrics import (
    calculate_annualized_volatility,
    calculate_max_drawdown,
    calculate_simple_risk_score,
)
from rag.ingest import ingest_directory_to_vector_store
from rag.vector_store import search_vector_store
from evaluation.agent_eval import compare_normal_rag_vs_agentic
from evaluation.eval_runner import run_evaluation_suite
from workflows.financial_analysis_graph import run_financial_analysis_workflow


app = FastAPI(
    title="FinAgentX API",
    description="Backend API for the FinAgentX financial research copilot.",
    version="0.1.0",
)


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Return a simple service health response."""
    return HealthResponse(status="ok", project="FinAgentX")


@app.get("/debug/llm-config", response_model=LlmConfigDebugResponse)
def debug_llm_config() -> LlmConfigDebugResponse:
    """Return safe local-development LLM configuration details."""
    settings = get_settings()
    return LlmConfigDebugResponse(
        llm_provider=settings.llm_provider.strip().lower(),
        enable_llm_reports=settings.enable_llm_reports,
        openai_key_present=bool(settings.openai_api_key.strip()),
        gemini_key_present=bool(settings.gemini_api_key.strip()),
        groq_key_present=bool(settings.groq_api_key.strip()),
        openrouter_key_present=bool(settings.openrouter_api_key.strip()),
        ollama_base_url_present=bool(settings.ollama_base_url.strip()),
        openai_model=settings.openai_model,
        gemini_model=settings.gemini_model,
        ollama_model=settings.ollama_model,
    )


@app.get("/analyze/{ticker}", response_model=AnalyzeResponse)
def analyze_ticker(ticker: str) -> AnalyzeResponse:
    """Fetch price data and return basic risk analysis for a ticker."""
    clean_ticker = ticker.strip().upper()
    if not clean_ticker:
        raise HTTPException(status_code=400, detail="Ticker symbol is required.")

    try:
        price_history = fetch_price_history(clean_ticker)
        latest_close = float(price_history["Close"].iloc[-1])
        annualized_volatility = calculate_annualized_volatility(price_history)
        max_drawdown = calculate_max_drawdown(price_history)
        risk_score = calculate_simple_risk_score(annualized_volatility, max_drawdown)

        return AnalyzeResponse(
            ticker=clean_ticker,
            latest_close=round(latest_close, 2),
            annualized_volatility=round(annualized_volatility, 4),
            max_drawdown=round(max_drawdown, 4),
            risk_score=risk_score,
            records_used=int(len(price_history)),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected analysis error for {clean_ticker}: {exc}",
        ) from exc


@app.get("/forecast/{ticker}", response_model=ForecastResponse)
def forecast_ticker(ticker: str) -> ForecastResponse:
    """Return a short-term ML risk forecast for a ticker."""
    clean_ticker = ticker.strip().upper()
    if not clean_ticker:
        raise HTTPException(status_code=400, detail="Ticker symbol is required.")

    try:
        forecast = forecast_ticker_risk(clean_ticker)
        return ForecastResponse(**forecast)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected forecast error for {clean_ticker}: {exc}",
        ) from exc


@app.post("/rag/ingest", response_model=RagIngestResponse)
def ingest_rag_documents() -> RagIngestResponse:
    """Ingest local documents into the ChromaDB vector store."""
    try:
        summary = ingest_directory_to_vector_store()
        return RagIngestResponse(**summary)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected RAG ingestion error: {exc}") from exc


@app.get("/rag/search", response_model=RagSearchResponse)
def search_rag_documents(
    query: str = Query(..., min_length=1),
    top_k: int = Query(default=5, ge=1, le=20),
) -> RagSearchResponse:
    """Search local document evidence from the vector store."""
    clean_query = query.strip()
    if not clean_query:
        raise HTTPException(status_code=400, detail="Search query is required.")

    try:
        results = search_vector_store(clean_query, top_k=top_k)
        return RagSearchResponse(query=clean_query, top_k=top_k, results=results)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected RAG search error: {exc}") from exc


@app.get("/agent/analyze/{ticker}", response_model=AgentAnalysisResponse)
def run_agentic_analysis(
    ticker: str,
    query: str = "",
    use_llm: bool = False,
) -> AgentAnalysisResponse:
    """Run the local LangGraph-based financial analysis workflow."""
    clean_ticker = ticker.strip().upper()
    if not clean_ticker:
        raise HTTPException(status_code=400, detail="Ticker symbol is required.")

    try:
        result = run_financial_analysis_workflow(clean_ticker, query=query, use_llm=use_llm)
        if not result.get("market_analysis") and not result.get("forecast_analysis"):
            raise HTTPException(
                status_code=400,
                detail="Could not complete analysis. Check ticker symbol and available data.",
            )
        return AgentAnalysisResponse(**result)
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected agentic analysis error for {clean_ticker}: {exc}",
        ) from exc


@app.post("/eval/run", response_model=EvalRunResponse)
def run_eval_suite(use_llm: bool = False) -> EvalRunResponse:
    """Run the full local evaluation suite."""
    try:
        return EvalRunResponse(**run_evaluation_suite(use_llm=use_llm))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected evaluation error: {exc}") from exc


@app.get("/eval/compare", response_model=EvalCompareResponse)
def compare_eval_case(
    ticker: str = Query(..., min_length=1),
    query: str = Query(..., min_length=1),
    use_llm: bool = False,
) -> EvalCompareResponse:
    """Compare plain RAG against the agentic workflow for one query."""
    clean_ticker = ticker.strip().upper()
    clean_query = query.strip()
    if not clean_ticker:
        raise HTTPException(status_code=400, detail="Ticker symbol is required.")
    if not clean_query:
        raise HTTPException(status_code=400, detail="Evaluation query is required.")

    try:
        result = compare_normal_rag_vs_agentic(
            ticker=clean_ticker,
            query=clean_query,
            use_llm=use_llm,
        )
        return EvalCompareResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected comparison error: {exc}") from exc
