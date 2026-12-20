"""Uji pembentukan IHK dan pembagian data."""

from pathlib import Path

import pandas as pd
import pytest

from inflation_var.data import load_changes
from inflation_var.preprocessing import (
    build_ihk,
    last_level_before,
    split_train_holdout,
)

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "raw"
    / "inflation_changes.csv"
)


def test_build_ihk_base_and_compounding():
    rates = pd.DataFrame(
        {"A": [0.0, 10.0, -5.0]},
        index=pd.date_range("2014-01-01", periods=3, freq="MS"),
    )
    ihk = build_ihk(rates)

    assert ihk.iloc[0, 0] == pytest.approx(100.0)
    assert ihk.iloc[1, 0] == pytest.approx(100.0 * 1.10)
    assert ihk.iloc[2, 0] == pytest.approx(100.0 * 1.10 * 0.95)


def test_split_train_holdout_real_data():
    rates = load_changes(DATA_PATH)
    train, holdout = split_train_holdout(rates, "2022-12-01", 12)

    assert len(train) == 108
    assert len(holdout) == 12
    assert train.index.max() == pd.Timestamp("2022-12-01")
    assert holdout.index[0] == pd.Timestamp("2023-01-01")
    assert holdout.index[-1] == pd.Timestamp("2023-12-01")


def test_last_level_before_train_end():
    rates = load_changes(DATA_PATH)
    ihk = build_ihk(rates)
    last = last_level_before(ihk, "2022-12-01")

    assert last["Cilacap"] == pytest.approx(
        ihk.loc[:"2022-12-01"].iloc[-1]["Cilacap"]
    )
    assert last.index[0] == "Cilacap"


def test_split_requires_full_holdout():
    rates = load_changes(DATA_PATH).iloc[:118]
    with pytest.raises(ValueError, match="Data uji"):
        split_train_holdout(rates, "2022-12-01", 12)
