"""Tools the agents call. Every number in the app comes from one of these functions.

They only READ the frozen engine: settings come from models/engine_config.json and the
weight functions from src/portfolio.py. Nothing here estimates or tunes a setting.
"""

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from config import ASSET_CLASS, CLEAN, MODELS, SUBPERIODS  # noqa: E402
from portfolio import cov_to_corr, corr_distance, estimate_cov, hrp_order, weights  # noqa: E402

ENGINE = json.loads((MODELS / "engine_config.json").read_text())
LOOKBACK = ENGINE["lookback"]
TICKERS = ENGINE["universes"]["main"]
APP_METHODS = {"equal_weight": "1/N", "min_var": "Minimum-variance", "hrp": "HRP"}
MAX_WEIGHT = 0.40
STRESS_PERIODS = dict(list(SUBPERIODS.items())[:2])   # 2008 crisis and 2020 crash
FIRST_DATE, LAST_DATE = "2005-01-31", "2025-11-28"


@lru_cache(maxsize=1)
def _data():
    log = pd.read_parquet(CLEAN / "returns_log.parquet")
    simple = pd.read_parquet(CLEAN / "returns_simple.parquet")
    elig = pd.read_csv(CLEAN / "eligibility.csv", parse_dates=["first_price", "eligible_from"])
    return log, simple, elig.set_index("ticker")


def month_ends() -> list[str]:
    """Month-end trading days the user can pick (same dates as the backtest)."""
    log, _, _ = _data()
    idx = log.index[(log.index >= FIRST_DATE) & (log.index <= LAST_DATE)]
    ends = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).max()
    return [d.strftime("%Y-%m-%d") for d in ends]


# --------------------------------------------------------------- Supervisor
def validate_request(tickers: list, date: str, max_drawdown_pct) -> dict:
    """Checks the inputs before any agent runs. Returns ok=False with reasons if not usable."""
    problems = []
    tickers = [t for t in (tickers or []) if t in TICKERS]
    if len(tickers) < 3:
        problems.append("Select at least 3 ETFs from the list.")
    if not date:
        problems.append("Choose a rebalancing date.")
    elif date not in month_ends():
        problems.append(f"The date must be a month-end between {FIRST_DATE} and {LAST_DATE}.")
    if max_drawdown_pct in (None, ""):
        problems.append("Enter a maximum acceptable crisis drawdown.")
    elif not 1 <= float(max_drawdown_pct) <= 90:
        problems.append("The drawdown limit must be between 1% and 90%.")
    too_new = []
    if date and not problems:
        log, _, _ = _data()
        window = log.loc[:date].iloc[-LOOKBACK:]
        too_new = [t for t in tickers if window[t].isna().any()]
        if len(tickers) - len(too_new) < 3:
            problems.append(f"Too few ETFs have {LOOKBACK} days of history on {date}: "
                            f"{', '.join(too_new)} started later.")
    return {"ok": not problems, "problems": problems,
            "usable_tickers": [t for t in tickers if t not in too_new],
            "excluded_no_history": too_new}


# --------------------------------------------------------------- Allocation
def build_portfolios(tickers: list, date: str) -> dict:
    """1/N, minimum-variance and HRP weights from the 252 trading days ending at `date`."""
    log, _, _ = _data()
    window = log.loc[:date, tickers].iloc[-LOOKBACK:]
    cov = estimate_cov(window, "raw")
    out = {"date": date, "window_start": window.index[0].strftime("%Y-%m-%d"),
           "window_end": window.index[-1].strftime("%Y-%m-%d"), "portfolios": {}}
    for m in APP_METHODS:
        w = weights(m, cov)
        vol = float(np.sqrt(w @ cov.values @ w * 252))
        out["portfolios"][m] = {"weights": {t: round(float(v), 4) for t, v in w.items()},
                                "est_vol_pct": round(vol * 100, 2)}
    return out


