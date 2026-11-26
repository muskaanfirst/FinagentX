from __future__ import annotations

from forecasting.model import forecast_ticker_risk


def forecasting_agent(state: dict) -> dict:
    """Run ML-based risk forecasting for the ticker."""
    ticker = str(state.get("ticker", "")).strip().upper()
    try:
        state["forecast_analysis"] = forecast_ticker_risk(ticker)
    except Exception as exc:
        state.setdefault("errors", []).append(f"Forecasting failed: {exc}")
        state["forecast_analysis"] = {}

    return state


def forecast_risk(ticker: str) -> dict[str, object]:
    """Compatibility helper for older forecasting calls."""
    return forecast_ticker_risk(ticker)
