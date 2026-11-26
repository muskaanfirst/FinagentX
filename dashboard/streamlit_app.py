import os

import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()


SAMPLE_TICKERS = {
    "US Stocks": ["AAPL", "MSFT", "TSLA", "NVDA", "AMZN", "GOOGL", "META"],
    "Indian Stocks": [
        "RELIANCE.NS",
        "TCS.NS",
        "INFY.NS",
        "HDFCBANK.NS",
        "ICICIBANK.NS",
        "SBIN.NS",
        "TATAMOTORS.NS",
    ],
    "ETFs / Indices": ["SPY", "QQQ", "^GSPC", "^NSEI", "^BSESN"],
}

NAVIGATION_OPTIONS = [
    "Market Analysis",
    "Risk Forecasting",
    "Document Evidence Retrieval",
    "Agentic Financial Analysis",
    "Evaluation Dashboard",
    "About Project",
]


def get_backend_url() -> str:
    """Return the configured backend URL without a trailing slash."""
    return os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")


def read_error_detail(response: requests.Response | None) -> str:
    """Extract a friendly API error message."""
    if response is None:
        return "Backend returned an error."

    try:
        data = response.json()
    except ValueError:
        return response.text or "Backend returned an error."

    return str(data.get("detail", data))


def call_api(
    method: str,
    path: str,
    *,
    params: dict | None = None,
    timeout: int = 30,
) -> dict:
    """Call the FastAPI backend and return JSON."""
    url = f"{get_backend_url()}{path}"
    response = requests.request(method, url, params=params, timeout=timeout)
    response.raise_for_status()

    try:
        data = response.json()
    except ValueError as exc:
        raise ValueError("Backend returned a response that was not valid JSON.") from exc

    if not isinstance(data, dict):
        raise ValueError("Backend returned an unexpected response format.")

    return data


def resolve_selected_ticker(category: str, sample_ticker: str, custom_ticker: str) -> str:
    """Return the custom ticker when provided, otherwise the selected sample ticker."""
    clean_custom = custom_ticker.strip().upper()
    if clean_custom:
        return clean_custom
    return sample_ticker.strip().upper()


def render_ticker_selector(key_prefix: str) -> str:
    """Render a reusable sample/custom ticker selector."""
    st.markdown("#### Choose a sample ticker or enter your own")
    category = st.selectbox(
        "Ticker category",
        options=list(SAMPLE_TICKERS),
        index=0,
        key=f"{key_prefix}_category",
    )
    sample_ticker = st.selectbox(
        "Sample ticker",
        options=SAMPLE_TICKERS[category],
        index=0,
        key=f"{key_prefix}_sample_ticker",
    )
    custom_ticker = st.text_input(
        "Custom ticker",
        value="",
        placeholder="Example: MSFT or RELIANCE.NS",
        key=f"{key_prefix}_custom_ticker",
    )
    ticker = resolve_selected_ticker(category, sample_ticker, custom_ticker)
    st.caption(f"Using ticker: `{ticker}`")
    return ticker


def render_metric_cards(metrics: list[tuple[str, str | int | float]]) -> None:
    """Display metrics in responsive rows."""
    for start in range(0, len(metrics), 3):
        columns = st.columns(min(3, len(metrics) - start))
        for column, (label, value) in zip(columns, metrics[start : start + 3]):
            column.metric(label, value)


def render_error(exc: Exception, action: str) -> None:
    """Show friendly error messages for common API failures."""
    if isinstance(exc, requests.exceptions.ConnectionError):
        st.error(
            "Backend is not running. Start it with: "
            "`python -m uvicorn app.main:app --reload`"
        )
    elif isinstance(exc, requests.exceptions.Timeout):
        st.error(f"{action} took too long. Please try again.")
    elif isinstance(exc, requests.exceptions.HTTPError):
        detail = read_error_detail(exc.response)
        st.error(f"{action} failed: {detail}")
    elif isinstance(exc, ValueError):
        st.error(str(exc))
    elif isinstance(exc, requests.exceptions.RequestException):
        st.error(f"Could not complete {action.lower()}: {exc}")
    else:
        st.error(f"Something went wrong while running {action.lower()}.")


def summarize_backend_error(message: str) -> str:
    """Return a concise user-facing backend warning."""
    if "Used rule-based fallback" in message:
        return message.split("Used rule-based fallback", 1)[0].strip() + " Used rule-based fallback."
    return message


