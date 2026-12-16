"""Download the 3-month US T-bill rate (yfinance ^IRX) as the risk-free rate.

^IRX is quoted in percent per year. Daily risk-free return = rate / 100 / 252.
It is used ONLY to compute Sharpe ratios (excess returns); it never enters the
portfolio weights. On equity trading days with no bill quote (bond-market
holidays) the last published rate is carried forward: that uses only past
information, and it is a rate, not a price.

Output: data/raw/tbill_3m.parquet, data/clean/rf_daily.parquet
Run:  .venv/Scripts/python.exe src/rf_download.py
"""

import pandas as pd
import yfinance as yf

from config import CLEAN, RAW


def main() -> None:
    d = yf.download("^IRX", start="2004-01-01", end="2026-01-01", auto_adjust=False,
                    progress=False, threads=False)
    rate = d["Close"].squeeze().rename("irx_pct")
    rate.index = pd.to_datetime(rate.index).tz_localize(None)
    if rate.dropna().empty:
        raise RuntimeError("No ^IRX data downloaded. Re-run.")
    rate.to_frame().to_parquet(RAW / "tbill_3m.parquet")

    calendar = pd.read_parquet(CLEAN / "returns_simple.parquet").index
    on_cal = rate.reindex(calendar)
    n_missing = int(on_cal.isna().sum())
    rf = (on_cal.ffill() / 100 / 252).rename("rf_daily")   # last published rate only
    rf.to_frame().to_parquet(CLEAN / "rf_daily.parquet")

    print(f"^IRX: {rate.index[0].date()} to {rate.index[-1].date()}, {len(rate)} quotes")
    print(f"equity days without a bill quote (carried forward): {n_missing}")
    print(f"first rf value NaN? {rf.isna().iloc[0]};  mean annual rf: {rf.mean() * 252:.2%}")


if __name__ == "__main__":
    main()
