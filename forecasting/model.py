from __future__ import annotations

import math
from typing import Any

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from data_sources.market_data import fetch_price_history
from forecasting.features import create_features
from forecasting.risk_metrics import calculate_simple_risk_score


FEATURE_COLUMNS = [
    "daily_return",
    "log_return",
    "rolling_mean_5",
    "rolling_mean_10",
    "rolling_mean_20",
    "rolling_volatility_5",
    "rolling_volatility_10",
    "rolling_volatility_20",
    "price_momentum_5",
    "price_momentum_10",
    "volume_change",
    "high_low_range",
    "close_open_range",
]

TARGET_COLUMN = "future_volatility_5d"
MIN_FEATURE_ROWS = 50


def train_risk_forecasting_model(df: pd.DataFrame) -> dict[str, Any]:
    """Train a simple time-aware risk forecasting model."""
    feature_data = create_features(df)
    if len(feature_data) < MIN_FEATURE_ROWS:
        raise ValueError(
            f"Not enough data to train forecasting model. Need at least {MIN_FEATURE_ROWS} usable rows."
        )

    split_index = int(len(feature_data) * 0.8)
    if split_index == 0 or split_index >= len(feature_data):
        raise ValueError("Not enough data to create train and test sets.")

    x_train = feature_data[FEATURE_COLUMNS].iloc[:split_index]
    y_train = feature_data[TARGET_COLUMN].iloc[:split_index]
    x_test = feature_data[FEATURE_COLUMNS].iloc[split_index:]
    y_test = feature_data[TARGET_COLUMN].iloc[split_index:]

    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=6,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(x_train, y_train)

    test_predictions = model.predict(x_test)
    test_mae = float(mean_absolute_error(y_test, test_predictions))
    test_rmse = float(math.sqrt(mean_squared_error(y_test, test_predictions)))

    latest_features = feature_data[FEATURE_COLUMNS].iloc[[-1]]
    latest_prediction = float(model.predict(latest_features)[0])
    latest_predicted_volatility = max(latest_prediction, 0.0)
    latest_future_drawdown = min(float(feature_data["future_drawdown_5d"].iloc[-1]), 0.0)
    predicted_risk_score = calculate_simple_risk_score(
        latest_predicted_volatility,
        latest_future_drawdown,
    )

    return {
        "model": model,
        "model_name": model.__class__.__name__,
        "feature_columns": FEATURE_COLUMNS,
        "test_mae": round(test_mae, 4),
        "test_rmse": round(test_rmse, 4),
        "latest_prediction": round(latest_prediction, 4),
        "latest_predicted_volatility": round(latest_predicted_volatility, 4),
        "predicted_risk_score": predicted_risk_score,
        "predicted_risk_level": predict_risk_level(predicted_risk_score),
        "records_used": int(len(feature_data)),
    }


def predict_risk_level(risk_score: float) -> str:
    """Convert a 0-100 risk score into a human-readable risk level."""
    if risk_score <= 33:
        return "Low"
    if risk_score <= 66:
        return "Medium"
    return "High"


def forecast_ticker_risk(ticker: str, period: str = "2y") -> dict[str, Any]:
    """Fetch market data, train the model, and return JSON-ready forecast fields."""
    clean_ticker = ticker.strip().upper()
    if not clean_ticker:
        raise ValueError("Ticker symbol is required.")

    price_history = fetch_price_history(clean_ticker, period=period)
    result = train_risk_forecasting_model(price_history)

    return {
        "ticker": clean_ticker,
        "model": result["model_name"],
        "prediction_horizon": "5 trading days",
        "predicted_volatility": result["latest_predicted_volatility"],
        "predicted_risk_score": result["predicted_risk_score"],
        "predicted_risk_level": result["predicted_risk_level"],
        "test_mae": result["test_mae"],
        "test_rmse": result["test_rmse"],
        "records_used": result["records_used"],
    }
