"""Visualisasi hasil proyeksi IHK."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def _save(fig, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_ihk_levels(ihk: pd.DataFrame, path: str | Path) -> None:
    """Memplot indeks IHK enam kota dari 2014 sampai data terakhir."""

    figure, axis = plt.subplots(figsize=(12, 5))
    for city in ihk.columns:
        axis.plot(ihk.index, ihk[city], linewidth=1.2, label=city)
    axis.axhline(100.0, color="black", linewidth=1, linestyle="--", label="Basis = 100")
    axis.set_title("Indeks IHK Kota (Januari 2014 = 100)")
    axis.set_xlabel("Tanggal")
    axis.set_ylabel("Indeks")
    axis.grid(alpha=0.3)
    axis.legend(fontsize=8)
    _save(figure, path)


def plot_holdout(
    actual: pd.DataFrame,
    model_forecast: pd.DataFrame,
    naive_forecast: pd.DataFrame,
    path: str | Path,
) -> None:
    """Memplot aktual versus ramalan VAR dan naive untuk setiap kota."""

    cities = list(actual.columns)
    figure, axes = plt.subplots(2, 3, figsize=(15, 8), sharex=True)
    axes = axes.ravel()

    for position, city in enumerate(cities):
        axis = axes[position]
        axis.plot(
            actual.index,
            actual[city],
            color="black",
            linewidth=1.5,
            label="Aktual",
        )
        axis.plot(
            model_forecast.index,
            model_forecast[city],
            color="tab:blue",
            linewidth=1.5,
            label="VAR",
        )
        axis.plot(
            naive_forecast.index,
            naive_forecast[city],
            color="tab:gray",
            linewidth=1.2,
            linestyle="--",
            label="Naive",
        )
        axis.set_title(city)
        axis.grid(alpha=0.3)
        if position == 0:
            axis.legend(fontsize=8)

    for position in range(len(cities), len(axes)):
        axes[position].set_visible(False)

    figure.suptitle("Uji out-of-sample: 12 bulan setelah latih")
    _save(figure, path)


def plot_final_forecast(
    history: pd.DataFrame,
    forecast: pd.DataFrame,
    path: str | Path,
    history_months: int = 24,
) -> None:
    """Memplot riwayat 24 bulan terakhir dan ramalan 12 bulan ke depan."""

    cities = list(forecast.columns)
    figure, axes = plt.subplots(2, 3, figsize=(15, 8), sharex=True)
    axes = axes.ravel()

    cut = max(0, len(history) - history_months)
    history_window = history.iloc[cut:]

    for position, city in enumerate(cities):
        axis = axes[position]
        axis.plot(
            history_window.index,
            history_window[city],
            color="black",
            linewidth=1.4,
            label="Riwayat",
        )
        axis.plot(
            forecast.index,
            forecast[city],
            color="tab:blue",
            linewidth=1.8,
            label="Ramalan",
        )
        axis.set_title(city)
        axis.grid(alpha=0.3)
        if position == 0:
            axis.legend(fontsize=8)

    for position in range(len(cities), len(axes)):
        axes[position].set_visible(False)

    figure.suptitle("Ramalan 12 bulan setelah data terakhir")
    _save(figure, path)


def plot_sensitivity(sensitivity: pd.DataFrame, path: str | Path) -> None:
    """Memplot RMSE VAR dan naive terhadap ordo model."""

    figure, axis = plt.subplots(figsize=(9, 5))
    axis.plot(
        sensitivity["order"],
        sensitivity["var_rmse"],
        marker="o",
        label="VAR",
    )
    axis.plot(
        sensitivity["order"],
        sensitivity["naive_rmse"],
        marker="s",
        linestyle="--",
        label="Naive",
    )
    axis.set_xlabel("Ordo VAR")
    axis.set_ylabel("RMSE level IHK")
    axis.set_title("Sensitivitas kinerja terhadap ordo VAR (uji 12 bulan)")
    axis.grid(alpha=0.3)
    axis.legend()
    _save(figure, path)
