# market-toolkit

A small Python toolkit that downloads daily prices from Yahoo Finance, stores them in a SQLite
database, and measures return and risk: annualised return and volatility, Sharpe ratio,
drawdowns, fat tails and CAPM beta. I used it to analyse six large Spanish stocks against the
IBEX 35 from January 2018 to December 2026.

## Installation and usage

Requires Python 3.10+.

```bash
git clone https://github.com/PCuenllas/market-toolkit.git
cd market-toolkit
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the tests (19 tests; the data and returns tests work offline):

```bash
pytest
```

Build the full report (tables printed to the terminal, CSVs and charts saved in `reports/`):

```bash
python scripts/report.py --download   # first run: download prices into data/prices.db
python scripts/report.py              # later runs reuse the database
```

To analyse other assets, edit `TICKERS`, `MARKET` and `START` at the top of `scripts/report.py`.

The toolkit can also be used directly:

```python
from toolkit import data, returns, risk

prices = data.download_prices(["SAN.MC", "BBVA.MC", "^IBEX"], start="2018-01-01")
data.save_prices(prices)

r = returns.simple_returns(data.load_prices())
risk.summary_table(r, risk_free_rate=0.02)
```

## Project structure

```
market-toolkit/
├── src/toolkit/
│   ├── data.py       # download from Yahoo Finance, save to / load from SQLite
│   ├── returns.py    # simple, log, cumulative, annualised and calendar-period returns
│   ├── risk.py       # volatility, Sharpe, drawdowns, normality tests, CAPM regression
│   └── plots.py      # plotting helpers
├── tests/            # pytest suite
├── scripts/report.py # end-to-end report
├── notebooks/        # exploration: data, returns, risk
└── images/           # charts used in this README
```

## Results

Daily adjusted close prices, 2 January 2018 to 17 December 2026 (2,294 trading days), with a 2% annual risk-free rate.

**Method:** missing prices are forward-filled (at most 5 days) so no price move is lost. Returns,
volatility and Sharpe ratios are annualised on calendar time: the sample has 256.0 trading days per
calendar year, which is used instead of an assumed 252. CAPM alpha t-stats use Newey–West (HAC)
standard errors, which allow for volatility clustering and autocorrelation in daily returns.

| Ticker | Company | Annual return | Annual volatility | Sharpe | Max drawdown | Beta vs IBEX | Alpha t-stat |
|---|---|---:|---:|---:|---:|---:|---:|
| IBE.MC | Iberdrola | 20.5% | 20.0% | 0.93 | −28.3% | 0.66 | 2.68 |
| BBVA.MC | BBVA | 19.0% | 34.2% | 0.62 | −67.2% | 1.49 | 1.75 |
| REP.MC | Repsol | 13.4% | 31.9% | 0.49 | −64.8% | 0.83 | 1.07 |
| ITX.MC | Inditex | 11.8% | 26.9% | 0.48 | −38.8% | 1.00 | 0.95 |
| SAN.MC | Banco Santander | 11.3% | 33.8% | 0.43 | −72.1% | 1.54 | 0.70 |
| TEF.MC | Telefónica | −2.2% | 25.9% | −0.03 | −61.8% | 0.78 | −0.88 |
| ^IBEX | IBEX 35 index | 7.2% | 18.6% | 0.36 | −42.4% | 1.00 | – |

![Growth of 1 invested](images/prices.png)

![Drawdowns](images/drawdowns.png)

![QQ plot of Santander daily returns against a normal distribution](images/qq.png)

## Findings

- **Fat tails.** No asset's returns are normal distributions (Jarque–Bera p ≈ 0). Excess kurtosis runs from 5.9 (Inditex) to 15.7 (Telefónica). Each stock had 4–9 moves beyond 5 standard deviations; a normal distribution expects about 0.001.
- **Risk wasn't rewarded.** Iberdrola had the best Sharpe ratio (0.93) and the smallest drawdown (−28%). Santander was among the most volatile and had the worst drawdown (−72%), yet one of the lowest returns.
- **Banks track the market most.** Santander and BBVA have betas near 1.5, and the IBEX explains most of their daily moves (R² 0.72 and 0.66). Repsol moves most independently (R² 0.23). Iberdrola is the only stock with a significant alpha (t = 2.7, with Newey–West errors).
- **Diversification broke down in the crash.** Average correlation went from 0.40 overall to 0.71 in February–April 2020. All seven assets had their worst day between 9 and 12 March 2020.
- **Recoveries were slow.** Santander, BBVA, Repsol and Telefónica fell 62–72% by autumn 2020. Repsol took until April 2022 to regain its peak, BBVA until January 2023 and Santander until April 2024. Telefónica never did and is still about 18% below January 2018.

## Limitations

- **Survivorship bias:** only large firms still in the IBEX are included, which makes results look better.
- **Narrow sample:** six Spanish stocks over nine years, including the 2020 crash and the 2025 bank rally. A different start date would change the numbers.
- **Fixed risk-free rate:** 2% is assumed, but euro rates ranged from below 0% to about 4%.
- **Benchmark has no dividends:** stock returns include dividends but ^IBEX doesn't. This understates the market return and pushes alphas up.
- **Missing data:** Yahoo Finance has no stock prices for 20 Sep 2018 and no IBEX value for 25 Dec 2019. These are forward-filled, which assumes a 0% return on the missing day and puts the full move on the next one.
- **Daily data only:** costs, taxes and intraday moves aren't included.

## Credits

Built from a course starter project: the function signatures, tests and plotting helpers were
provided. I implemented the data pipeline, the return and risk calculations and the CAPM
regression, and wrote the analysis.

Data from Yahoo Finance via [yfinance](https://github.com/ranaroussi/yfinance), for educational use.
