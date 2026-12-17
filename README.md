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
