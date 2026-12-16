"""Figures for the report and slides, read from saved backtest outputs only.

Reads audited results (tables in report/, series in report/series/) and writes
PNGs at 150 dpi to figures/. Use --pending to draw from report/pending/ before an audit.

Run:  .venv/Scripts/python.exe src/make_figures.py
"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform

from config import (ASSET_CLASS, CLEAN, FIG, LINKAGE, LOOKBACK, PENDING, ROOT, SUBPERIODS,
                    UNIVERSES)
from portfolio import corr_distance, cov_to_corr

if "--pending" in sys.argv:
    TABLES = SERIES = PENDING
else:
    TABLES, SERIES = ROOT / "report", ROOT / "report" / "series"

LABEL = {"equal_weight": "1/N", "min_var_raw": "Min-variance", "hrp_raw": "HRP",
         "nco_raw": "NCO", "min_var_rmt": "Min-var (RMT)", "hrp_rmt": "HRP (RMT)",
         "nco_rmt": "NCO (RMT)"}
COLOR = {"equal_weight": "#6b7280", "min_var_raw": "#2563eb", "hrp_raw": "#16a34a",
         "nco_raw": "#d97706"}
SHOWN = ["equal_weight", "min_var_raw", "hrp_raw"]   # NCO and RMT runs are counted as trials but not plotted
UNI_TITLE = {"main": "20 ETFs (with SHY)", "ex_shy": "19 ETFs (without SHY)"}
CLASS_COLOR = {"Equity": "#2563eb", "Credit": "#9333ea", "Treasuries": "#16a34a",
               "Real assets": "#d97706", "SHY (cash-like)": "#94a3b8"}

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def sfx(u: str) -> str:
    return "" if u == "main" else f"_{u}"


def load(u: str):
    daily = pd.read_csv(SERIES / f"daily_returns{sfx(u)}.csv", index_col=0, parse_dates=True)
    res = pd.read_csv(TABLES / f"results_main{sfx(u)}.csv").set_index("strategy")
    return daily, res


def save(fig, name):
    fig.savefig(FIG / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def fig_risk_bars():
    """The headline chart: volatility and max drawdown, both universes."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    x = np.arange(len(SHOWN))
    for ax, metric, title in [(axes[0], "ann_vol", "Annualised volatility"),
                              (axes[1], "max_drawdown", "Maximum drawdown")]:
        for k, u in enumerate(UNIVERSES):
            _, res = load(u)
            vals = res.loc[SHOWN, metric].abs() * 100
            bars = ax.bar(x + (k - 0.5) * 0.38, vals, width=0.38,
                          color=[COLOR[s] for s in SHOWN], alpha=1.0 if u == "main" else 0.45,
                          edgecolor="black", linewidth=0.4, label=UNI_TITLE[u])
            for b, v in zip(bars, vals):
                ax.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.1f}", ha="center", fontsize=8)
        ax.set_xticks(x, [LABEL[s] for s in SHOWN])
        ax.set_ylabel("%")
        ax.set_title(title)
    axes[0].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle("Out-of-sample risk, 2005-2025, after 5 bp costs (solid: with SHY, light: without SHY)",
                 fontsize=10)
    save(fig, "fig1_risk_comparison.png")


def fig_growth():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, u in zip(axes, UNIVERSES):
        daily, _ = load(u)
        for s in SHOWN:
            ax.plot((1 + daily[s]).cumprod(), color=COLOR[s], lw=1.3, label=LABEL[s])
        ax.set_yscale("log")
        ax.set_title(UNI_TITLE[u])
        for a, b in list(SUBPERIODS.values())[:2]:   # the two crash periods
            ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color="red", alpha=0.08)
    axes[0].set_ylabel("Growth of $1 (log scale)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Growth of $1 after costs (shaded: 2008 crisis, 2020 crash)", fontsize=10)
    save(fig, "fig2_growth.png")


