"""Weeks 3-4 - Risk and performance measures.

Fill in each TODO, then run:  pytest tests/test_risk.py -v
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

TRADING_DAYS = 252


# ---------- Week 3: volatility, Sharpe, drawdowns ----------

def annualised_volatility(rets, periods_per_year: int = TRADING_DAYS):
    """Sample standard deviation of returns, scaled by sqrt(periods_per_year)."""
    # TODO: rets.std() * np.sqrt(periods_per_year)
    # Why sqrt? If daily returns are independent, variance grows linearly with time,
    # so standard deviation grows with the square root of time.
    raise NotImplementedError("Week 3: implement annualised_volatility")


def rolling_volatility(rets, window: int = 60, periods_per_year: int = TRADING_DAYS):
    """Annualised volatility over a rolling window of `window` periods."""
    # TODO: rets.rolling(window).std(), annualised the same way as above.
    raise NotImplementedError("Week 3: implement rolling_volatility")


def sharpe_ratio(rets, risk_free_rate: float = 0.0, periods_per_year: int = TRADING_DAYS):
    """Annualised Sharpe ratio.

    risk_free_rate is an ANNUAL rate (e.g. 0.03 for 3%). Convert it to a per-period
    rate, subtract it from the returns, then: mean(excess) / std(excess) * sqrt(periods_per_year).
    """
    # TODO 1: rf_per_period = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    # TODO 2: excess = rets - rf_per_period
    # TODO 3: return mean / std * sqrt(periods_per_year)
    raise NotImplementedError("Week 3: implement sharpe_ratio")


def drawdown_series(simple_rets):
    """Drawdown at each date: wealth / running peak - 1 (always <= 0).

    Wealth starts at 1 before the first return, so the starting value counts as a peak.
    """
    # TODO 1: wealth = (1 + simple_rets).cumprod()
    # TODO 2: running_peak = wealth.cummax()
    #         Careful: if the very first return is negative, the true peak is the starting
    #         value 1.0, not wealth[0]. Fix with .clip(lower=1.0). (A test checks this!)
    # TODO 3: return wealth / running_peak - 1
    raise NotImplementedError("Week 3: implement drawdown_series")


def max_drawdown(simple_rets):
    """Worst (most negative) drawdown over the whole period."""
    # TODO: one line, reuse drawdown_series.
    raise NotImplementedError("Week 3: implement max_drawdown")


def normality_stats(rets: pd.DataFrame) -> pd.DataFrame:
    """Skewness, excess kurtosis and Jarque-Bera test for each column.

    Excess kurtosis = 0 for a normal distribution; > 0 means fat tails.
    A small JB p-value (< 0.05) means we reject normality.
    """
    rows = {}
    for col in rets.columns:
        x = rets[col].dropna()
        # TODO: compute, for x:
        #   "skew":            stats.skew(x)
        #   "excess_kurtosis": stats.kurtosis(x)        (already "excess": normal -> 0)
        #   "jb_stat", "jb_pvalue": from jb = stats.jarque_bera(x) -> jb.statistic, jb.pvalue
        # and store them as a dict in rows[col].
        raise NotImplementedError("Week 3: implement normality_stats")
    return pd.DataFrame(rows).T


# ---------- Week 4: CAPM ----------

def capm_regression(
    asset_rets: pd.DataFrame,
    market_rets: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = TRADING_DAYS,
) -> pd.DataFrame:
    """Regress each asset's excess returns on the market's excess returns.

    (R_i - R_f) = alpha + beta * (R_m - R_f) + error

    Returns one row per asset with: beta, alpha_annual, alpha_tstat, r_squared.
    """
    import statsmodels.api as sm

    rf_per_period = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    rows = {}
    for col in asset_rets.columns:
        # Line up the asset and market on the same dates and drop missing values
        df = pd.concat([asset_rets[col], market_rets], axis=1, keys=["asset", "market"]).dropna()
        # TODO 1: y = asset excess return;  X = sm.add_constant(market excess return)
        # TODO 2: model = sm.OLS(y, X).fit()
        # TODO 3: rows[col] = {
        #             "beta":         model.params.iloc[1],
        #             "alpha_annual": model.params.iloc[0] * periods_per_year,
        #             "alpha_tstat":  model.tvalues.iloc[0],
        #             "r_squared":    model.rsquared,
        #         }
        # Bonus: print(model.summary()) once and read every line of it.
        raise NotImplementedError("Week 4: implement capm_regression")
    return pd.DataFrame(rows).T


def summary_table(simple_rets: pd.DataFrame, risk_free_rate: float = 0.0,
                  periods_per_year: int = TRADING_DAYS) -> pd.DataFrame:
    """One row per asset with the key statistics. Uses functions from returns.py too."""
    from toolkit.returns import annualised_return

    # TODO: return a DataFrame with columns (in this order):
    #   "ann_return"   -> annualised_return(...)
    #   "ann_vol"      -> annualised_volatility(...)
    #   "sharpe"       -> sharpe_ratio(...)
    #   "max_drawdown" -> max_drawdown(...)
    # Each function already returns a Series indexed by ticker, so pd.DataFrame({...}) just works.
    raise NotImplementedError("Week 4: implement summary_table")
