from __future__ import annotations

import math

import pandas as pd


def calculate_daily_returns(df: pd.DataFrame | pd.Series) -> pd.Series:
    """Calculate daily percentage returns from Close prices."""
    clean_prices = _extract_close_prices(df)
    return clean_prices.pct_change().dropna()


def calculate_annualized_volatility(df: pd.DataFrame | pd.Series) -> float:
    """Calculate annualized volatility using 252 trading days."""
    clean_returns = calculate_daily_returns(df)
    if len(clean_returns) < 2:
        return 0.0

    volatility = float(clean_returns.std() * math.sqrt(252))
    return 0.0 if math.isnan(volatility) else volatility


def calculate_volatility(
    daily_returns: pd.Series,
    annualize: bool = True,
    trading_days: int = 252,
) -> float:
    """Calculate volatility from a return series for backward compatibility."""
    clean_returns = _to_numeric_series(daily_returns).dropna()
    if len(clean_returns) < 2:
        return 0.0

    volatility = float(clean_returns.std())
    if math.isnan(volatility):
        return 0.0

    return volatility * math.sqrt(trading_days) if annualize else volatility


def calculate_max_drawdown(df: pd.DataFrame | pd.Series) -> float:
    """Calculate the largest peak-to-trough loss from Close prices."""
    clean_prices = _extract_close_prices(df)
    if clean_prices.empty:
        return 0.0

    running_peak = clean_prices.cummax()
    drawdowns = (clean_prices / running_peak) - 1.0
    return float(drawdowns.min())


def calculate_simple_risk_score(volatility: float, max_drawdown: float) -> float:
    """Combine volatility and drawdown into a simple 0-100 risk score."""
    volatility_component = min(max(volatility, 0.0) / 0.50, 1.0) * 60.0
    drawdown_component = min(abs(max_drawdown) / 0.50, 1.0) * 40.0
    score = volatility_component + drawdown_component
    return round(min(max(score, 0.0), 100.0), 2)


def _extract_close_prices(df: pd.DataFrame | pd.Series) -> pd.Series:
    if isinstance(df, pd.DataFrame):
        if "Close" not in df.columns:
            raise ValueError("DataFrame must include a Close column.")
        values = df["Close"]
    else:
        values = df

    return _to_numeric_series(values).dropna()


def _to_numeric_series(values: pd.Series) -> pd.Series:
    return pd.to_numeric(pd.Series(values), errors="coerce")
