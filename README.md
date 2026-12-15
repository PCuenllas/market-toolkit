# market-toolkit

A Python toolkit for downloading market data and computing returns, risk and CAPM statistics.

**Start here → [GUIDE.md](GUIDE.md)**: the week-by-week instructions for Month 1.

```
market-toolkit/
├── GUIDE.md            # step-by-step guide (read this first)
├── src/toolkit/        # YOUR code: fill in the TODOs
│   ├── data.py         #   Week 1: download + SQLite
│   ├── returns.py      #   Week 2: return calculations
│   ├── risk.py         #   Weeks 3-4: volatility, Sharpe, drawdowns, normality, CAPM
│   └── plots.py        #   given: plotting helpers
├── tests/              # run `pytest` to check your work
├── scripts/report.py   # Week 4: full report (charts + tables)
├── solutions/          # reference answers - peek only when stuck
├── notebooks/          # your exploration notebooks
├── data/               # prices.db is created here
└── requirements.txt
```

Quick start:

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

*(Replace this README with your own project description in Week 4. See the guide.)*