def render_evidence_results(results: list[dict]) -> None:
    """Render evidence chunks as expandable result cards."""
    if not results:
        st.info("No evidence found. Ingest documents first or try a different query.")
        return

    for index, result in enumerate(results, start=1):
        filename = result.get("filename", "evidence")
        score = result.get("score", 0)
        title = f"{index}. {filename} | score: {float(score):.4f}"
        with st.expander(title):
            st.caption(f"Source: {result.get('source', 'unknown')}")
            st.caption(f"Chunk: {result.get('chunk_id', 0)}")
            st.write(result.get("text", "No text available."))


def format_currency(value: float | int | None) -> str:
    if value is None:
        return "N/A"
    return f"${float(value):.2f}"


def format_percent(value: float | int | None) -> str:
    if value is None:
        return "N/A"
    return f"{float(value):.2%}"


def format_score(value: float | int | None) -> str:
    if value is None:
        return "N/A"
    return f"{float(value):.2f}/100"


def _format_bool(value: object) -> str:
    return "Yes" if bool(value) else "No"


def risk_interpretation(risk_score: float | int | None) -> None:
    """Display a simple non-advisory risk interpretation."""
    if risk_score is None:
        st.info("Risk score was not available for this ticker.")
        return

    score = float(risk_score)
    if score < 35:
        st.success("Lower risk score: recent volatility and drawdown look relatively contained.")
    elif score < 70:
        st.warning("Medium risk score: use caution and review volatility, drawdown, and evidence.")
    else:
        st.error("High risk score: recent volatility or drawdown indicates elevated risk.")


def render_market_analysis() -> None:
    st.header("Market Analysis")
    st.write("Fetch market data and compute core risk metrics for a ticker.")
    ticker = render_ticker_selector("market")
    st.info(f"Currently analyzing: {ticker}")

    if st.button("Analyze", type="primary"):
        if not ticker:
            st.error("Please enter or select a ticker symbol.")
            return

        try:
            analysis = call_api("GET", f"/analyze/{ticker}", timeout=60)
            st.success(f"Analysis complete for {analysis.get('ticker', ticker)}.")
            render_metric_cards(
                [
                    ("Latest Close Price", format_currency(analysis.get("latest_close"))),
                    ("Annualized Volatility", format_percent(analysis.get("annualized_volatility"))),
                    ("Max Drawdown", format_percent(analysis.get("max_drawdown"))),
                    ("Risk Score", format_score(analysis.get("risk_score"))),
                    ("Records Used", analysis.get("records_used", "N/A")),
                ]
            )
            risk_interpretation(analysis.get("risk_score"))
            with st.expander("Raw API Response"):
                st.json(analysis)
        except Exception as exc:
            render_error(exc, "Market analysis")


def render_risk_forecasting() -> None:
    st.header("Risk Forecasting")
    st.info("The model forecasts short-term risk, not exact stock price.")
    ticker = render_ticker_selector("forecast")
    st.info(f"Currently analyzing: {ticker}")

    if st.button("Forecast", type="primary"):
        if not ticker:
            st.error("Please enter or select a ticker symbol.")
            return

        try:
            forecast = call_api("GET", f"/forecast/{ticker}", timeout=90)
            st.success(f"Forecast complete for {forecast.get('ticker', ticker)}.")
            render_metric_cards(
                [
                    ("Predicted Volatility", format_percent(forecast.get("predicted_volatility"))),
                    ("Predicted Risk Score", format_score(forecast.get("predicted_risk_score"))),
                    ("Predicted Risk Level", forecast.get("predicted_risk_level", "Unknown")),
                    ("Test MAE", f"{float(forecast.get('test_mae', 0)):.4f}"),
                    ("Test RMSE", f"{float(forecast.get('test_rmse', 0)):.4f}"),
                    ("Records Used", forecast.get("records_used", "N/A")),
                ]
            )
            st.caption(f"Model Used: {forecast.get('model', 'Unknown')}")
            st.caption(f"Prediction Horizon: {forecast.get('prediction_horizon', 'Unknown')}")
            with st.expander("Raw API Response"):
                st.json(forecast)
        except Exception as exc:
            render_error(exc, "Risk forecast")


