# CLAUDE.md — FML Final Project · P3 HRP versus mean-variance

Financial Machine Learning (QRM3007), Fall 2026. Individual project inside a 2-person team.
The project ends in a deployed Streamlit web app with a multi-agent system (LangGraph) on top of a tested, frozen portfolio engine.
The human never edits code by hand: describe the change, Claude Code makes it, git records it.

## Research question
Does HRP give lower out-of-sample risk than mean-variance (minimum-variance) and 1/N over 2005–2025?

- Data: daily adjusted close prices of 20 ETFs from yfinance, 2004-01-01 to 2025-12-31:
  XLB XLE XLF XLI XLK XLP XLU XLV XLY SPY EFA EEM IEF TLT LQD HYG GLD DBC VNQ SHY
- Pipeline: each month-end, estimate risk from the past 252 trading days → optionally clean correlations with random matrix theory (RMT) → build 1/N, minimum-variance, HRP and NCO → hold one month → charge 5 bp per side → compare.
- Report: out-of-sample volatility, maximum drawdown, Sharpe and turnover, with and without RMT; dendrogram; weights over time.

## Course rules (from the brief — never break)
1. Never use information from the future when building features, weights or labels.
2. Every train/test split and every backtest is ordered in time.
3. Every random seed is fixed to 42.
4. The engine and its fixed settings are saved to `models/`; the app only loads them; the app never re-tunes or re-fits settings.
5. Inside the app, every number shown comes from a Python tool call, never from an LLM.
6. API keys live only in `.env` (ignored by git) or the host's secrets — never in a prompt, file, or commit.
7. Figures go to `figures/` as PNG at 150 dpi; result tables go to `report/` as CSV.

## P3-specific rules (the traps that cap the Test score at 4/10)
1. **No look-ahead in weights.** Weights at month-end t use only returns from the 252 trading days ending at t. They are applied from the next trading day (t+1) onward — never traded at the same close they were computed on.
2. **Late-starting ETFs.** An ETF enters the universe only once it has a full 252-day history (e.g. HYG 2007, DBC 2006, GLD/VNQ 2004). Never back-fill or forward-fill missing prices to fake history.
3. **Costs on every strategy.** Charge 5 bp per side on turnover each rebalance. Turnover is measured from the drifted weights at the end of the holding month to the new target weights. 1/N pays costs too.
4. **1/N is the real baseline.** Every result is compared against 1/N after costs, not only against minimum-variance.
5. **Fix settings before testing; count trials.** Look-back (252), linkage method, RMT settings and the long-only choice are fixed before the out-of-sample run. Every configuration tried is logged in `report/trials.csv`; report the Deflated Sharpe Ratio using that trial count.
6. **Same constraints for all methods.** Long-only, fully invested (weights ≥ 0, sum to 1) for 1/N, minimum-variance, HRP and NCO alike.
7. **Purge/embargo.** P3 has no overlapping labels; the rolling window always ends before the holding period starts. State this explicitly in the report instead of silently skipping the rule.

## App rules
- The app reads cached price data from `data/clean/`; it never calls yfinance live.
- Agents: Supervisor → Allocation agent (`hrp`, `nco`, `min_var`, `equal_weight`) → Stress agent (`stress_test`: 2008 and 2020) → Explainer agent (`dendrogram_data`) → Risk agent = critic with veto (`concentration`, `max_drawdown`): rejects any weight above 40% or a crisis drawdown above the user's limit.
- A human approves the final portfolio with a button. Every agent step, tool call and output is shown (audit trail).
- Demo mode: cached scenarios so the app opens without an API key.
- If a stress-test period predates an ETF's inception, say so in the output.
- Agent tests: 10 scenarios in `tests/scenarios.md`, 3 of them hostile (missing input, off-topic, prompt injection).

## Build team (`.claude/agents/`)
Claude Code is the orchestrator: it reads these rules, assigns work to the agents below and collects their results for the human, who decides, checks and approves.

| Agent | Builds | Writes to |
|---|---|---|
| data-engineer | returns, inception-aware universe | `data/clean/`, `src/` |
| ml-modeler | 1/N, min-var, HRP, NCO, RMT; walk-forward backtest; trials + DSR; frozen settings | `src/`, `models/`, `report/pending/` |
| leakage-auditor | **critic with veto** — read-only; returns PASS or BLOCK | nothing (verdict is logged by the orchestrator) |
| agent-engineer | LangGraph agents + tools from `app/agents.md` | `app/agents/`, `app/tools.py` |
| app-builder | Streamlit app, demo mode, deploy, `tests/scenarios.md` | `app/`, `tests/` |
| report-writer | proposal, report, slides from audited results only | `report/` documents |

Flow and audit gates:
1. data-engineer → **audit ①** → `data/clean/`
2. ml-modeler → `report/pending/` → **audit ②** → on PASS the orchestrator moves files to `report/` and appends the verdict to `report/audit_log.md`; on BLOCK the work goes back to ml-modeler (at most 2 times, then the human decides)
3. agent-engineer → **audit ③** (numbers only from tools, engine never re-tuned, critic can veto)
4. app-builder → runs the 10 scenarios → **audit ④** (3 hostile scenarios blocked)
5. report-writer → **audit ⑤** (every number matches a CSV in `report/`)

## Workflow
- Every result passes a leakage audit before it is written to `report/`. New results go to `report/pending/` first.
- Log each prompt given to Claude Code in `report/prompt_log.md`.
- Deliverables: README with app URL, `src/ models/ app/ tests/`, `tests/scenarios.md`, `.claude/` build team, `report/prompt_log.md`, 5-page PDF report, 2-minute demo video, no API keys in git history.
