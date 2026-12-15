# Month 1 Guide: Market Data Toolkit

By the end of this month you will have a small Python package that downloads market data,
stores it in SQLite, computes returns and risk statistics, runs CAPM regressions and produces
a report with charts. You'll reuse these functions in every later project (portfolio optimiser,
backtester, risk engine).

**How it works:** the functions in `src/toolkit/` are empty, with `TODO` hints. Each week you
fill some in and run the tests. When the tests turn green, that part is correct. Reference
answers are in `solutions/`. Try for at least 20–30 minutes before looking.

---

## 0. Setup (day 1, about 30 minutes)

```bash
cd market-toolkit
python -m venv .venv
# Mac/Linux:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
pytest            # 19 tests should FAIL with "NotImplementedError" - that's expected
```

Then make it a Git repository:

```bash
git init
git add .
git commit -m "Starter project"
```

Commit after every function you finish. Small commits make good habits and a visible history on GitHub.

**Daily workflow**

1. Read the docstring and TODOs of one function.
2. Experiment in a notebook (`jupyter notebook`, then create one in `notebooks/`).
3. Write the function in `src/toolkit/`.
4. Run its tests, e.g. `pytest tests/test_returns.py -v`
5. Commit.

> **Notebooks vs modules:** notebooks are for exploring and looking at results. Anything you'll
> reuse goes in `src/toolkit/`. At the top of a notebook, use:
> ```python
> import sys; sys.path.insert(0, "../src")
> %load_ext autoreload
> %autoreload 2          # picks up your edits without restarting
> from toolkit import data, returns, risk, plots
> ```

---

## Week 1: Getting and storing data → `data.py`

**Concepts**
- **Ticker symbols** on Yahoo Finance: Spanish stocks end in `.MC` (e.g. `SAN.MC`), indices start with `^` (`^IBEX`).
- **Adjusted prices**: when a company pays a dividend, its price drops by about that amount. Raw prices
  show a fake "loss". Adjusted prices correct for dividends and splits, so returns calculated
  from them are total returns. Always use adjusted prices for return calculations.
- **Wide vs long format**: analysis prefers *wide* (one column per ticker), databases prefer *long*
  (one row per date and ticker). The docstring in `save_prices` shows both.
- **SQL parameters**: always use `?` placeholders, never paste values into a query string (SQL injection).

**Tasks**
1. Implement `download_prices`. Try it in a notebook:
   ```python
   prices = data.download_prices(["SAN.MC", "BBVA.MC", "ITX.MC", "^IBEX"], start="2018-01-01")
   prices.tail()
   plots.plot_normalised_prices(prices)
   ```
2. Implement `save_prices` and `load_prices` → `pytest tests/test_data.py -v` (these tests work offline).
3. Download 6 stocks plus the index, save to the database, reload, and check that you get the same data back.

**Explore (write the answers in your notebook)**
- Download one stock with `auto_adjust=False` and compare `Close` vs `Adj Close`. Where do they diverge, and why?
- How many rows are missing per ticker? Why might Spanish and US stocks have different trading days?
- Open `data/prices.db` with a SQLite viewer (e.g. DB Browser for SQLite) and run a SQL query by hand.

---

## Week 2: Returns → `returns.py`

**Concepts**

| | Simple return | Log return |
|---|---|---|
| Formula | R = P₁/P₀ − 1 | r = ln(P₁/P₀) |
| Add up across **assets** (portfolio)? | ✅ weighted average | ❌ |
| Add up across **time**? | ❌ must compound: ∏(1+R) − 1 | ✅ just sum them |
| When to use | portfolios, reporting | statistics, models, time aggregation |

- **Compounding:** +10% then −10% is **−1%**, not 0%. This is why `cumulative_returns` uses `cumprod`.
- **Annualising returns:** the *compound* annual growth rate (CAGR), not mean × 252.
- **252** = approximate number of trading days per year.

**Tasks**
1. Implement every function in `returns.py` → `pytest tests/test_returns.py -v`
2. In a notebook:
   ```python
   prices = data.load_prices()
   r = returns.simple_returns(prices)
   returns.cumulative_returns(r).plot()
   returns.annualised_return(r)
   returns.period_returns(prices, "YE")   # calendar-year returns
   ```

**Explore**
- Check numerically that the sum of daily log returns equals ln(last price / first price).
- Compare `annualised_return` with `r.mean() * 252`. Which is bigger and why? (Hint: volatility drag.)
- Which stock had the best and worst calendar year? What happened in 2020 and in 2022?

---

## Week 3: Risk → `risk.py` (first part)