def render_document_retrieval() -> None:
    st.header("Document Evidence Retrieval")
    st.write("Place `.txt`, `.md`, or `.pdf` files in `data/raw/documents/`, then ingest them.")

    if st.button("Ingest Documents", type="primary"):
        try:
            summary = call_api("POST", "/rag/ingest", timeout=90)
            st.success(
                f"Ingested {summary.get('documents_loaded', 0)} document(s) and "
                f"{summary.get('chunks_added', 0)} chunk(s)."
            )
        except Exception as exc:
            render_error(exc, "Document ingestion")

    st.divider()
    query = st.text_input("Search company documents", value="market risk")
    top_k = st.slider("Evidence results", min_value=1, max_value=10, value=5)

    if st.button("Search Evidence"):
        if not query.strip():
            st.error("Please enter a search query.")
            return

        try:
            search_result = call_api(
                "GET",
                "/rag/search",
                params={"query": query.strip(), "top_k": top_k},
                timeout=45,
            )
            render_evidence_results(search_result.get("results", []))
        except Exception as exc:
            render_error(exc, "Evidence search")


def render_agentic_analysis() -> None:
    st.header("Agentic Financial Analysis")
    st.write("Run the LangGraph workflow for market analysis, forecasting, retrieval, verification, and reporting.")
    st.info("Local Ollama can be used to generate LLM reports without API quota.")
    ticker = render_ticker_selector("agent")
    st.info(f"Currently analyzing: {ticker}")
    query = st.text_input("Research question", value="market risk and competition")
    use_llm = st.checkbox("Use LLM report generation", value=False)

    if st.button("Run Agentic Analysis", type="primary"):
        if not ticker:
            st.error("Please enter or select a ticker symbol.")
            return
        if not query.strip():
            st.error("Please enter a research question.")
            return

        try:
            result = call_api(
                "GET",
                f"/agent/analyze/{ticker}",
                params={"query": query.strip(), "use_llm": use_llm},
                timeout=120,
            )
            report_type = result.get("report_type", "rule_based")
            st.subheader("Final Analyst Report")
            st.caption(f"Report Type: {report_type}")
            if use_llm and report_type == "rule_based":
                st.warning(
                    "LLM report generation was requested, but the backend used the "
                    f"rule-based fallback for provider `{result.get('llm_provider', 'unknown')}`."
                )
            st.markdown(result.get("final_report_text", "No report text available."))

            errors = result.get("errors", [])
            if errors:
                st.warning("The workflow completed with warnings or errors.")
                for error in errors:
                    st.error(summarize_backend_error(str(error)))

            with st.expander("Verification Result", expanded=True):
                st.json(result.get("verification_result", {}))
            with st.expander("Citation Check", expanded=True):
                st.json(result.get("citation_check", {}))
            with st.expander("Hallucination Check", expanded=True):
                st.json(result.get("hallucination_check", {}))
            with st.expander("Market Analysis"):
                st.json(result.get("market_analysis", {}))
            with st.expander("Forecast Analysis"):
                st.json(result.get("forecast_analysis", {}))

            st.subheader("Retrieved Evidence")
            render_evidence_results(result.get("retrieved_evidence", []))
            with st.expander("Raw API Response"):
                st.json(result)
        except Exception as exc:
            render_error(exc, "Agentic analysis")


