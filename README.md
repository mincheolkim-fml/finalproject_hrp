# HRP versus Mean-Variance — Portfolio Builder

FML (QRM3007) Final Project · P3

**Question:** Does Hierarchical Risk Parity give lower out-of-sample risk than mean-variance (minimum-variance) and 1/N over 2005–2025?

**App:** https://finalprojecthrp-mckim.streamlit.app/ (demo mode, no API key)

**Demo video (2 min):** https://youtu.be/6JlYc_fPZTg

## Structure
| Folder | Contents |
|---|---|
| `data/raw` | Downloaded ETF prices (yfinance) |
| `data/clean` | Cleaned returns used by the backtest and the app |
| `src` | Portfolio engine, backtest, metrics |
| `models` | Frozen engine settings loaded by the app |
| `app` | Streamlit app and LangGraph agents (`app/agents.md` = design) |
| `tests` | `scenarios.md` (agent tests), the runner and its results |
| `figures` | PNG figures (150 dpi) |
| `report` | Result tables (CSV), `audit_log.md`, `prompt_log.md` |

Project rules: see [CLAUDE.md](CLAUDE.md).

## All seven configurations, with and without RMT
The report shows three methods. NCO and the versions denoised with random matrix theory (RMT) were also run, and all 14 runs (7 configurations × 2 universes) count as trials in the Deflated Sharpe Ratio (DSR). Results are out of sample, February 2005 to December 2025, after costs.

**20 ETFs (with SHY)**

| Method | Volatility | Max drawdown | Sharpe | Monthly turnover | Effective no. of assets | DSR |
|---|---|---|---|---|---|---|
| 1/N | 13.1% | −41.0% | 0.54 | 2.9% | 19.7 | 0.90 |
| Min-variance | 1.4% | −5.8% | 0.19 | 1.5% | 1.1 | 0.37 |
| Min-variance + RMT | 1.5% | −5.6% | 0.16 | 1.7% | 1.1 | 0.32 |
| HRP | 1.9% | −7.6% | 0.23 | 3.3% | 1.3 | 0.46 |
| HRP + RMT | 1.9% | −7.6% | 0.24 | 3.8% | 1.3 | 0.47 |
| NCO | 1.5% | −5.7% | 0.13 | 1.4% | 1.1 | 0.28 |
| NCO + RMT | 1.5% | −5.7% | 0.12 | 1.5% | 1.1 | 0.27 |

**19 ETFs (without SHY, post-hoc)**

| Method | Volatility | Max drawdown | Sharpe | Monthly turnover | Effective no. of assets | DSR |
|---|---|---|---|---|---|---|
| 1/N | 13.8% | −42.9% | 0.54 | 2.9% | 18.7 | 0.90 |
| Min-variance | 5.2% | −18.1% | 0.36 | 11.6% | 2.4 | 0.67 |
| Min-variance + RMT | 5.5% | −18.5% | 0.34 | 13.0% | 2.7 | 0.65 |
| HRP | 6.7% | −19.1% | 0.48 | 14.8% | 6.2 | 0.84 |
| HRP + RMT | 6.7% | −17.7% | 0.49 | 16.3% | 6.2 | 0.85 |
| NCO | 6.1% | −21.0% | 0.30 | 12.3% | 2.7 | 0.59 |
| NCO + RMT | 6.0% | −21.7% | 0.28 | 10.9% | 2.7 | 0.54 |

RMT changed volatility by at most 0.3 percentage points. NCO was less volatile than HRP in both universes, but it held fewer effective assets and had a lower Sharpe ratio. No DSR is above 0.95.

**HRP cluster tree** at the last rebalance: bonds group together, and so do most equity funds.

![HRP dendrogram](figures/fig4_dendrogram.png)

## How the agents work
![Agent flow](figures/agent_flow.png)

The full design is in [app/agents.md](app/agents.md), and the test results are in [tests/scenario_results.md](tests/scenario_results.md).

## Reproduce the results from a fresh clone
Tested on Windows with Python 3.13. The cleaned data are in the repository, so no download or API key is needed.

```
git clone https://github.com/mincheolkim-fml/finalproject_hrp.git
cd finalproject_hrp
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-lock.txt
.venv\Scripts\python src/backtest.py
```

The backtest takes about 7 minutes. It writes to `report/pending/`; compare these files with the audited ones in `report/`:

| New file in `report/pending/` | Contents |
|---|---|
| `results_main.csv` | Main table, 20 ETFs (with SHY) |
| `results_main_ex_shy.csv` | Main table, 19 ETFs (without SHY, post-hoc) |
| `results_subperiods.csv`, `results_subperiods_ex_shy.csv` | Crisis periods |
| `trials.csv` | All 14 trials with the Deflated Sharpe Ratio |

The report's main table uses the rows `equal_weight`, `min_var_raw` and `hrp_raw`. On 2026-12-17 a rerun from a fresh clone matched all five files exactly.

To redraw the figures from the audited tables: `.venv\Scripts\python src/make_figures.py`

To rebuild the data from yfinance, run `src/data_download.py`, `src/data_clean.py` and `src/rf_download.py` in that order. yfinance may revise adjusted prices, so rebuilt data can give slightly different numbers.

## Run the app locally
```
.venv\Scripts\streamlit run app/streamlit_app.py
```
Without an API key the app runs in **demo mode** (rule-based note screen, template explanations; all numbers still come from the tools).
For live mode, put `ANTHROPIC_API_KEY=...` in a `.env` file in this folder (git-ignored), or in Streamlit secrets when deployed.

Agent tests: `.venv\Scripts\python tests/run_scenarios.py` (10 scenarios, 3 hostile; results in `tests/scenario_results.md`).
