# Portfolio Builder: agent design

The app puts a team of agents on top of the frozen engine (`src/portfolio.py` + `models/engine_config.json`).
The agents never estimate, tune or invent numbers: every number comes from a Python tool in `app/tools.py`.
The language model (Claude) is used for two things only: screening the user's free-text note (Supervisor), and writing plain-language explanations of tool outputs (Explainer and final summary).

## Inputs (Streamlit form)
- ETFs: a subset of the 20 tickers (at least 3).
- Date: a month-end between 2005-01-31 and 2025-11-28. Weights use only the 252 trading days ending at that date.
- Maximum acceptable crisis drawdown, in % (e.g. 20).
- Optional note: a free-text question or instruction.

## Flow (LangGraph)

```
supervisor ──(blocked)──────────────────────────────▶ END
    │ ok
    ▼
allocation ─▶ stress ─▶ risk ──(all vetoed, retries < 2)──▶ allocation (drops HRP's largest holding)
                          │ otherwise
                          ▼
                      explainer ─▶ END  →  human presses Approve / Reject
```

| Agent | Job | Tools | Can it stop the run? |
|---|---|---|---|
| Supervisor | Checks the inputs (missing, too few ETFs, date out of range, ETFs without 252 days of history at the date) and screens the note: off-topic requests and attempts to change the rules are refused | `validate_request`; LLM screen of the note (rule-based screen in demo mode) | Yes: blocks invalid, off-topic or hostile requests |
| Allocation | Builds 1/N, minimum-variance and HRP with the frozen settings | `build_portfolios` | No |
| Stress | Replays the 2008 crisis and the 2020 crash with the weights held fixed; says when an ETF did not exist yet, and marks a crisis that ends after the chosen date as hypothetical | `stress_test` | No |
| Risk (critic, veto) | Vetoes any portfolio with a single weight above 40% or a crisis loss beyond the user's limit, and states the reason. If every portfolio is vetoed, and HRP breaks the 40% limit, it sends the request back to Allocation without HRP's largest holding (at most 2 send-backs). A drawdown veto is final | `concentration`, `max_drawdown` | Yes: veto |
| Explainer | Explains which ETFs HRP grouped together and why the portfolios differ, using only tool outputs | `dendrogram_data`; LLM text (template in demo mode) | No |

The human then approves or rejects one of the portfolios that passed. Nothing is final until a button is pressed.

## Rules the code enforces
1. **Numbers only from tools.** Tables and charts are drawn from tool outputs. LLM text is checked: if it contains a number that does not appear in the tool outputs, the text is replaced by the deterministic template and the trail records why.
2. **Frozen engine.** Tools read `models/engine_config.json` and call the engine functions; the app never re-estimates or changes settings (look-back 252, single linkage, long-only).
3. **No look-ahead.** Weights at date t use only the 252 trading days ending at t. Stress tests replay fixed weights over historical windows and are labeled as replays. A crisis window that ends after the chosen date uses later prices: it is shown as hypothetical and never feeds the veto or the send-back.
4. **Audit trail.** Every agent step, tool call (with inputs) and tool output is recorded and shown in the app.
5. **Demo mode.** Without an API key the app still runs: tools are unchanged, the note screen is rule-based and the texts come from templates.
6. **Secrets.** The API key is read from `.env` locally or from Streamlit secrets when deployed, never from the code.
