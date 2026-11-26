import math

import pandas as pd
import pytest

from forecasting.risk_metrics import (
    calculate_annualized_volatility,
    calculate_daily_returns,
    calculate_max_drawdown,
    calculate_simple_risk_score,
    calculate_volatility,
)


def test_calculate_daily_returns() -> None:
    prices = pd.DataFrame({"Close": [100.0, 110.0, 121.0]})

    returns = calculate_daily_returns(prices)

    assert returns.tolist() == pytest.approx([0.10, 0.10])


def test_calculate_volatility_annualized() -> None:
    prices = pd.DataFrame({"Close": [100.0, 101.0, 99.99, 101.9898, 99.950004]})
    returns = calculate_daily_returns(prices)
    expected = returns.std() * math.sqrt(252)

    volatility = calculate_annualized_volatility(prices)

    assert volatility == expected


def test_calculate_max_drawdown() -> None:
    prices = pd.DataFrame({"Close": [100.0, 120.0, 90.0, 95.0]})

    max_drawdown = calculate_max_drawdown(prices)

    assert max_drawdown == -0.25


def test_calculate_simple_risk_score() -> None:
    risk_score = calculate_simple_risk_score(volatility=0.25, max_drawdown=-0.10)

    assert risk_score == 38.0
    assert 0.0 <= risk_score <= 100.0


def test_risk_score_is_capped_between_zero_and_one_hundred() -> None:
    assert calculate_simple_risk_score(volatility=-1.0, max_drawdown=0.0) == 0.0
    assert calculate_simple_risk_score(volatility=10.0, max_drawdown=-10.0) == 100.0


def test_empty_inputs_return_zero() -> None:
    empty = pd.Series(dtype=float)

    assert calculate_daily_returns(empty).empty
    assert calculate_volatility(empty) == 0.0
    assert calculate_max_drawdown(empty) == 0.0


def test_missing_close_column_raises_error() -> None:
    with pytest.raises(ValueError, match="Close"):
        calculate_daily_returns(pd.DataFrame({"Open": [100.0, 101.0]}))
