import numpy as np
import pandas as pd

from forecasting.features import create_features


def make_sample_price_data(rows: int = 80) -> pd.DataFrame:
    dates = pd.date_range("2025-01-01", periods=rows, freq="B")
    close = pd.Series(100 + np.linspace(0, 15, rows) + np.sin(np.arange(rows)) * 2)

    return pd.DataFrame(
        {
            "Date": dates,
            "Open": close - 0.5,
            "High": close + 1.0,
            "Low": close - 1.0,
            "Close": close,
            "Volume": 1_000_000 + np.arange(rows) * 1_000,
        }
    )


def test_create_features_adds_expected_columns() -> None:
    features = create_features(make_sample_price_data())

    expected_columns = {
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
    }

    assert expected_columns.issubset(features.columns)


def test_create_features_adds_target_columns() -> None:
    features = create_features(make_sample_price_data())

    assert {"future_volatility_5d", "future_return_5d", "future_drawdown_5d"}.issubset(
        features.columns
    )


def test_create_features_returns_no_missing_values() -> None:
    features = create_features(make_sample_price_data())

    assert not features.isna().any().any()