def class_weights(u: str, s: str) -> pd.DataFrame:
    w = pd.read_csv(SERIES / f"weights_{s}{sfx(u)}.csv", index_col=0, parse_dates=True).fillna(0.0)
    cls = {t: ("SHY (cash-like)" if t == "SHY" else ASSET_CLASS[t]) for t in w.columns}
    return w.T.groupby(cls).sum().T.reindex(columns=[c for c in CLASS_COLOR if c in set(cls.values())])


def fig_weights():
    strategies = ["equal_weight", "min_var_raw", "hrp_raw"]
    fig, axes = plt.subplots(2, 3, figsize=(11, 5.2), sharex=True, sharey=True)
    for i, u in enumerate(UNIVERSES):
        for j, s in enumerate(strategies):
            cw = class_weights(u, s)
            axes[i, j].stackplot(cw.index, cw.T.values, colors=[CLASS_COLOR[c] for c in cw.columns],
                                 labels=cw.columns, alpha=0.9)
            axes[i, j].set_ylim(0, 1)
            axes[i, j].set_title(f"{LABEL[s]} - {UNI_TITLE[u]}", fontsize=9)
    axes[0, 0].set_ylabel("weight")
    axes[1, 0].set_ylabel("weight")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in CLASS_COLOR.values()]
    fig.legend(handles, CLASS_COLOR.keys(), loc="lower center", ncol=5, frameon=False, fontsize=8)
    fig.suptitle("Weights by asset class at each monthly rebalance", fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    save(fig, "fig3_weights_over_time.png")


def fig_dendrogram():
    """HRP tree at the last rebalance (2025-11), from its own 252-day window."""
    log = pd.read_parquet(CLEAN / "returns_log.parquet")[UNIVERSES["main"]]
    w = pd.read_csv(SERIES / "weights_hrp_raw.csv", index_col=0, parse_dates=True)
    t = w.index[-1]
    window = log.loc[:t].iloc[-LOOKBACK:]
    dist = corr_distance(cov_to_corr(window.cov()))
    link = linkage(squareform(dist.values, checks=False), method=LINKAGE)
    fig, ax = plt.subplots(figsize=(10, 3.6))
    dendrogram(link, labels=list(window.columns), ax=ax, color_threshold=0.36,
               above_threshold_color="#94a3b8")
    ax.set_ylabel("distance sqrt((1 - rho) / 2)")
    ax.set_title(f"HRP cluster tree at the last rebalance ({t.date()}, past {LOOKBACK} trading days)",
                 fontsize=10)
    save(fig, "fig4_dendrogram.png")


def fig_crises():
    sub = pd.concat([pd.read_csv(TABLES / f"results_subperiods{sfx(u)}.csv") for u in UNIVERSES])
    periods = list(dict.fromkeys(sub["period"]))
    fig, axes = plt.subplots(1, len(periods), figsize=(11, 3.4), sharey=True)
    x = np.arange(len(SHOWN))
    for ax, p in zip(np.atleast_1d(axes), periods):
        for k, u in enumerate(UNIVERSES):
            d = sub[(sub.period == p) & (sub.universe == u)].set_index("strategy")
            vals = d.loc[SHOWN, "total_return"] * 100
            ax.bar(x + (k - 0.5) * 0.38, vals, width=0.38, color=[COLOR[s] for s in SHOWN],
                   alpha=1.0 if u == "main" else 0.45, edgecolor="black", linewidth=0.4)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_xticks(x, [LABEL[s] for s in SHOWN], fontsize=8)
        ax.set_title(p, fontsize=9)
    np.atleast_1d(axes)[0].set_ylabel("total return over the period, %")
    fig.suptitle("Crisis periods (solid: with SHY, light: without SHY)", fontsize=10)
    save(fig, "fig5_crises.png")


if __name__ == "__main__":
    fig_risk_bars()
    fig_growth()
    fig_weights()
    fig_dendrogram()
    fig_crises()
