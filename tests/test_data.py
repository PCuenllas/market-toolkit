"""Tests for toolkit.data: SQLite save/load round trip and filtering (offline, no internet needed)."""

import numpy as np
import pandas as pd

from toolkit import data


def make_prices():
    idx = pd.bdate_range("2024-01-01", periods=5)
    return pd.DataFrame(
        {"AAA": [10.0, 11, 12, 13, 14], "BBB": [20.0, np.nan, 22, 23, 24]}, index=idx
    )


def test_save_and_load_roundtrip(tmp_path):
    db = tmp_path / "test.db"
    prices = make_prices()
    n = data.save_prices(prices, db_path=db)
    assert n == 9, "Missing values (NaN) should not be stored"

    loaded = data.load_prices(db_path=db)
    pd.testing.assert_frame_equal(loaded, prices, check_freq=False)


def test_load_filters(tmp_path):
    db = tmp_path / "test.db"
    data.save_prices(make_prices(), db_path=db)

    only_a = data.load_prices(db_path=db, tickers=["AAA"])
    assert list(only_a.columns) == ["AAA"]

    window = data.load_prices(db_path=db, start="2024-01-02", end="2024-01-04")
    assert len(window) == 3
