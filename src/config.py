"""Single place for every setting of the P3 engine and backtest.

Change things here (not inside the code) to extend the study: add sub-periods,
change the universe, etc. Settings marked FIXED were set before the
out-of-sample run; changing one later is a new trial and must be logged.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
PENDING = ROOT / "report" / "pending"
FIG = ROOT / "figures"
MODELS = ROOT / "models"

SEED = 42

TICKERS = [
    "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SPY",
    "EFA", "EEM", "IEF", "TLT", "LQD", "HYG", "GLD", "DBC", "VNQ", "SHY",
]

# Asset classes, used only for colouring figures and summarising weights.
ASSET_CLASS = {
    **{t: "Equity" for t in ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU",
                             "XLV", "XLY", "SPY", "EFA", "EEM"]},
    **{t: "Treasuries" for t in ["SHY", "IEF", "TLT"]},
    **{t: "Credit" for t in ["LQD", "HYG"]},
    **{t: "Real assets" for t in ["GLD", "DBC", "VNQ"]},
}

# ---- FIXED before the out-of-sample run -----------------------------------
LOOKBACK = 252          # trading days used to estimate risk at each month-end
EXECUTION_LAG = 1       # weights computed at close t are traded at close t+1
COST_BPS = 5.0          # per side, charged on turnover for every strategy
LONG_ONLY = True        # all methods: weights >= 0 and sum to 1
LINKAGE = "single"      # HRP tree linkage (Lopez de Prado 2016)
NCO_MAX_CLUSTERS = 10   # NCO: k chosen by silhouette score in 2..this
BACKTEST_START = "2005-01-01"   # first month-end rebalance on or after this
BACKTEST_END = "2025-12-31"

METHODS = ["equal_weight", "min_var", "hrp", "nco"]   # 1/N first: the baseline
COV_VARIANTS = ["raw", "rmt"]                          # RMT = Marcenko-Pastur denoising

# Universes. "main" is the pre-registered 20-ETF universe from the brief.
# "ex_shy" was ADDED AFTER seeing the main results (post-hoc robustness check,
# 2026-12-16): SHY behaves like cash (about 1-2% volatility), so every
# risk-minimising method put 88-97% in it. Its 7 strategies are extra trials
# and are counted in the Deflated Sharpe Ratio.
UNIVERSES = {
    "main": TICKERS,
    "ex_shy": [t for t in TICKERS if t != "SHY"],
}

# Sharpe ratios use excess returns over the 3-month T-bill (yfinance ^IRX).
RISK_FREE = "3-month T-bill (^IRX)"

# ---- Reporting (extend freely: adding a period here is not a new trial) ----
SUBPERIODS = {
    "GFC 2007-10 to 2009-03": ("2007-10-09", "2009-03-09"),
    "COVID crash 2020-02 to 2020-03": ("2020-02-19", "2020-03-23"),
    "2022 rate shock": ("2022-01-03", "2022-12-30"),
}
