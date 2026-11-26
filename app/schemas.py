from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    project: str


class AnalyzeResponse(BaseModel):
    ticker: str
    latest_close: float
    annualized_volatility: float
    max_drawdown: float
    risk_score: float
    records_used: int


class ForecastResponse(BaseModel):
    ticker: str
    model: str
    prediction_horizon: str
    predicted_volatility: float
    predicted_risk_score: float
    predicted_risk_level: str
    test_mae: float
    test_rmse: float
    records_used: int


class RagIngestResponse(BaseModel):
    documents_loaded: int
    chunks_added: int
    collection_name: str
    status: str


class RagSearchResult(BaseModel):
    text: str
    source: str
    filename: str
    chunk_id: int
    score: float


class RagSearchResponse(BaseModel):
    query: str
    top_k: int
    results: list[RagSearchResult]


class AgentAnalysisResponse(BaseModel):
    ticker: str
    query: str
    market_analysis: dict
    forecast_analysis: dict
    retrieved_evidence: list[dict]
    verification_result: dict
    final_summary: dict
    final_report_text: str
    report_type: str
    llm_provider: str = ""
    citation_check: dict
    hallucination_check: dict
    errors: list[str]


class LlmConfigDebugResponse(BaseModel):
    llm_provider: str
    enable_llm_reports: bool
    openai_key_present: bool
    gemini_key_present: bool
    groq_key_present: bool
    openrouter_key_present: bool
    ollama_base_url_present: bool
    openai_model: str
    gemini_model: str
    ollama_model: str


class EvalCompareResponse(BaseModel):
    ticker: str
    query: str
    normal_rag: dict
    agentic_workflow: dict
    comparison: dict


class EvalRunResponse(BaseModel):
    total_cases: int
    results: list[dict]
    average_normal_rag_latency: float
    average_agentic_latency: float
    average_normal_keyword_coverage: float
    average_agentic_keyword_coverage: float
    average_hallucination_score: float
    agentic_success_rate: float
