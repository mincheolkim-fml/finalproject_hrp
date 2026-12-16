"""Prices -> returns and the inception-aware eligibility table.

Outputs (data/clean/):
- returns_simple.parquet : daily simple returns, NaN before each ETF exists
- returns_log.parquet    : daily log returns, NaN before each ETF exists
- eligibility.csv        : first price date and the first date with a full LOOKBACK history

No price is ever forward- or back-filled.

Run:  .venv/Scripts/python.exe src/data_clean.py
"""

import numpy as np
import pandas as pd

from config import CLEAN, LOOKBACK, RAW, TICKERS


def build() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    prices = pd.read_parquet(RAW / "prices_raw.parquet")[TICKERS]
    calendar = prices["SPY"].dropna().index          # trading days
    prices = prices.reindex(calendar)

    # Gaps after inception would need a decision; the data check found none.
    for t in TICKERS:
        active = prices[t].loc[prices[t].first_valid_index():]
        if active.isna().any():
            raise ValueError(f"{t} has missing prices after inception: {active.isna().sum()} days")

    simple = prices.pct_change(fill_method=None)       # NaN stays NaN, nothing filled
    log = np.log(prices).diff()
    simple, log = simple.iloc[1:], log.iloc[1:]        # first row has no return

    rows = []
    for t in TICKERS:
        valid = log[t].dropna()
        rows.append({
            "ticker": t,
            "first_price": prices[t].first_valid_index().date(),
            # the LOOKBACK-th valid return is the first day a full window exists
            "eligible_from": valid.index[LOOKBACK - 1].date(),
        })
    elig = pd.DataFrame(rows)
    return simple, log, elig


def main() -> None:
    simple, log, elig = build()
    CLEAN.mkdir(parents=True, exist_ok=True)
    simple.to_parquet(CLEAN / "returns_simple.parquet")
    log.to_parquet(CLEAN / "returns_log.parquet")
    elig.to_csv(CLEAN / "eligibility.csv", index=False)

    print(f"returns: {log.shape}, {log.index[0].date()} to {log.index[-1].date()}")
    print("missing values per column (all before inception):")
    print(log.isna().sum().to_string())
    print(elig.sort_values("eligible_from").to_string(index=False))


if __name__ == "__main__":
    main()
