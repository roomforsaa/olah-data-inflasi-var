"""Alur eksekusi eksperimen proyeksi IHK dengan VAR."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import Config
from .data import load_changes
from .evaluation import metrics_by_city, regression_metrics, skill_score
from .models import (
    fit_var,
    forecast_rates,
    naive_rate_forecast,
    rates_to_levels,
    select_lag_order,
)
from .preprocessing import build_ihk, last_level_before, split_train_holdout
from .visualization import (
    plot_final_forecast,
    plot_holdout,
    plot_ihk_levels,
    plot_sensitivity,
)


def _validate_cities(rates: pd.DataFrame, cities: tuple) -> None:
    missing = [city for city in cities if city not in rates.columns]
    if missing:
        raise ValueError(f"Kota tidak ditemukan dalam data: {missing}")


def _with_model_target(
    metrics: pd.DataFrame,
    model: str,
    target: str,
) -> pd.DataFrame:
    frame = metrics.copy()
    frame.insert(0, "model", model)
    frame.insert(1, "target", target)
    return frame


def run_experiment(
    data_path: str | Path,
    output_dir: str | Path | None = None,
    config: Config | None = None,
) -> dict:
    """Menjalankan evaluasi out-of-sample dan ramalan 12 bulan terakhir.

    Prosedur:
    1. Membaca perubahan inflasi bulanan dan membangun level IHK.
    2. Membagi data menjadi latih (``train_end``) dan uji 12 bulan berikutnya.
    3. Seleksi ordo VAR pada data latih menggunakan kriteria informasi.
    4. Melatih VAR, meramal 12 bulan, dan mengubahnya menjadi level IHK.
    5. Membandingkan dengan naive random walk pada level dan perubahan.
    6. Melatih ulang pada seluruh data dan meramal 12 bulan setelah data terakhir.
    """

    config = config or Config()
    output_dir = Path(output_dir or config.output_dir)
    figure_dir = output_dir / "figures"
    table_dir = output_dir / "tables"
    figure_dir.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)

    rates = load_changes(config.data_path)
    _validate_cities(rates, config.cities)
    rates = rates.loc[:, config.cities]

    ihk = build_ihk(rates)
    train_end = pd.Timestamp(config.train_end)
    train, holdout = split_train_holdout(rates, train_end, config.horizon)
    holdout_ihk = ihk.loc[holdout.index]
    last_level = last_level_before(ihk, train_end)

    order, order_summary, order_info = select_lag_order(
        train,
        max_lags=config.max_lags,
        min_lags=config.min_lags,
        rule=config.selection_rule,
    )
    (table_dir / "order_selection.txt").write_text(order_summary, encoding="utf-8")
    (table_dir / "order_selection_note.txt").write_text(
        "Ordo terpilih: "
        f"{order} (aturan={config.selection_rule})\n"
        f"Ordo AIC={order_info['aic_order']}, "
        f"BIC={order_info['bic_order']}, "
        f"lag maksimum yang diuji={order_info['max_lags_used']}.\n"
        "Jika BIC memilih 0, dipakai min_lags karena VAR(0) bukan model "
        "autoregresi multivariat.\n",
        encoding="utf-8",
    )

    var_result = fit_var(train, order)
    var_rates = forecast_rates(
        var_result,
        train.iloc[-order:],
        config.horizon,
    )
    var_levels = rates_to_levels(last_level, var_rates)

    naive_rates = naive_rate_forecast(train.iloc[-1].to_numpy(), config.horizon)
    naive_levels = rates_to_levels(last_level, naive_rates)

    var_pred = pd.DataFrame(
        var_levels, index=holdout.index, columns=config.cities
    )
    naive_pred = pd.DataFrame(
        naive_levels, index=holdout.index, columns=config.cities
    )
    var_rate_pred = pd.DataFrame(
        var_rates, index=holdout.index, columns=config.cities
    )
    naive_rate_pred = pd.DataFrame(
        naive_rates, index=holdout.index, columns=config.cities
    )

    metrics_levels = pd.concat(
        [
            _with_model_target(
                metrics_by_city(holdout_ihk, var_pred), "VAR", "ihk_level"
            ),
            _with_model_target(
                metrics_by_city(holdout_ihk, naive_pred), "Naive", "ihk_level"
            ),
        ],
        ignore_index=True,
    )
    metrics_rates = pd.concat(
        [
            _with_model_target(
                metrics_by_city(holdout, var_rate_pred), "VAR", "inflation_rate"
            ),
            _with_model_target(
                metrics_by_city(holdout, naive_rate_pred), "Naive", "inflation_rate"
            ),
        ],
        ignore_index=True,
    )
    metrics = pd.concat([metrics_levels, metrics_rates], ignore_index=True)
    metrics.to_csv(table_dir / "metrik_holdout.csv", index=False)

    var_all = metrics_levels[
        (metrics_levels["model"] == "VAR") & (metrics_levels["city"] == "ALL")
    ].iloc[0]
    naive_all = metrics_levels[
        (metrics_levels["model"] == "Naive") & (metrics_levels["city"] == "ALL")
    ].iloc[0]
    skill_level = skill_score(float(var_all["rmse"]), float(naive_all["rmse"]))

    summary = pd.DataFrame(
        [
            {
                "model": "VAR",
                "target": "ihk_level",
                "mae": var_all["mae"],
                "rmse": var_all["rmse"],
                "mape": var_all["mape"],
                "skill_vs_naive": skill_level,
            },
            {
                "model": "Naive",
                "target": "ihk_level",
                "mae": naive_all["mae"],
                "rmse": naive_all["rmse"],
                "mape": naive_all["mape"],
                "skill_vs_naive": 0.0,
            },
        ]
    )
    summary.to_csv(table_dir / "metrik_summary.csv", index=False)

    var_city = metrics_levels[
        (metrics_levels["model"] == "VAR") & (metrics_levels["city"] != "ALL")
    ][["city", "mae", "rmse", "mape"]].rename(
        columns={"mae": "var_mae", "rmse": "var_rmse", "mape": "var_mape"}
    )
    naive_city = metrics_levels[
        (metrics_levels["model"] == "Naive") & (metrics_levels["city"] != "ALL")
    ][["city", "mae", "rmse", "mape"]].rename(
        columns={"mae": "naive_mae", "rmse": "naive_rmse", "mape": "naive_mape"}
    )
    per_city = var_city.merge(naive_city, on="city", how="left")
    per_city["skill"] = 1.0 - per_city["var_rmse"] / per_city["naive_rmse"]
    per_city.to_csv(table_dir / "metrik_per_kota.csv", index=False)

    max_p = min(
        config.max_lags,
        max(1, len(train) // (2 * train.shape[1])),
    )
    candidates = [
        candidate
        for candidate in (1, 2, 3, 6, 12)
        if 1 <= candidate <= max_p
    ]
    sensitivity_rows = []
    for candidate in candidates:
        candidate_result = fit_var(train, candidate)
        candidate_rates = forecast_rates(
            candidate_result,
            train.iloc[-candidate:],
            config.horizon,
        )
        candidate_levels = rates_to_levels(last_level, candidate_rates)
        candidate_metrics = regression_metrics(
            holdout_ihk.to_numpy(dtype=float).ravel(),
            candidate_levels.ravel(),
        )
        naive_metrics = regression_metrics(
            holdout_ihk.to_numpy(dtype=float).ravel(),
            naive_levels.ravel(),
        )
        sensitivity_rows.append(
            {
                "order": candidate,
                "var_mae": candidate_metrics["mae"],
                "var_rmse": candidate_metrics["rmse"],
                "naive_mae": naive_metrics["mae"],
                "naive_rmse": naive_metrics["rmse"],
                "skill": skill_score(
                    candidate_metrics["rmse"], naive_metrics["rmse"]
                ),
            }
        )
    sensitivity = pd.DataFrame.from_records(sensitivity_rows)
    sensitivity.to_csv(table_dir / "sensitivity_order.csv", index=False)

    holdout_frame = pd.DataFrame(
        {
            "date": np.repeat(holdout.index, len(config.cities)),
            "city": np.tile(config.cities, len(holdout)),
            "actual": holdout_ihk.to_numpy(dtype=float).ravel(),
            "var_forecast": var_pred.to_numpy(dtype=float).ravel(),
            "naive_forecast": naive_pred.to_numpy(dtype=float).ravel(),
        }
    )
    holdout_frame.to_csv(table_dir / "forecasts_holdout.csv", index=False)

    final_result = fit_var(rates, order)
    final_rates = forecast_rates(
        final_result,
        rates.iloc[-order:],
        config.horizon,
    )
    final_start = rates.index[-1] + pd.offsets.MonthBegin(1)
    final_index = pd.date_range(
        final_start, periods=config.horizon, freq="MS"
    )
    final_levels = rates_to_levels(ihk.iloc[-1], final_rates)
    final_forecast = pd.DataFrame(
        final_levels, index=final_index, columns=config.cities
    )
    final_forecast.to_csv(table_dir / "forecast_terakhir.csv")

    plot_ihk_levels(ihk, figure_dir / "01_ihk_levels.png")
    plot_holdout(
        holdout_ihk,
        var_pred,
        naive_pred,
        figure_dir / "02_holdout_actual_vs_forecast.png",
    )
    plot_final_forecast(
        ihk,
        final_forecast,
        figure_dir / "03_forecast_terakhir.png",
    )
    plot_sensitivity(sensitivity, figure_dir / "04_sensitivity_order.png")

    return {
        "summary": summary,
        "per_city": per_city,
        "sensitivity": sensitivity,
        "forecast": final_forecast,
        "order": order,
        "order_info": order_info,
        "output_dir": output_dir,
    }