def render_evaluation_dashboard() -> None:
    st.header("Evaluation Dashboard")
    st.write("Compare normal RAG retrieval against the full agentic workflow.")
    use_llm = st.checkbox("Use LLM in Evaluation", value=False)

    if st.button("Run Evaluation Suite", type="primary"):
        try:
            summary = call_api(
                "POST",
                "/eval/run",
                params={"use_llm": use_llm},
                timeout=240,
            )
            render_metric_cards(
                [
                    ("Total Cases", summary.get("total_cases", 0)),
                    ("Agentic Success Rate", f"{summary.get('agentic_success_rate', 0):.0%}"),
                    ("Avg Hallucination Score", f"{summary.get('average_hallucination_score', 0):.2f}"),
                    ("Avg Normal RAG Latency", f"{summary.get('average_normal_rag_latency', 0):.2f}s"),
                    ("Avg Agentic Latency", f"{summary.get('average_agentic_latency', 0):.2f}s"),
                    ("Avg Agentic Keyword Coverage", f"{summary.get('average_agentic_keyword_coverage', 0):.2f}"),
                ]
            )

            rows = []
            for result in summary.get("results", []):
                normal = result.get("normal_rag", {})
                agentic = result.get("agentic_workflow", {})
                rows.append(
                    {
                        "ticker": result.get("ticker"),
                        "query": result.get("query"),
                        "normal_evidence": normal.get("evidence_count", 0),
                        "agentic_evidence": agentic.get("evidence_count", 0),
                        "normal_keyword_coverage": normal.get("keyword_coverage", 0),
                        "agentic_keyword_coverage": agentic.get("keyword_coverage", 0),
                        "confidence": agentic.get("confidence_level", "Low"),
                        "citation_valid": agentic.get("citation_valid", False),
                        "hallucination_score": agentic.get("hallucination_score", 0),
                        "agentic_errors": len(agentic.get("errors", [])),
                    }
                )
            st.dataframe(pd.DataFrame(rows), width="stretch")
            with st.expander("Full Evaluation JSON"):
                st.json(summary)
        except Exception as exc:
            render_error(exc, "Evaluation suite")

    st.divider()
    st.subheader("Single Workflow Comparison")
    ticker = render_ticker_selector("eval")
    st.info(f"Currently analyzing: {ticker}")
    query = st.text_input("Evaluation query", value="market risk and competition")

    if st.button("Compare Normal RAG vs Agentic Workflow"):
        if not ticker or not query.strip():
            st.error("Please enter both a ticker and evaluation query.")
            return

        try:
            comparison = call_api(
                "GET",
                "/eval/compare",
                params={"ticker": ticker, "query": query.strip(), "use_llm": use_llm},
                timeout=180,
            )
            normal = comparison.get("normal_rag", {})
            agentic = comparison.get("agentic_workflow", {})
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "workflow": "normal_rag",
                            "evidence_count": normal.get("evidence_count", 0),
                            "keyword_coverage": normal.get("keyword_coverage", 0),
                            "latency_seconds": normal.get("latency_seconds", 0),
                            "confidence_level": "N/A",
                            "citation_valid": "N/A",
                            "hallucination_score": "N/A",
                            "final_report_available": "N/A",
                            "error_count": len(normal.get("errors", [])),
                        },
                        {
                            "workflow": "agentic_workflow",
                            "evidence_count": agentic.get("evidence_count", 0),
                            "keyword_coverage": agentic.get("keyword_coverage", 0),
                            "latency_seconds": agentic.get("latency_seconds", 0),
                            "confidence_level": agentic.get("confidence_level", "Low"),
                            "citation_valid": _format_bool(agentic.get("citation_valid", False)),
                            "hallucination_score": f"{float(agentic.get('hallucination_score', 0)):.2f}",
                            "final_report_available": _format_bool(
                                agentic.get("final_report_available", False)
                            ),
                            "error_count": len(agentic.get("errors", [])),
                        },
                    ]
                ),
                width="stretch",
            )
            with st.expander("Comparison Summary", expanded=True):
                st.json(comparison.get("comparison", {}))
            with st.expander("Full Comparison JSON"):
                st.json(comparison)
            with st.expander("Raw API Response"):
                st.json(comparison)
        except Exception as exc:
            render_error(exc, "Workflow comparison")


def render_about_project() -> None:
    st.header("About Project")
    st.write(
        "FinAgentX is a portfolio-grade financial research copilot that combines "
        "market data analysis, ML risk forecasting, local RAG retrieval, specialized "
        "LangGraph agents, optional LLM reports, verification, and evaluation."
    )

    st.subheader("Tech Stack")
    st.write(
        "Python, FastAPI, Streamlit, LangGraph, ChromaDB, yfinance, scikit-learn, "
        "pandas, numpy, pytest, and optional OpenAI/Gemini providers."
    )

    st.subheader("Agent Workflow")
    st.write(
        "Planner Agent -> Market Analysis Agent -> Forecasting Agent -> Retrieval Agent "
        "-> Verifier Agent -> Report Agent"
    )

    st.subheader("Disclaimer")
    st.warning(
        "This project is for educational and research purposes only and does not provide financial advice."
    )


st.set_page_config(page_title="FinAgentX", page_icon="📊", layout="wide")

st.title("FinAgentX")
st.markdown("### Agentic AI Financial Research & Risk Forecasting Copilot")
st.write(
    "Analyze market risk, forecast short-term financial risk, retrieve document evidence, "
    "and run an agentic financial research workflow."
)

with st.sidebar:
    st.header("Navigation")
    selected_section = st.radio("Go to", NAVIGATION_OPTIONS)
    st.divider()
    st.caption(f"Backend: `{get_backend_url()}`")

if selected_section == "Market Analysis":
    render_market_analysis()
elif selected_section == "Risk Forecasting":
    render_risk_forecasting()
elif selected_section == "Document Evidence Retrieval":
    render_document_retrieval()
elif selected_section == "Agentic Financial Analysis":
    render_agentic_analysis()
elif selected_section == "Evaluation Dashboard":
    render_evaluation_dashboard()
else:
    render_about_project()
