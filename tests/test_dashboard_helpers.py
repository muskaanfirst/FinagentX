from dashboard.streamlit_app import resolve_selected_ticker


def test_custom_ticker_overrides_sample_ticker() -> None:
    ticker = resolve_selected_ticker("US Stocks", "AAPL", " msft ")

    assert ticker == "MSFT"


def test_sample_ticker_used_when_custom_ticker_is_empty() -> None:
    ticker = resolve_selected_ticker("US Stocks", "AAPL", " ")

    assert ticker == "AAPL"