**Concepts**
- **Volatility** = standard deviation of returns. Annualise with √252, because variance grows
  linearly with time if returns are independent.
- **Rolling volatility** shows that risk changes over time. Volatility comes in clusters, which you'll see in March 2020.
- **Sharpe ratio** = excess return per unit of risk. Roughly: below 0.5 is mediocre, around 1 is good, and
  above 2 over a long period is exceptional (and in backtests, usually a bug).
- **Drawdown** = how far you are below your previous peak. **Max drawdown** = the worst one.
  Investors often care about this more than volatility.
- **Fat tails**: real returns have far more extreme days than a normal distribution predicts.
  **Excess kurtosis > 0** measures this. The **Jarque–Bera test** checks for normality formally.

**Tasks**
1. Implement `annualised_volatility`, `rolling_volatility`, `sharpe_ratio`, `drawdown_series`,
   `max_drawdown`, `normality_stats` → `pytest tests/test_risk.py -v` (the CAPM and summary tests
   will still fail until Week 4).
2. Plot (all helpers are in `plots.py`):
   ```python
   r = returns.simple_returns(prices)
   plots.plot_series(risk.rolling_volatility(r, 60), "60-day rolling volatility")
   plots.plot_series(risk.drawdown_series(r), "Drawdowns")
   plots.plot_correlation_heatmap(r)
   plots.plot_return_histogram(r["SAN.MC"])
   plots.plot_qq(r["SAN.MC"])
   risk.normality_stats(r)
   ```

**Explore**
- Under a normal distribution, how often should a 5-standard-deviation day happen? Count how many
  your data actually has. (`(r.abs() > 5 * r.std()).sum()`, and `scipy.stats.norm.sf(5) * 2` for the theory.)
- Which pairs are most correlated? Do correlations rise during crashes? Compare `r["2020-02":"2020-04"].corr()` with the full period.
- Does daily volatility × √252 match the volatility of *monthly* returns × √12? If not, why not?

---

## Week 4: CAPM + report + GitHub

**Concepts**
- **CAPM:** an asset's expected excess return is explained by its exposure to the market:
  (Rᵢ − R_f) = α + β(R_m − R_f) + ε
  - **β (beta)**: sensitivity to the market. β = 1.5 means the stock tends to move 1.5% when the market moves 1%.
  - **α (alpha)**: return *not* explained by the market. Check its **t-stat**: |t| < 2 means it's
    statistically indistinguishable from zero (which is usually the case).
  - **R²**: how much of the stock's variance comes from the market. The rest is idiosyncratic risk.
- **Reading:** Hull ch. 3 appendix (CAPM), or the CAPM chapter in Bodie, Kane & Marcus.

**Tasks**
1. Implement `capm_regression` and `summary_table` → `pytest` should now show **19 passed**.
2. Run the full report:
   ```bash
   python scripts/report.py --download    # first time
   python scripts/report.py               # later runs reuse the database
   ```
   Charts and CSVs are saved in `reports/`. Change `TICKERS` at the top of the script to analyse anything you like.
3. Write your own `README.md` for GitHub (replace the starter one):
   - What the project does, in 2–3 sentences
   - How to install and run it
   - 2–3 charts and the summary table
   - **Findings:** 3–5 bullet points in your own words (e.g. "Returns show strong fat tails: excess kurtosis of X for SAN…")
   - Limitations (survivorship bias, only 6 stocks, constant risk-free rate…)
4. Push to GitHub. Delete the `solutions/` folder from your public repo first, so the code shown is your own.

**Explore**
- Compute beta on 2018–2021 data and on 2022–2026 data. Is beta stable?
- Which stock has the highest R²? Which is most "independent" from the IBEX?

---

## Common pitfalls

- **NaNs:** different markets have different holidays. Decide deliberately whether to `dropna()` or forward-fill, and know which you did.
- **Annual vs per-period rates:** the risk-free rate is annual, returns are daily. Convert before subtracting (the TODOs show how).
- **pandas version:** `freq="ME"` (month end) needs pandas ≥ 2.2. On older versions use `"M"`.
- **yfinance changes often:** if downloads break, `pip install -U yfinance` usually fixes it.

## Done with Month 1? Stretch goals

- Add a `var.py` with historical 1-day 95% VaR, a first taste of Month 5.
- Add a command-line option to `report.py` for tickers and start date (`argparse`).
- Add type hints everywhere and run `ruff` or `flake8` for code style.
- Load the Fama–French factors (free on Kenneth French's website) and extend the CAPM regression to 3 factors.