# --------------------------------------------------------------- Stress
def stress_test(port_weights: dict, date: str) -> dict:
    """Replays fixed weights through the 2008 crisis and the 2020 crash (buy and hold).

    An ETF with no prices in a period is left out and the rest are rescaled; this is reported.
    A period that ends after `date` uses prices the user could not have known on that date:
    it is still shown, marked after_date=True ("hypothetical"), and never feeds the veto.
    """
    _, simple, _ = _data()
    out = {}
    for name, (a, b) in STRESS_PERIODS.items():
        r = simple.loc[a:b, list(port_weights)]
        missing = [t for t in port_weights if r[t].isna().any()]
        keep = [t for t in port_weights if t not in missing]
        w = pd.Series({t: port_weights[t] for t in keep}, dtype=float)
        if w.sum() <= 0:
            out[name] = {"total_return_pct": None, "max_drawdown_pct": None, "missing_etfs": missing,
                         "after_date": pd.Timestamp(b) > pd.Timestamp(date),
                         "note": "No selected ETF existed in this period."}
            continue
        w = w / w.sum()
        value = ((1 + r[keep]).cumprod() * w).sum(axis=1)
        value = pd.concat([pd.Series([1.0]), value.reset_index(drop=True)])
        dd = (value / value.cummax() - 1).min()
        after = pd.Timestamp(b) > pd.Timestamp(date)
        notes = []
        if missing:
            notes.append(f"{', '.join(missing)} did not exist yet; left out and the rest rescaled.")
        if after:
            notes.append(f"Ends after {date}: uses later prices, so it is hypothetical and not used by the veto.")
        out[name] = {"total_return_pct": round(float(value.iloc[-1] - 1) * 100, 1),
                     "max_drawdown_pct": round(float(-dd) * 100, 1),
                     "missing_etfs": missing, "after_date": bool(after), "note": " ".join(notes)}
    return out


# --------------------------------------------------------------- Risk
def concentration(port_weights: dict, limit: float = MAX_WEIGHT) -> dict:
    t, w = max(port_weights.items(), key=lambda kv: kv[1])
    eff_n = 1 / sum(v * v for v in port_weights.values())
    return {"largest_etf": t, "largest_weight_pct": round(w * 100, 1),
            "limit_pct": round(limit * 100, 1), "breach": w > limit + 1e-9,
            "effective_n": round(eff_n, 1)}


def max_drawdown(stress: dict, limit_pct: float) -> dict:
    """Worst crisis drawdown among periods that ended on or before the chosen date (no look-ahead)."""
    worst = {k: v["max_drawdown_pct"] for k, v in stress.items()
             if v["max_drawdown_pct"] is not None and not v.get("after_date")}
    if not worst:
        return {"worst_period": None, "worst_drawdown_pct": None, "limit_pct": float(limit_pct),
                "breach": False, "note": "No crisis period ended before the chosen date; no drawdown check."}
    period = max(worst, key=worst.get)
    return {"worst_period": period, "worst_drawdown_pct": worst[period],
            "limit_pct": float(limit_pct), "breach": worst[period] > float(limit_pct)}


# --------------------------------------------------------------- Explainer
def dendrogram_data(tickers: list, date: str, n_groups: int = 4) -> dict:
    """The HRP tree at `date`: asset order, groups and the most correlated pairs."""
    log, _, _ = _data()
    window = log.loc[:date, tickers].iloc[-LOOKBACK:]
    corr = cov_to_corr(window.cov())
    dist = corr_distance(corr)
    link = linkage(squareform(dist.values, checks=False), method=ENGINE["linkage"])
    labels = fcluster(link, t=min(n_groups, len(tickers)), criterion="maxclust")
    groups = {}
    for t, g in zip(corr.index, labels):
        groups.setdefault(int(g), []).append(t)
    pairs = [(a, b, float(corr.loc[a, b])) for i, a in enumerate(corr.index)
             for b in corr.index[i + 1:]]
    pairs.sort(key=lambda p: -p[2])
    return {"order": hrp_order(window.cov()),
            "groups": [{"etfs": g, "classes": sorted({ASSET_CLASS[t] for t in g})}
                       for g in groups.values()],
            "most_correlated": [{"pair": f"{a}-{b}", "corr": round(c, 2)} for a, b, c in pairs[:3]]}
