"""Week 1 - Download, store and load price data.

Fill in each TODO, then run:  pytest tests/test_data.py -v
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

# <project root>/data/prices.db
DEFAULT_DB = Path(__file__).resolve().parents[2] / "data" / "prices.db"


def download_prices(tickers: list[str], start: str, end: str | None = None) -> pd.DataFrame:
    """Download daily adjusted close prices from Yahoo Finance.

    Returns a DataFrame: index = dates, one column per ticker.
    """
    import yfinance as yf  # imported here so the rest of the package works offline

    # TODO 1: call yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    #         and keep only the "Close" prices.
    #         auto_adjust=True adjusts for dividends and splits - why does that matter for returns?
    # TODO 2: if the result is a Series (single ticker), turn it into a DataFrame
    #         with prices.to_frame(name=tickers[0]).
    # TODO 3: clean up: make the index timezone-free (pd.to_datetime(...).tz_localize(None)),
    #         set prices.columns.name = None, drop rows where every value is NaN, sort by date.
    raise NotImplementedError("Week 1: implement download_prices")


def save_prices(prices: pd.DataFrame, db_path: str | Path = DEFAULT_DB, table: str = "prices") -> int:
    """Save a wide price table to SQLite in long format (date, ticker, close).

    Replaces the table if it already exists. Returns the number of rows written.

    Wide format (what pandas likes):      Long format (what databases like):
        date        SAN.MC  BBVA.MC           date        ticker   close
        2024-01-02  3.80    8.30              2024-01-02  SAN.MC   3.80
        2024-01-03  3.85    8.25              2024-01-02  BBVA.MC  8.30
                                              ...
    """
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # TODO 1: convert wide -> long. Hint: prices.rename_axis("date").reset_index(),
    #         then .melt(id_vars="date", var_name="ticker", value_name="close").
    # TODO 2: drop rows where close is NaN (.dropna(subset=["close"])).
    # TODO 3: store dates as text "YYYY-MM-DD" (pd.to_datetime(...).dt.strftime("%Y-%m-%d")).
    # TODO 4: write it:
    #         with closing(sqlite3.connect(db_path)) as conn:
    #             long.to_sql(table, conn, if_exists="replace", index=False)
    #             conn.commit()
    # TODO 5: return the number of rows written.
    raise NotImplementedError("Week 1: implement save_prices")


def load_prices(
    db_path: str | Path = DEFAULT_DB,
    tickers: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    table: str = "prices",
) -> pd.DataFrame:
    """Load prices from SQLite and return them in wide format (dates x tickers)."""
    query = f"SELECT date, ticker, close FROM {table} WHERE 1=1"
    params: list = []

    # TODO 1: build the WHERE clause with "?" placeholders (never paste values into SQL strings):
    #         - tickers: " AND ticker IN (?, ?, ...)"  -> one "?" per ticker
    #         - start:   " AND date >= ?"
    #         - end:     " AND date <= ?"
    #         and append the matching values to params.
    # TODO 2: run it: with closing(sqlite3.connect(db_path)) as conn:
    #                     long = pd.read_sql_query(query, conn, params=params)
    # TODO 3: convert "date" to datetime, then long -> wide with
    #         long.pivot(index="date", columns="ticker", values="close").sort_index()
    # TODO 4: set prices.columns.name = None and prices.index.name = None, and return.
    raise NotImplementedError("Week 1: implement load_prices")
