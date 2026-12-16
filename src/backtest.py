"""Monthly walk-forward backtest, 2005-2025, with costs, trial log and DSR.

For each universe (config.UNIVERSES) and each month-end t:
  1. take the LOOKBACK trading days of log returns ending at t,
  2. keep only ETFs with a full window (no NaN) -> the eligible universe at t,
  3. estimate the covariance (raw or RMT-denoised) and compute target weights,
  4. trade at the close of t + EXECUTION_LAG (next trading day), never at the close of t,
  5. between trades the weights drift with prices; every trade pays COST_BPS
     per side on turnover = sum |target - drifted weights| (1/N included).

Sharpe ratios and the DSR use excess returns over the 3-month T-bill.
Outputs go to report/pending/ (not report/) until the leakage-auditor passes them.
File names: "<file>.csv" for the main universe, "<file>_ex_shy.csv" for the post-hoc one.

Run:  .venv/Scripts/python.exe src/backtest.py
"""

import json

import numpy as np
import pandas as pd
from scipy.stats import norm

from config import (BACKTEST_END, BACKTEST_START, CLEAN, COST_BPS, COV_VARIANTS,
                    EXECUTION_LAG, LINKAGE, LONG_ONLY, LOOKBACK, METHODS, MODELS,
                    NCO_MAX_CLUSTERS, PENDING, RISK_FREE, SEED, SUBPERIODS, UNIVERSES)
from portfolio import estimate_cov, weights

np.random.seed(SEED)


def strategy_names() -> list[str]:
    """1/N does not use the covariance, so it is one strategy, not two."""
    names = ["equal_weight"]
    for m in METHODS:
        if m != "equal_weight":
            names += [f"{m}_{v}" for v in COV_VARIANTS]
    return names


def month_ends(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    s = pd.Series(index, index=index)
    me = s.groupby([index.year, index.month]).max()
    return pd.DatetimeIndex(me.values)


def compute_targets(log: pd.DataFrame) -> tuple[dict, dict]:
    """Target weights per strategy, keyed by the month-end date they were computed on."""
    dates = log.index
    rebal = [t for t in month_ends(dates)
             if pd.Timestamp(BACKTEST_START) <= t <= pd.Timestamp(BACKTEST_END)]
    targets = {s: {} for s in strategy_names()}
    universe = {}
    for t in rebal:
        pos = dates.get_loc(t)
        if pos + EXECUTION_LAG >= len(dates):        # no day left to trade on
            continue
        window = log.iloc[pos - LOOKBACK + 1: pos + 1]   # ends AT t, includes nothing after t
        assert window.index[-1] == t and len(window) == LOOKBACK
        eligible = window.columns[window.notna().all()]
        window = window[eligible]
        universe[t] = list(eligible)
        for v in COV_VARIANTS:
            cov = estimate_cov(window, v)
            for m in METHODS:
                name = "equal_weight" if m == "equal_weight" else f"{m}_{v}"
                if m == "equal_weight" and v != COV_VARIANTS[0]:
                    continue
                targets[name][t] = weights(m, cov)
    return targets, universe


def simulate(simple: pd.DataFrame, targets: dict) -> tuple[pd.Series, pd.DataFrame]:
    """Daily net return path of one strategy with drifting weights and costs."""
    tickers = list(simple.columns)
    dates = simple.index
    exec_day = {dates[dates.get_loc(t) + EXECUTION_LAG]: t for t in targets}
    start = min(exec_day)
    w = pd.Series(0.0, index=tickers)                # start in cash
    rets, trades = [], []
    for d in dates[dates >= start]:
        r = simple.loc[d]
        held = w[w > 0].index
        if r[held].isna().any():
            raise ValueError(f"held asset without a return on {d.date()}")
        gross = float((w[held] * r[held]).sum())
        if w.sum() > 0:
            w = w.copy()
            w[held] = w[held] * (1 + r[held]) / (1 + gross)   # drift to today's close
        net = gross
        if d in exec_day:
            t = exec_day[d]
            target = targets[t].reindex(tickers).fillna(0.0)  # 0 = not held, not a filled price
            turnover = float((target - w).abs().sum())
            cost = turnover * COST_BPS / 1e4
            net = gross - cost
            trades.append({"signal_date": t, "trade_date": d, "turnover": turnover, "cost": cost})
            w = target
        rets.append((d, net))
    return pd.Series(dict(rets)), pd.DataFrame(trades)


# ----------------------------------------------------------------- metrics
def max_drawdown(r: pd.Series) -> float:
    nav = (1 + r).cumprod()
    return float((nav / nav.cummax() - 1).min())


def sharpe_daily(r: pd.Series, rf: pd.Series) -> float:
    ex = r - rf.reindex(r.index)
    return float(ex.mean() / ex.std())


def perf(r: pd.Series, rf: pd.Series) -> dict:
    n = len(r)
    return {
        "ann_return": (1 + r).prod() ** (252 / n) - 1,
        "ann_vol": r.std() * np.sqrt(252),
        "sharpe": sharpe_daily(r, rf) * np.sqrt(252),   # excess over the 3-month T-bill
        "max_drawdown": max_drawdown(r),
    }


def deflated_sharpe(r: pd.Series, rf: pd.Series, sr_trials: np.ndarray) -> float:
    """Bailey & Lopez de Prado (2014), on daily excess returns.

    SR0 = expected maximum Sharpe of len(sr_trials) unskilled trials; DSR is the
    probability that the true Sharpe of r exceeds SR0, given its skew and kurtosis.
    """
    n_trials = len(sr_trials)
    g = 0.5772156649
    sr0 = np.sqrt(np.var(sr_trials, ddof=1)) * (
        (1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * np.e)))
    ex = r - rf.reindex(r.index)
    sr = ex.mean() / ex.std()
    skew, kurt = ex.skew(), ex.kurt() + 3
    t = len(ex)
    z = (sr - sr0) * np.sqrt(t - 1) / np.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2)
    return float(norm.cdf(z))


