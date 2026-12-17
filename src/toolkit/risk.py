"""Risk and performance measures"""

import numpy as np
import pandas as pd
from scipy import stats

TRADING_DAYS = 252


# Volatility, Sharpe, drawdowns

def annualised_volatility(rets, periods_per_year: int = TRADING_DAYS):
    """Sample standard deviation of returns, scaled by sqrt(periods_per_year)."""
    return rets.std()*np.sqrt(periods_per_year)
    

def rolling_volatility(rets, window: int = 60, periods_per_year: int = TRADING_DAYS):
    """Annualised volatility over a rolling window of `window` periods."""
    return rets.rolling(window).std()*np.sqrt(periods_per_year)


def sharpe_ratio(rets, risk_free_rate: float = 0.0, periods_per_year: int = TRADING_DAYS):
    """Annualised Sharpe ratio"""
    #risk_free_rate is an ANNUAL rate, so it converts it to a per-period rate
    rf_per_period = (1 + risk_free_rate) ** (1/periods_per_year) - 1
    excess = rets - rf_per_period
    return (excess.mean() / excess.std()) * np.sqrt(periods_per_year)
    

def drawdown_series(simple_rets):
    """Drawdown at each date: wealth / running peak - 1 (always <= 0)"""
    wealth = (1 + simple_rets).cumprod()
    running_peak = wealth.cummax().clip(lower=1.0) 
    return wealth/running_peak -1


def max_drawdown(simple_rets):
    """Worst drawdown over the whole period"""
    return drawdown_series(simple_rets).min()


def normality_stats(rets: pd.DataFrame) -> pd.DataFrame:
    """Skewness, excess kurtosis and Jarque-Bera test for each column.

    Excess kurtosis = 0 for a normal distribution; > 0 means fat tails.
    A small JB p-value (< 0.05) means we reject normality"""
    rows = {}
    for col in rets.columns:
        x = rets[col].dropna()
        jb = stats.jarque_bera(x)
        rows[col]={
            "skew":stats.skew(x),
            "excess_kurtosis":stats.kurtosis(x),
            "jb_stat": jb.statistic,
            "jb_pvalue": jb.pvalue
        }
    return pd.DataFrame(rows).T


# CAPM
def capm_regression(
    asset_rets: pd.DataFrame,
    market_rets: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: float = TRADING_DAYS,
    robust: bool = True,
) -> pd.DataFrame:
    """Regress each asset's excess returns on the market's excess returns.

    (R_i - R_f) = alpha + beta * (R_m - R_f) + error

    With robust=True (default), t-stats use Newey-West (HAC) standard errors, which allow for
    heteroskedasticity (volatility clustering) and autocorrelation. Lag length follows the
    Newey-West rule of thumb: floor(4 * (n / 100) ** (2 / 9)). robust=False gives plain OLS errors.

    Returns one row per asset with: beta, alpha_annual, alpha_tstat, r_squared"""
    import statsmodels.api as sm

    rf_per_period = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    rows = {}
    for col in asset_rets.columns:
        #Lines up the asset and market on the same dates and drop missing values
        df = pd.concat([asset_rets[col], market_rets], axis=1, keys=["asset", "market"]).dropna()
        y = df["asset"] - rf_per_period
        X = sm.add_constant(df["market"] - rf_per_period)
        if robust:
            maxlags = int(4 * (len(df) / 100) ** (2 / 9))
            model = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": maxlags})
        else:
            model = sm.OLS(y, X).fit()
        rows[col] = {
            "beta": model.params.iloc[1],
            "alpha_annual": model.params.iloc[0] * periods_per_year,
            "alpha_tstat": model.tvalues.iloc[0],
            "r_squared": model.rsquared,
        }
    return pd.DataFrame(rows).T


def summary_table(simple_rets: pd.DataFrame, risk_free_rate: float = 0.0,
                  periods_per_year: float = TRADING_DAYS) -> pd.DataFrame:
    """One row per asset with the key statistics"""
    from toolkit.returns import annualised_return
    return pd.DataFrame({
        "ann_return": annualised_return(simple_rets, periods_per_year),
        "ann_vol": annualised_volatility(simple_rets, periods_per_year),
        "sharpe": sharpe_ratio(simple_rets, risk_free_rate, periods_per_year),
        "max_drawdown": max_drawdown(simple_rets),
    })