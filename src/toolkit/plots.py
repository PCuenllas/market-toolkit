"""Plotting helpers (given complete - focus your time on the maths)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


def plot_normalised_prices(prices: pd.DataFrame, title: str = "Growth of 1 invested"):
    fig, ax = plt.subplots(figsize=(10, 5))
    (prices / prices.bfill().iloc[0]).plot(ax=ax)
    ax.set_title(title)
    ax.set_ylabel("Value")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_correlation_heatmap(rets: pd.DataFrame, title: str = "Correlation of daily returns"):
    corr = rets.corr()
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr)), corr.index)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title(title)
    fig.tight_layout()
    return fig


def plot_series(df: pd.DataFrame | pd.Series, title: str, ylabel: str = "", pct: bool = True):
    """Generic line plot, used for rolling volatility and drawdowns."""
    fig, ax = plt.subplots(figsize=(10, 5))
    df.plot(ax=ax)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    if pct:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_return_histogram(rets: pd.Series, bins: int = 100):
    """Histogram of returns with a fitted normal curve on top - look at the tails!"""
    x = rets.dropna()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(x, bins=bins, density=True, alpha=0.6, label="Actual returns")
    grid = np.linspace(x.min(), x.max(), 400)
    ax.plot(grid, stats.norm.pdf(grid, x.mean(), x.std()), lw=2, label="Normal fit")
    ax.set_title(f"Return distribution: {rets.name}")
    ax.legend()
    fig.tight_layout()
    return fig


def plot_qq(rets: pd.Series):
    """QQ plot vs normal. Points bending away at the ends = fat tails."""
    fig, ax = plt.subplots(figsize=(6, 6))
    stats.probplot(rets.dropna(), dist="norm", plot=ax)
    ax.set_title(f"QQ plot vs normal: {rets.name}")
    fig.tight_layout()
    return fig
