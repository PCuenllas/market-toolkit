"""Week 2 - Return calculations.

Every function should work on both a Series (one asset) and a DataFrame (many assets).
pandas operations like .pct_change(), .shift(), .prod(), .cumprod() already do this for you.

Fill in each TODO, then run:  pytest tests/test_returns.py -v
"""

from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def simple_returns(prices: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    """R_t = P_t / P_{t-1} - 1. Drops the first (empty) row."""
    # TODO: use prices.pct_change(fill_method=None), then drop the first row with .iloc[1:]
    raise NotImplementedError("Week 2: implement simple_returns")


def log_returns(prices: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    """r_t = ln(P_t / P_{t-1}). Drops the first (empty) row."""
    # TODO: np.log of prices divided by prices.shift(1), then drop the first row.
    raise NotImplementedError("Week 2: implement log_returns")


def log_to_simple(log_rets):
    """Convert log returns to simple returns: R = e^r - 1."""
    # TODO: one line. np.expm1(x) computes e^x - 1 accurately for small x.
    raise NotImplementedError("Week 2: implement log_to_simple")


def cumulative_returns(simple_rets: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    """Total return from the start up to each date: prod(1 + R) - 1."""
    # TODO: (1 + R).cumprod() - 1
    # Think: why can't you just add up simple returns? (+10% then -10% is not 0%)
    raise NotImplementedError("Week 2: implement cumulative_returns")


def annualised_return(simple_rets: pd.DataFrame | pd.Series, periods_per_year: int = TRADING_DAYS):
    """Compound annual growth rate (CAGR) from per-period simple returns.

    (prod(1 + R)) ** (periods_per_year / n) - 1, where n = number of returns.
    """
    # TODO: n = simple_rets.count()  (counts non-NaN values per column)
    #       growth = (1 + simple_rets).prod()
    #       return growth ** (periods_per_year / n) - 1
    raise NotImplementedError("Week 2: implement annualised_return")


def period_returns(prices: pd.DataFrame | pd.Series, freq: str = "ME") -> pd.DataFrame | pd.Series:
    """Returns over calendar periods, e.g. freq="ME" (month end), "YE" (year end), "W" (weekly).

    Take the last price in each period, then compute simple returns between periods.
    """
    # TODO: prices.resample(freq).last(), then simple returns of that (drop the first row).
    raise NotImplementedError("Week 2: implement period_returns")
