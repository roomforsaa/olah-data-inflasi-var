"""Uji alur eksekusi end-to-end pada data sintetis."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from inflation_var.config import Config
from inflation_var.pipeline import run_experiment


def synthetic_frame(rows: int = 120, seed: int = 3) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    values = np.zeros((rows, 3))
    for position in range(1, rows):
        values[position] = 0.2 + 0.7 * values[position - 1] + rng.normal(
            0, 0.3, 3
        )

    dates = pd.date_range("2015-01-01", periods=rows, freq="MS")
    frame = pd.DataFrame(values, index=dates, columns=["A", "B", "C"])
    frame.index.name = "datetime"
    return frame.reset_index()


def test_run_experiment_writes_expected_outputs(tmp_path: Path) -> None:
    data = synthetic_frame()
    data_path = tmp_path / "inflation.csv"
    data.to_csv(data_path, index=False)

    output = tmp_path / "results"
    config = Config(
        data_path=data_path,
        output_dir=output,
        cities=("A", "B", "C"),
        train_end="2021-12-01",
        horizon=12,
        max_lags=6,
        selection_rule="bic",
    )

    result = run_experiment(data_path, output, config=config)

    assert result["order"] >= 1
    assert len(result["summary"]) == 2
    assert set(result["summary"]["model"]) == {"VAR", "Naive"}
    assert result["forecast"].shape == (12, 3)
    assert result["forecast"].index[0] == pd.Timestamp("2025-01-01")
    assert len(result["sensitivity"]) >= 2

    assert (output / "tables" / "metrik_summary.csv").exists()
    assert (output / "tables" / "metrik_per_kota.csv").exists()
    assert (output / "tables" / "forecasts_holdout.csv").exists()
    assert (output / "tables" / "forecast_terakhir.csv").exists()
    assert (output / "tables" / "sensitivity_order.csv").exists()
    assert (output / "tables" / "order_selection.txt").exists()
    assert (output / "figures" / "01_ihk_levels.png").exists()
    assert (output / "figures" / "02_holdout_actual_vs_forecast.png").exists()
    assert (output / "figures" / "03_forecast_terakhir.png").exists()
    assert (output / "figures" / "04_sensitivity_order.png").exists()


def test_run_experiment_rejects_missing_city(tmp_path: Path) -> None:
    data = synthetic_frame()
    data_path = tmp_path / "inflation.csv"
    data.to_csv(data_path, index=False)

    config = Config(
        data_path=data_path,
        output_dir=tmp_path / "results",
        cities=("A", "B", "Missing"),
        train_end="2021-12-01",
        horizon=12,
        max_lags=6,
    )

    with pytest.raises(ValueError, match="Kota tidak ditemukan"):
        run_experiment(data_path, tmp_path / "results", config=config)
