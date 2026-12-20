"""Uji seleksi ordo, peramalan VAR, dan konversi ke level."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from inflation_var.data import load_changes
from inflation_var.models import (
    fit_var,
    forecast_rates,
    naive_rate_forecast,
    rates_to_levels,
    select_lag_order,
)

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "inflation_changes.csv"
)


def synthetic_rates(rows: int = 120, cities: int = 3, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    values = np.zeros((rows, cities))
    for position in range(1, rows):
        values[position] = 0.2 + 0.7 * values[position - 1] + rng.normal(
            0, 0.3, cities
        )
    index = pd.date_range("2015-01-01", periods=rows, freq="MS")
    columns = [f"Kota {position}" for position in range(cities)]
    return pd.DataFrame(values, index=index, columns=columns)


def test_select_lag_order_returns_positive_order():
    rates = load_changes(DATA_PATH).iloc[:108]
    order, summary, info = select_lag_order(
        rates, max_lags=6, min_lags=1, rule="bic"
    )

    assert order >= 1
    assert "AIC" in summary
    assert info["aic_order"] >= 0
    assert info["bic_order"] >= 0


def test_select_lag_order_rejects_unknown_rule():
    rates = synthetic_rates(rows=60)
    with pytest.raises(ValueError, match="rule"):
        select_lag_order(rates, rule="mma")


def test_rates_to_levels_compounding():
    last_levels = pd.Series({"A": 100.0, "B": 200.0})
    forecasts = np.array([[1.0, 2.0], [3.0, 4.0]])

    levels = rates_to_levels(last_levels, forecasts)

    assert levels.shape == (2, 2)
    assert levels[0, 0] == pytest.approx(100.0 * 1.01)
    assert levels[1, 0] == pytest.approx(100.0 * 1.01 * 1.03)
    assert levels[0, 1] == pytest.approx(200.0 * 1.02)
    assert levels[1, 1] == pytest.approx(200.0 * 1.02 * 1.04)


def test_fit_var_forecast_shape():
    rates = synthetic_rates(rows=80, cities=3)
    result = fit_var(rates, 1)
    forecast = forecast_rates(result, rates.iloc[-1:], 6)

    assert forecast.shape == (6, 3)
    assert np.isfinite(forecast).all()


def test_naive_rate_forecast_repeats_last_value():
    forecast = naive_rate_forecast(np.array([0.5, -0.2]), 4)

    assert forecast.shape == (4, 2)
    assert np.allclose(forecast[0], [0.5, -0.2])
    assert np.allclose(forecast, [0.5, -0.2])
