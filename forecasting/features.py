from __future__ import annotations

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create model features and 5-trading-day risk targets from price history."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Input data is missing required columns: {', '.join(missing_columns)}.")

    features = df[REQUIRED_COLUMNS].copy()
    for column in ["Open", "High", "Low", "Close", "Volume"]:
        features[column] = pd.to_numeric(features[column], errors="coerce")

    features["daily_return"] = features["Close"].pct_change()
    features["log_return"] = np.log(features["Close"] / features["Close"].shift(1))

    for window in [5, 10, 20]:
        features[f"rolling_mean_{window}"] = features["Close"].rolling(window).mean()
        features[f"rolling_volatility_{window}"] = features["daily_return"].rolling(window).std()

    features["price_momentum_5"] = features["Close"].pct_change(5)
    features["price_momentum_10"] = features["Close"].pct_change(10)
    features["volume_change"] = features["Volume"].pct_change()
    features["high_low_range"] = (features["High"] - features["Low"]) / features["Close"]
    features["close_open_range"] = (features["Close"] - features["Open"]) / features["Open"]

    # Future targets use the next 5 trading days, not the current row.
    future_returns = features["daily_return"].shift(-1)
    features["future_volatility_5d"] = _future_rolling_std(future_returns, window=5) * np.sqrt(252)
    features["future_return_5d"] = (features["Close"].shift(-5) / features["Close"]) - 1.0
    features["future_drawdown_5d"] = _future_drawdown(features["Close"], window=5)

    return features.replace([np.inf, -np.inf], np.nan).dropna().reset_index(drop=True)


def _future_rolling_std(values: pd.Series, window: int) -> pd.Series:
    return values.iloc[::-1].rolling(window).std().iloc[::-1]


def _future_drawdown(close_prices: pd.Series, window: int) -> pd.Series:
    drawdowns: list[float | None] = []
    for index, current_price in enumerate(close_prices):
        future_prices = close_prices.iloc[index + 1 : index + 1 + window]
        if len(future_prices) < window or pd.isna(current_price):
            drawdowns.append(None)
            continue

        lowest_future_price = future_prices.min()
        drawdowns.append(float((lowest_future_price / current_price) - 1.0))

    return pd.Series(drawdowns, index=close_prices.index)
