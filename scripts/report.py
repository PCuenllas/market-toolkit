"""Build the full report: summary, normality and CAPM tables plus charts.

    python scripts/report.py --download   # first time: download data into SQLite
    python scripts/report.py              # later runs: use the saved database

Outputs: tables printed to the terminal, plus CSVs and charts in reports/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save charts to files without opening windows

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from toolkit import data, plots, returns, risk  # noqa: E402

# Edit these to analyse whatever you like
TICKERS = ["SAN.MC", "BBVA.MC", "ITX.MC", "IBE.MC", "TEF.MC", "REP.MC"]
MARKET = "^IBEX"
START = "2018-01-01"
RISK_FREE = 0.02  # annual; roughly a short-term euro rate, adjust as you see fit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="download fresh data first")
    parser.add_argument("--db", default=str(data.DEFAULT_DB))
    args = parser.parse_args()

    if args.download:
        prices = data.download_prices(TICKERS + [MARKET], start=START)
        n = data.save_prices(prices, db_path=args.db)
        print(f"Saved {n} rows to {args.db}")

    prices = data.load_prices(db_path=args.db, start=START)

    # Forward-fill short gaps (missing days, holidays on one market) so the price move across a
    # gap is kept instead of lost; limit=5 stops long suspensions being filled with stale prices.
    gaps = int(prices.isna().sum().sum())
    prices = prices.ffill(limit=5)
    print(f"Forward-filled {gaps - int(prices.isna().sum().sum())} missing prices")

    # Annualise on calendar time: observed trading days per year over the sample, not an assumed 252.
    ppy = returns.periods_per_year(prices.index)
    print(f"{ppy:.1f} trading days per calendar year")

    stocks, market = prices[TICKERS], prices[MARKET]

    rets = returns.simple_returns(prices)
    stock_rets, market_rets = rets[TICKERS], rets[MARKET]

    out = ROOT / "reports"
    out.mkdir(exist_ok=True)

    summary = risk.summary_table(rets, risk_free_rate=RISK_FREE, periods_per_year=ppy)
    normality = risk.normality_stats(rets)
    capm = risk.capm_regression(stock_rets, market_rets, risk_free_rate=RISK_FREE,
                                periods_per_year=ppy)  # Newey-West robust t-stats by default

    for name, table in [("summary", summary), ("normality", normality), ("capm", capm)]:
        print(f"\n=== {name.upper()} ===")
        print(table.round(3).to_string())
        table.to_csv(out / f"{name}.csv")

    figures = {
        "prices": plots.plot_normalised_prices(prices),
        "correlation": plots.plot_correlation_heatmap(stock_rets),
        "rolling_vol": plots.plot_series(risk.rolling_volatility(rets, 60, ppy),
                                         "60-day rolling volatility (annualised)"),
        "drawdowns": plots.plot_series(risk.drawdown_series(rets), "Drawdowns"),
        "histogram": plots.plot_return_histogram(stock_rets[TICKERS[0]]),
        "qq": plots.plot_qq(stock_rets[TICKERS[0]]),
    }
    for name, fig in figures.items():
        fig.savefig(out / f"{name}.png", dpi=120)

    print(f"\nCharts and CSVs saved in {out}")


if __name__ == "__main__":
    main()
