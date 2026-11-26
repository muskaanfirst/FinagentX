from __future__ import annotations

from data_sources.market_data import fetch_price_history
from forecasting.risk_metrics import (
    calculate_annualized_volatility,
    calculate_max_drawdown,
    calculate_simple_risk_score,
)


def market_analysis_agent(state: dict) -> dict:
    """Fetch market data and calculate current risk metrics."""
    ticker = str(state.get("ticker", "")).strip().upper()
    try:
        price_history = fetch_price_history(ticker)
        latest_close = float(price_history["Close"].iloc[-1])
        annualized_volatility = calculate_annualized_volatility(price_history)
        max_drawdown = calculate_max_drawdown(price_history)
        risk_score = calculate_simple_risk_score(annualized_volatility, max_drawdown)

        state["market_analysis"] = {
            "ticker": ticker,
            "latest_close": round(latest_close, 2),
            "annualized_volatility": round(annualized_volatility, 4),
            "max_drawdown": round(max_drawdown, 4),
            "risk_score": risk_score,
            "records_used": int(len(price_history)),
        }
    except Exception as exc:
        state.setdefault("errors", []).append(f"Market analysis failed: {exc}")
        state["market_analysis"] = {}

    return state


def research_company(ticker: str) -> dict[str, str]:
    """Compatibility helper for older research calls."""
    return {"ticker": ticker.upper(), "status": "handled_by_market_analysis_agent"}
