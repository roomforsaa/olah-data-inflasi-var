"""Uji pemuatan data perubahan inflasi."""

from pathlib import Path

import pandas as pd
import pytest

from inflation_var.data import load_changes

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "inflation_changes.csv"
)


def test_load_changes_shape_and_dates():
    frame = load_changes(DATA_PATH)
    assert frame.shape == (146, 6)
    assert frame.index.min() == pd.Timestamp("2014-01-01")
    assert frame.index.max() == pd.Timestamp("2026-02-01")
    assert frame.index.freq is not None
    assert not frame.isna().any().any()


def test_load_changes_requires_datetime_column(tmp_path: Path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"Cilacap": [1.0, 2.0]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="datetime"):
        load_changes(path)


def test_load_changes_rejects_non_numeric_values(tmp_path: Path):
    path = tmp_path / "bad.csv"
    pd.DataFrame(
        {"datetime": ["2014-01-01", "2014-02-01"], "Cilacap": ["a", 2.0]}
    ).to_csv(path, index=False)
    with pytest.raises(ValueError, match="angka"):
        load_changes(path)
