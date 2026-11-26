from __future__ import annotations

import pandas as pd
import yfinance as yf


REQUIRED_PRICE_COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]


def fetch_price_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Fetch and clean historical price data for a ticker using yfinance."""
    clean_ticker = ticker.strip().upper()
    if not clean_ticker:
        raise ValueError("Ticker symbol is required.")

    try:
        raw_data = yf.download(
            clean_ticker,
            period=period,
            auto_adjust=False,
            progress=False,
            threads=False,
        )
    except Exception as exc:
        raise ValueError(f"Could not fetch data for ticker '{clean_ticker}': {exc}") from exc

    return clean_price_history(raw_data, clean_ticker)


def clean_price_history(raw_data: pd.DataFrame, ticker: str = "") -> pd.DataFrame:
    """Normalize yfinance data into the columns used by FinAgentX."""
    if raw_data is None or raw_data.empty:
        label = f" for ticker '{ticker}'" if ticker else ""
        raise ValueError(f"No price data found{label}.")

    data = raw_data.copy()

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    if "Date" not in data.columns:
        data = data.reset_index()

    if "Date" not in data.columns and "Datetime" in data.columns:
        data = data.rename(columns={"Datetime": "Date"})

    missing_columns = [column for column in REQUIRED_PRICE_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError(f"Price data is missing required columns: {', '.join(missing_columns)}.")

    clean_data = data[REQUIRED_PRICE_COLUMNS].copy()
    clean_data["Date"] = pd.to_datetime(clean_data["Date"]).dt.date
    clean_data["Close"] = pd.to_numeric(clean_data["Close"], errors="coerce")
    clean_data = clean_data.dropna(subset=["Close"]).reset_index(drop=True)

    if clean_data.empty:
        label = f" for ticker '{ticker}'" if ticker else ""
        raise ValueError(f"No usable close price data found{label}.")

    return clean_data
