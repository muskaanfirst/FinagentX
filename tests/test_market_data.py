import pandas as pd
import pytest

from data_sources.market_data import clean_price_history


def test_clean_price_history_keeps_required_columns_and_drops_missing_close() -> None:
    raw_data = pd.DataFrame(
        {
            "Date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
            "Open": [100.0, 101.0],
            "High": [102.0, 103.0],
            "Low": [99.0, 100.0],
            "Close": [101.0, None],
            "Adj Close": [101.0, None],
            "Volume": [1000, 1200],
        }
    )

    clean_data = clean_price_history(raw_data, ticker="TEST")

    assert clean_data.columns.tolist() == ["Date", "Open", "High", "Low", "Close", "Volume"]
    assert len(clean_data) == 1
    assert clean_data["Close"].tolist() == [101.0]


def test_clean_price_history_raises_for_empty_data() -> None:
    with pytest.raises(ValueError, match="No price data"):
        clean_price_history(pd.DataFrame(), ticker="BAD")