def run(tickers: list[str]):
    simple = pd.read_parquet(CLEAN / "returns_simple.parquet")[tickers]
    log = pd.read_parquet(CLEAN / "returns_log.parquet")[tickers]
    targets, universe = compute_targets(log)
    daily, trades = {}, {}
    for s in strategy_names():
        daily[s], trades[s] = simulate(simple, targets[s])
    return targets, universe, pd.DataFrame(daily), trades


def main() -> None:
    PENDING.mkdir(parents=True, exist_ok=True)
    rf = pd.read_parquet(CLEAN / "rf_daily.parquet")["rf_daily"]
    out = {u: run(tk) for u, tk in UNIVERSES.items()}

    # ---- trials: every configuration run, main grid first, then the post-hoc one
    trial_rows = []
    for u, (_, _, daily, _) in out.items():
        for s in daily.columns:
            sr = sharpe_daily(daily[s], rf)
            trial_rows.append({
                "universe": u, "strategy": s, "lookback": LOOKBACK, "linkage": LINKAGE,
                "cost_bps": COST_BPS, "long_only": LONG_ONLY,
                "sharpe_daily": sr, "sharpe_annual": sr * np.sqrt(252),
                "note": ("pre-registered grid" if u == "main"
                         else "post-hoc robustness: SHY removed after seeing main results"),
            })
    trials = pd.DataFrame(trial_rows)
    trials.insert(0, "trial", range(1, len(trials) + 1))
    trials.to_csv(PENDING / "trials.csv", index=False)
    sr_all = trials["sharpe_daily"].values                  # DSR uses ALL trials

    # ---- per-universe outputs
    for u, (targets, universe, daily, trades) in out.items():
        sfx = "" if u == "main" else f"_{u}"
        tickers = UNIVERSES[u]
        rows = []
        for s in daily.columns:
            tr = trades[s]
            w = pd.DataFrame(targets[s]).T.reindex(columns=tickers).fillna(0.0)
            row = {"universe": u, "strategy": s, **perf(daily[s], rf)}
            row["avg_turnover"] = tr["turnover"].iloc[1:].mean()     # skip the initial buy
            row["avg_max_weight"] = w.max(axis=1).mean()
            row["avg_effective_n"] = (1 / (w ** 2).sum(axis=1)).mean()
            row["dsr"] = deflated_sharpe(daily[s], rf, sr_all)
            rows.append(row)
        tbl = pd.DataFrame(rows)
        tbl.to_csv(PENDING / f"results_main{sfx}.csv", index=False)

        sub = []
        for label, (a, b) in SUBPERIODS.items():
            for s in daily.columns:
                r = daily[s].loc[a:b]
                sub.append({"universe": u, "period": label, "strategy": s,
                            "total_return": (1 + r).prod() - 1,
                            "ann_vol": r.std() * np.sqrt(252),
                            "max_drawdown": max_drawdown(r)})
        pd.DataFrame(sub).to_csv(PENDING / f"results_subperiods{sfx}.csv", index=False)

        daily.to_csv(PENDING / f"daily_returns{sfx}.csv")
        for s in daily.columns:
            pd.DataFrame(targets[s]).T.reindex(columns=tickers).to_csv(
                PENDING / f"weights_{s}{sfx}.csv")
            trades[s].to_csv(PENDING / f"trades_{s}{sfx}.csv", index=False)

        pd.set_option("display.width", 160)
        print(f"\n[{u}] {len(trades['equal_weight'])} rebalances, "
              f"{daily.index[0].date()} to {daily.index[-1].date()}")
        print(tbl.drop(columns="universe").round(4).to_string(index=False))

    # ---- frozen engine settings for the app
    MODELS.mkdir(exist_ok=True)
    first_daily = out["main"][2]
    json.dump({
        "lookback": LOOKBACK, "execution_lag": EXECUTION_LAG, "cost_bps": COST_BPS,
        "long_only": LONG_ONLY, "linkage": LINKAGE, "nco_max_clusters": NCO_MAX_CLUSTERS,
        "methods": METHODS, "cov_variants": COV_VARIANTS, "seed": SEED,
        "universes": UNIVERSES, "risk_free": RISK_FREE,
        "backtest": [str(first_daily.index[0].date()), str(first_daily.index[-1].date())],
        "n_rebalances": len(out["main"][3]["equal_weight"]),
        "n_trials": len(trials),
    }, open(MODELS / "engine_config.json", "w"), indent=2)


if __name__ == "__main__":
    main()
