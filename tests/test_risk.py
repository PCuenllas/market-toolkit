"""Tests for toolkit.risk: volatility, Sharpe, drawdowns, normality and CAPM."""

import numpy as np
import pandas as pd
import pytest

from toolkit import risk


@pytest.fixture
def rng():
    return np.random.default_rng(42)


@pytest.fixture
def rets(rng):
    idx = pd.bdate_range("2020-01-01", periods=1000)
    return pd.DataFrame(
        {"A": rng.normal(0.0005, 0.01, 1000), "B": rng.normal(0.0002, 0.02, 1000)}, index=idx
    )


def test_annualised_volatility(rets):
    expected = rets["A"].std(ddof=1) * np.sqrt(252)
    np.testing.assert_allclose(risk.annualised_volatility(rets)["A"], expected)


def test_rolling_volatility_shape(rets):
    rv = risk.rolling_volatility(rets, window=60)
    assert rv.shape == rets.shape
    assert rv["A"].iloc[:59].isna().all(), "First 59 values should be NaN (window not full)"
    np.testing.assert_allclose(rv["A"].iloc[59], rets["A"].iloc[:60].std() * np.sqrt(252))


def test_sharpe_zero_rf(rets):
    a = rets["A"]
    expected = a.mean() / a.std() * np.sqrt(252)
    np.testing.assert_allclose(risk.sharpe_ratio(a), expected)


def test_sharpe_with_rf_is_lower(rets):
    a = rets["A"]
    assert risk.sharpe_ratio(a, risk_free_rate=0.03) < risk.sharpe_ratio(a, risk_free_rate=0.0)


def test_max_drawdown_simple():
    # Prices: 100 -> 120 -> 60 -> 130. Peak 120, trough 60 -> -50%
    r = pd.Series([0.20, -0.50, 130 / 60 - 1])
    np.testing.assert_allclose(risk.max_drawdown(r), -0.50)


def test_drawdown_counts_starting_value_as_peak():
    # Lose 10% on day 1: drawdown from the starting value must be -10%
    r = pd.Series([-0.10, 0.0])
    np.testing.assert_allclose(risk.max_drawdown(r), -0.10)


def test_drawdown_never_positive(rets):
    assert (risk.drawdown_series(rets) <= 1e-12).all().all()


def test_normality_detects_fat_tails(rng):
    df = pd.DataFrame({
        "normal": rng.normal(0, 1, 5000),
        "fat": rng.standard_t(df=3, size=5000),
    })
    s = risk.normality_stats(df)
    assert abs(s.loc["normal", "excess_kurtosis"]) < 0.3
    assert s.loc["fat", "excess_kurtosis"] > 2
    assert s.loc["fat", "jb_pvalue"] < 0.01


def test_capm_recovers_beta(rng):
    idx = pd.bdate_range("2020-01-01", periods=2000)
    market = pd.Series(rng.normal(0.0004, 0.01, 2000), index=idx)
    assets = pd.DataFrame({
        "high_beta": 0.0001 + 1.5 * market + rng.normal(0, 0.005, 2000),
        "low_beta": 0.5 * market + rng.normal(0, 0.005, 2000),
    }, index=idx)
    out = risk.capm_regression(assets, market)
    np.testing.assert_allclose(out.loc["high_beta", "beta"], 1.5, atol=0.05)
    np.testing.assert_allclose(out.loc["low_beta", "beta"], 0.5, atol=0.05)
    assert 0 < out.loc["high_beta", "r_squared"] <= 1


def test_summary_table(rets):
    t = risk.summary_table(rets)
    assert list(t.columns) == ["ann_return", "ann_vol", "sharpe", "max_drawdown"]
    assert list(t.index) == ["A", "B"]
