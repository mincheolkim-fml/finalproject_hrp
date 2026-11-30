"""Step 3 · Download daily adjusted close prices for the 20 ETFs and check them.

Outputs
- data/raw/prices_raw.parquet      : adjusted close, one column per ticker (NaN before inception)
- report/data_check.csv            : first valid date, last date, missing days per ticker
- figures/corr_heatmap_clustered.png : correlation of daily log returns, ordered by clustering

Run:  .venv/Scripts/python.exe src/data_download.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yfinance as yf
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORT = ROOT / "report"
FIG = ROOT / "figures"

TICKERS = [
    "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SPY",
    "EFA", "EEM", "IEF", "TLT", "LQD", "HYG", "GLD", "DBC", "VNQ", "SHY",
]
START, END = "2004-01-01", "2025-12-31"


def download() -> pd.DataFrame:
    # auto_adjust=True -> "Close" is the split- and dividend-adjusted close.
    # yfinance's end date is exclusive, so ask for one day past END.
    data = yf.download(
        TICKERS, start=START, end="2026-01-01", auto_adjust=True,
        progress=False, group_by="column",
        threads=False,  # threaded downloads can hit "database is locked" in yfinance's cache
    )
    prices = data["Close"][TICKERS].sort_index()
    empty = [t for t in TICKERS if prices[t].dropna().empty]
    if empty:
        raise RuntimeError(f"No data downloaded for: {empty}. Re-run the script.")
    prices.index = pd.to_datetime(prices.index).tz_localize(None)
    prices.index.name = "date"
    return prices.loc[START:END]


def check(prices: pd.DataFrame) -> pd.DataFrame:
    """First valid date per ticker and missing days *after* it starts trading.

    The trading calendar is the set of days on which SPY has a price.
    Missing days before an ETF's first price are inception, not gaps.
    """
    calendar = prices["SPY"].dropna().index
    rows = []
    for t in TICKERS:
        s = prices[t].reindex(calendar)
        first = s.first_valid_index()
        active = s.loc[first:]
        rows.append({
            "ticker": t,
            "first_valid_date": first.date(),
            "last_date": s.last_valid_index().date(),
            "trading_days_since_first": len(active),
            "missing_days_after_first": int(active.isna().sum()),
            "full_252d_history_from": (
                active.index[252].date() if len(active) > 252 else None
            ),
        })
    return pd.DataFrame(rows)


def clustered_heatmap(prices: pd.DataFrame, path: Path) -> list[str]:
    """Correlation of daily log returns ordered by hierarchical clustering.

    Uses the HRP distance d_ij = sqrt((1 - rho_ij) / 2) and single linkage,
    on the common sample where all 20 ETFs trade (descriptive figure only;
    the backtest re-estimates everything from past data at each month-end).
    """
    rets = np.log(prices).diff().dropna(how="any")
    corr = rets.corr()
    dist = np.sqrt(((1 - corr) / 2).clip(lower=0))
    link = linkage(squareform(dist.values, checks=False), method="single")
    order = [corr.columns[i] for i in leaves_list(link)]
    c = corr.loc[order, order]

    fig, ax = plt.subplots(figsize=(9, 7.5))
    im = ax.imshow(c.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(order)), order, rotation=90)
    ax.set_yticks(range(len(order)), order)
    ax.set_title(
        "Correlation of daily log returns, ordered by hierarchical clustering\n"
        f"{rets.index[0].date()} to {rets.index[-1].date()} (all 20 ETFs trading)"
    )
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="correlation")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return order


def main() -> None:
    prices = download()
    prices.to_parquet(RAW / "prices_raw.parquet")

    summary = check(prices)
    summary.to_csv(REPORT / "data_check.csv", index=False)

    order = clustered_heatmap(prices, FIG / "corr_heatmap_clustered.png")

    pd.set_option("display.width", 140)
    print(f"Shape: {prices.shape}, {prices.index[0].date()} to {prices.index[-1].date()}")
    print(summary.sort_values("first_valid_date").to_string(index=False))
    print("Cluster order:", " ".join(order))


if __name__ == "__main__":
    main()
