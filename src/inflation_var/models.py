"""Model VAR, seleksi ordo, dan konversi ramalan ke level IHK."""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.api import VAR


def _selected_order(value) -> int:
    """Membaca ordo terpilih dari hasil select_order (skalar atau array)."""

    array = np.asarray(value)
    if array.ndim == 0:
        return int(array)
    return int(np.nanargmin(array))


def select_lag_order(
    train_rates: pd.DataFrame,
    max_lags: int = 12,
    min_lags: int = 1,
    rule: str = "bic",
) -> tuple[int, str, dict]:
    """Memilih ordo VAR berdasarkan kriteria informasi.

    Args:
        train_rates: Matriks perubahan bulanan periode latih.
        max_lags: Banyak lag maksimum.
        min_lags: Banyak lag minimum. VAR(0) tidak diterima karena bukan
            model autoregresi multivariate.
        rule: ``"bic"`` atau ``"aic"``.

    Returns:
        Tuple ``(order, summary_text, info)``. Jika kriteria memilih ordo
        di bawah ``min_lags``, dipakai ``min_lags`` dan catatan tersebut
        tidak disimpan di sini; pemanggil dapat memeriksa ``info``.
    """

    if rule not in {"aic", "bic"}:
        raise ValueError("rule harus 'aic' atau 'bic'.")

    maximum = min(int(max_lags), max(1, len(train_rates) // (2 * train_rates.shape[1])))
    model = VAR(train_rates)
    orders = model.select_order(maxlags=maximum)

    aic_order = _selected_order(orders.aic)
    bic_order = _selected_order(orders.bic)
    chosen = bic_order if rule == "bic" else aic_order

    if chosen < min_lags:
        chosen = min_lags

    info = {
        "aic_order": aic_order,
        "bic_order": bic_order,
        "max_lags_used": maximum,
        "rule": rule,
    }
    return chosen, str(orders.summary()), info


def fit_var(train_rates: pd.DataFrame, order: int):
    """Melatih VAR pada matriks perubahan bulanan."""

    if order < 1:
        raise ValueError("Ordo VAR harus minimal 1.")
    return VAR(train_rates).fit(order)


def forecast_rates(
    result,
    last_observations: pd.DataFrame | np.ndarray,
    steps: int,
) -> np.ndarray:
    """Meramal sejumlah langkah perubahan bulanan berikutnya."""

    values = np.asarray(last_observations, dtype=float)
    if values.ndim == 1:
        values = values.reshape(-1, 1)
    return np.asarray(result.forecast(values, steps=steps), dtype=float)


def rates_to_levels(
    last_levels: pd.Series | np.ndarray,
    rate_forecasts: np.ndarray,
) -> np.ndarray:
    """Mengembalikan ramalan persentase menjadi level IHK.

    Compounding dilakukan berurutan: ``L_h = L_{h-1} * (1 + r_h / 100)``.
    """

    previous = np.asarray(last_levels, dtype=float).copy()
    forecasts = np.asarray(rate_forecasts, dtype=float)

    if forecasts.ndim == 1:
        forecasts = forecasts.reshape(-1, 1)

    levels = np.empty((forecasts.shape[0], previous.size), dtype=float)
    for step in range(forecasts.shape[0]):
        previous = previous * (1.0 + forecasts[step] / 100.0)
        levels[step] = previous

    return levels


def naive_rate_forecast(last_rate: np.ndarray, steps: int) -> np.ndarray:
    """Pembanding naive: mengulang perubahan terakhir (random walk)."""

    rate = np.asarray(last_rate, dtype=float)
    if rate.ndim == 1:
        rate = rate.reshape(1, -1)
    return np.tile(rate, (steps, 1))
