import numpy as np
import pandas as pd

from forecasting.model import (
    forecast_ticker_risk,
    predict_risk_level,
    train_risk_forecasting_model,
)


def make_synthetic_prices(rows: int = 120) -> pd.DataFrame:
    dates = pd.date_range("2025-01-01", periods=rows, freq="B")
    trend = np.linspace(100, 135, rows)
    cycle = np.sin(np.arange(rows) / 3) * 3
    close = pd.Series(trend + cycle)

    return pd.DataFrame(
        {
            "Date": dates,
            "Open": close - 0.25,
            "High": close + 1.25,
            "Low": close - 1.25,
            "Close": close,
            "Volume": 1_000_000 + np.arange(rows) * 2_500,
        }
    )


def test_predict_risk_level() -> None:
    assert predict_risk_level(0) == "Low"
    assert predict_risk_level(33) == "Low"
    assert predict_risk_level(34) == "Medium"
    assert predict_risk_level(66) == "Medium"
    assert predict_risk_level(67) == "High"
    assert predict_risk_level(100) == "High"


def test_train_risk_forecasting_model_on_synthetic_data() -> None:
    result = train_risk_forecasting_model(make_synthetic_prices())

    assert result["model_name"] == "RandomForestRegressor"
    assert result["test_mae"] >= 0.0
    assert result["test_rmse"] >= 0.0
    assert result["latest_predicted_volatility"] >= 0.0
    assert 0.0 <= result["predicted_risk_score"] <= 100.0
    assert result["predicted_risk_level"] in {"Low", "Medium", "High"}


def test_forecast_ticker_risk_contains_required_fields(monkeypatch) -> None:
    def fake_fetch_price_history(ticker: str, period: str = "2y") -> pd.DataFrame:
        assert ticker == "TEST"
        assert period == "2y"
        return make_synthetic_prices()

    monkeypatch.setattr("forecasting.model.fetch_price_history", fake_fetch_price_history)

    forecast = forecast_ticker_risk("TEST")

    assert {
        "ticker",
        "model",
        "prediction_horizon",
        "predicted_volatility",
        "predicted_risk_score",
        "predicted_risk_level",
        "test_mae",
        "test_rmse",
        "records_used",
    }.issubset(forecast)
