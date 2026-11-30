# HRP versus Mean-Variance — Portfolio Builder

FML (QRM3007) Final Project · P3

**Question:** Does Hierarchical Risk Parity give lower out-of-sample risk than mean-variance (minimum-variance) and 1/N over 2005–2025?

**App:** _URL to be added after deployment_

## Structure
| Folder | Contents |
|---|---|
| `data/raw` | Downloaded ETF prices (yfinance) |
| `data/clean` | Cleaned returns used by the backtest and the app |
| `src` | Portfolio engine, backtest, metrics |
| `models` | Frozen engine settings loaded by the app |
| `app` | Streamlit app and LangGraph agents (`app/agents.md` = design) |
| `tests` | Unit tests and `scenarios.md` (agent tests) |
| `figures` | PNG figures (150 dpi) |
| `report` | Result tables (CSV), `prompt_log.md`, report draft |

Project rules: see [CLAUDE.md](CLAUDE.md).
