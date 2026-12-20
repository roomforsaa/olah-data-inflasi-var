"""Uji metrik dan skor keahlian."""

import numpy as np
import pandas as pd
import pytest

from inflation_var.evaluation import metrics_by_city, regression_metrics, skill_score


def test_regression_metrics_known_values():
    metrics = regression_metrics([1.0, 2.0, 3.0], [1.0, 2.0, 4.0])

    assert metrics["n"] == 3
    assert metrics["mae"] == pytest.approx(1 / 3)
    assert metrics["rmse"] == pytest.approx(np.sqrt(1 / 3))
    assert metrics["r2"] == pytest.approx(0.5)
    assert metrics["mean_bias"] == pytest.approx(1 / 3)


def test_metrics_by_city_includes_overall():
    actual = pd.DataFrame(
        {"A": [1.0, 2.0, 3.0], "B": [4.0, 5.0, 6.0]},
        index=pd.date_range("2020-01-01", periods=3, freq="MS"),
    )
    pred = actual + 1.0

    frame = metrics_by_city(actual, pred)

    assert set(frame["city"]) == {"A", "B", "ALL"}
    assert len(frame) == 3
    assert frame.loc[frame["city"] == "ALL", "n"].iloc[0] == 6


def test_skill_score():
    assert skill_score(1.0, 2.0) == pytest.approx(0.5)
    assert skill_score(2.0, 2.0) == pytest.approx(0.0)
    assert skill_score(3.0, 2.0) == pytest.approx(-0.5)


def test_skill_score_rejects_zero_naive_rmse():
    with pytest.raises(ValueError):
        skill_score(1.0, 0.0)
