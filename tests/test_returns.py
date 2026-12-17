"""Tests for toolkit.returns: simple, log, cumulative, annualised and period returns."""

import numpy as np
import pandas as pd
import pytest

from toolkit import returns


@pytest.fixture
def prices():
    idx = pd.date_range("2024-01-01", periods=3, freq="D")
    return pd.DataFrame({"A": [100.0, 110.0, 99.0], "B": [50.0, 50.0, 55.0]}, index=idx)


def test_simple_returns(prices):
    r = returns.simple_returns(prices)
    assert len(r) == 2, "The first row (no previous price) should be dropped"
    np.testing.assert_allclose(r["A"].values, [0.10, -0.10])
    np.testing.assert_allclose(r["B"].values, [0.0, 0.10])


def test_log_returns_add_up(prices):
    r = returns.log_returns(prices)
    assert len(r) == 2
    # Key property: log returns add up over time
    np.testing.assert_allclose(r["A"].sum(), np.log(99 / 100))


def test_log_to_simple_roundtrip(prices):
    back = returns.log_to_simple(returns.log_returns(prices))
    pd.testing.assert_frame_equal(back, returns.simple_returns(prices))


def test_cumulative_returns(prices):
    c = returns.cumulative_returns(returns.simple_returns(prices))
    np.testing.assert_allclose(c["A"].values, [0.10, 1.10 * 0.90 - 1])  # +10% then -10% = -1%


def test_annualised_return_constant():
    idx = pd.bdate_range("2024-01-01", periods=252)
    r = pd.Series(0.001, index=idx)
    np.testing.assert_allclose(returns.annualised_return(r), 1.001**252 - 1)


def test_annualised_return_two_years():
    idx = pd.bdate_range("2024-01-01", periods=504)
    r = pd.Series(0.0005, index=idx)
    # Two years of data -> annual rate is the per-year compound rate, not the total
    np.testing.assert_allclose(returns.annualised_return(r), 1.0005**252 - 1)


def test_period_returns_monthly():
    idx = pd.date_range("2024-01-01", "2024-03-31", freq="D")
    p = pd.Series(np.linspace(100, 130, len(idx)), index=idx, name="A")
    m = returns.period_returns(p, freq="ME")
    assert len(m) == 2  # Feb and Mar (Jan has no previous month)
    jan_end, feb_end, mar_end = p["2024-01-31"], p["2024-02-29"], p["2024-03-31"]
    np.testing.assert_allclose(m.values, [feb_end / jan_end - 1, mar_end / feb_end - 1])
