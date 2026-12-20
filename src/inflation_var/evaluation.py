"""Metrik evaluasi dan skor keahlian dibandingkan naive."""

from __future__ import annotations

import numpy as np
import pandas as pd


def regression_metrics(actual, pred, epsilon: float = 1e-12) -> dict:
    """Menghitung metrik regresi untuk vektor aktual dan prediksi."""

    actual = np.asarray(actual, dtype=float).ravel()
    pred = np.asarray(pred, dtype=float).ravel()

    if actual.shape != pred.shape:
        raise ValueError("Panjang aktual dan prediksi harus sama.")
    if actual.size == 0:
        raise ValueError("Data uji tidak boleh kosong.")

    error = pred - actual
    absolute_error = np.abs(error)
    ss_residual = float(np.sum(error**2))
    ss_total = float(np.sum((actual - actual.mean()) ** 2))

    r2 = 1.0 - ss_residual / ss_total if ss_total > 0 else float("nan")

    nonzero = np.abs(actual) > epsilon
    if nonzero.any():
        mape = float(
            np.mean(absolute_error[nonzero] / np.abs(actual[nonzero])) * 100.0
        )
    else:
        mape = float("nan")

    return {
        "n": int(actual.size),
        "mae": float(np.mean(absolute_error)),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "mse": ss_residual / actual.size,
        "mape": mape,
        "r2": r2,
        "mean_bias": float(np.mean(error)),
    }


def metrics_by_city(actual_df: pd.DataFrame, pred_df: pd.DataFrame) -> pd.DataFrame:
    """Metrik per kota dan keseluruhan (semua kota digabung)."""

    if list(actual_df.columns) != list(pred_df.columns):
        raise ValueError("Kolom aktual dan prediksi harus sama.")
    if not actual_df.index.equals(pred_df.index):
        raise ValueError("Indeks aktual dan prediksi harus sama.")

    rows = []
    for city in actual_df.columns:
        metrics = regression_metrics(actual_df[city], pred_df[city])
        metrics["city"] = city
        rows.append(metrics)

    overall = regression_metrics(
        actual_df.to_numpy(dtype=float).ravel(),
        pred_df.to_numpy(dtype=float).ravel(),
    )
    overall["city"] = "ALL"
    rows.append(overall)

    return pd.DataFrame.from_records(rows)[
        ["city", "n", "mae", "rmse", "mse", "mape", "r2", "mean_bias"]
    ]


def skill_score(model_rmse: float, naive_rmse: float) -> float:
    """Skor keahlian: 1 - RMSE_model / RMSE_naive.

    Nilai positif berarti model lebih baik daripada naive; nol berarti
    setara; negatif berarti lebih buruk.
    """

    if naive_rmse <= 0:
        raise ValueError("RMSE naive harus positif.")
    return float(1.0 - model_rmse / naive_rmse)
